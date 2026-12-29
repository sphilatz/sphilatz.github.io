#!/usr/bin/env python3
"""라이브·영상 작품 (v6.0 · v6.0.2 LIVE CD)

data/live/<artist>.json 하나에서
  · 디스코그래피 작품 목록(Live & Video 카테고리) — build.py·test_site.py가 같은 함수(works)를 쓴다
  · 영상 상세 페이지 <artist>/videos/<slug>/index.html (v8.0: 경로·이름은 tools/artist_profile.py의 현재 아티스트) — 비정규 음반·싱글과 같은 마크업(release_render.page_shell)
  · 곡 항목의 「라이브·영상 수록」 미니 카드(Ctx.live_block에서 호출)
를 만든다. 공연(concert)·공연 녹음(performance)·영상 작품(video: 판·디스크·수록 항목)을 나눠 다루며,
같은 공연 녹음이 여러 판·디스크에 실려도 한 기록만 가리킨다. 세트리스트 전체 형식(복사·TXT)은 페이지에 함께 넣는다.
v6.0.2: LIVE CD는 실물 디스크 단위(videos[].cds — 디스크마다 01부터 시작하는 트랙 번호, 확정 못 한 번호는 괄호 곡순)로 그리고,
영상 목록·LIVE CD 전체·CD별 목록을 따로 복사·TXT로 내보낸다. 곡 항목의 「라이브·영상 수록」은 공연 녹음 1건 = 카드 1장(영상·CD 위치를 함께).
공개용: 연구 보류(holds)는 출력하지 않는다. 가사는 다루지 않는다. 표준 라이브러리만 사용."""
import html, json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / 'tools'))
import artist_profile as AP
esc = lambda s: html.escape(str(s), quote=False)
attr = lambda s: html.escape(str(s), quote=True)
TYPE_EN = {'live': 'Live Video', 'live-comp': 'Live Compilation', 'mv': 'Music Video Collection', 'film': 'Concert Film', 'fc': 'Fan Club Exclusive'}
KIND_KO = {'mc': 'MC', 'offshot': '오프샷', 'spot': 'TV 광고', 'making': '메이킹', 'film': '본편', 'footage': '자료 영상', 'documentary': '다큐멘터리'}
NON_VOCAL_SEG_RE = re.compile(
    r'^(?:'
    r'(?:s\.)?mc(?:\s*[-‐‑–—]?\s*\d+)?'
    r'|talk(?:s(?:\s*&\s*interview)?)?'
    r'|s\.?e\.?(?:\s*\d+)?'
    r'|opening(?:\s*se|\s*movie|\s*vtr)?'
    r'|ending(?:\s*se|\s*movie)?'
    r'|end\s*roll|endroll|end\s*credits?'
    r'|encore(?:\s*\d+)?'
    r'|prologue(?:\s*["“「『].*["”」』])?'
    r'|epilogue(?:\s*["“「『].*["”」』])?'
    r'|monologue(?:\s*\d+)?'
    r'|document(?:\s*\d+)?'
    r'|vtr(?:\s*\d+)?'
    r'|intermission|interlude'
    r')$',
    re.I,
)
_BRACKET_STRIP = ' \t\r\n<>＜＞〈〉()（）[]［］「」『』'


def is_non_vocal_program(it):
    """V04: MC·SE·OPENING·ENDING·END ROLL·ENCORE·Prologue·Epilogue·Monologue 등 비가창 공연 프로그램 구간 판정.
    실제 곡(song 연결)·MV·미발표 가창곡·독립 음악 작품은 제외한다."""
    if not it or it.get('song') or it.get('kind') == 'mv':
        return False
    if it.get('kind') == 'mc':
        return True
    raw = (it.get('title') or '').strip()
    if not raw:
        return False
    parts = [p.strip(_BRACKET_STRIP) for p in re.split(r'\s*(?:/|／|〜|~)\s*', raw) if p.strip(_BRACKET_STRIP)]
    return bool(parts) and all(bool(NON_VOCAL_SEG_RE.fullmatch(p)) for p in parts)
DISC_KO = {'video': '영상', 'bonus-video': '보너스 영상', 'cd': 'CD', 'film': '본편', 'bonus-cd': '보너스 CD'}
SCR_KO = {'theatrical': '극장 공개', 'youtube': '공식 YouTube 공개', 'online': '온라인 상영', 'broadcast': 'TV 방송'}
EV_KO = {'official': '공식 자료', 'operator': '실물 음반·공연 기록 확인', 'external': '외부 자료', 'booklet': '공식 부클릿 확인'}
EVK = {'physical': '정식 발매 실물 음반 확인', 'rip': '실물 CD 트랙 확인', 'booklet': '공식 부클릿 확인', 'operator': '실물 음반 확인', 'official': '공식 자료 확인',
       'cross': '외부 자료 교차 확인', 'single': '단일 외부 자료 확인', 'none': '미확인'}
SRC_KIND_KO = {
    'primary': '공식 자료',
    'secondary-media': '음악 매체',
    'secondary (shop description)': '판매처 상품 설명',
    'secondary (user-posted)': '이용자 투고 자료',
    'secondary (library catalog)': '도서관 서지',
    '운영자 직접 검증 1차 자료(정식 발매 실물 음반·공식 부클릿)': '1차 자료(정식 발매 실물 음반·공식 부클릿)',
    '운영자 직접 검증(공식 발표 정보 아님)': '실물 음반·공연 기록 확인',
    '운영자 제공 자료(공식 발표 정보 아님)': '라이브 수록 자료 정리',
}


def kind_label(k):
    return SRC_KIND_KO.get(k, k)


def mmss(sec):
    return '%d:%02d' % divmod(sec, 60) if sec is not None else ''


def hms(sec):
    h, r = divmod(sec or 0, 3600)
    return ('%d:%02d:%02d' % (h, r // 60, r % 60)) if h else mmss(sec)


def cd_count(cd):
    """CD 머리 표기 — 예: 13 Tracks · 51:57"""
    return '%d Tracks%s' % (cd['trackCount'], (' · ' + cd['runtime']) if cd.get('runtime') else '')
PKG_BASIS = {'official': '공식 페이지의 디스크 번호 표기', 'operator': '실물 패키지 기준 디스크 번호 표기', 'external': '언론·판매처의 디스크 번호 표기',
             'logical': '구성(組み枚数·형태) 기준 순서(실물 인쇄 DISC 번호 미확인)'}


def evk(codes):
    return ' · '.join(EVK.get(c, c) for c in codes or ['none'])


def cd_tracks(v):
    return [(cd, t) for cd in v.get('cds', []) for t in cd['tracks']]


def cd_where(v, cd, t):
    """곡 카드·CD 목록용 위치 표기 — 예: Deluxe Edition · LIVE CD 2 · Track 09 · Bonus Track"""
    eds = (v.get('cdSet') or {}).get('editionLabel')
    no = ('Track %s' % t['label']) if t.get('discTrack') else ('곡순 %d(트랙 번호 미확인)' % t['order'])
    return ' · '.join(x for x in (eds, cd['label'], no, 'Bonus Track' if t.get('bonus') else None, mmss(t.get('duration')) or None) if x)


def perf_count(v, cid):
    """이 작품에서 그 공연의 고유 녹음 수 — 영상과 LIVE CD에 함께 실린 녹음은 한 번만"""
    ps = {it.get('perf') or (d['id'], it['no']) for d in v['discs'] for it in all_items(d)
          if it.get('concert') == cid and it['kind'] == 'song' and not is_non_vocal_program(it)}
    ps |= {t['perf'] for cd, t in cd_tracks(v) if t['kind'] == 'song' and not is_non_vocal_program(t) and t.get('concert') == cid}
    return len(ps)


def placements(v, disc_id):
    """판별 물리 위치 — [(판, 물리 디스크, 범위 'NN-NN' 또는 None)]"""
    out = []
    for e in v['editions']:
        for pd in e.get('discs', []):
            for c in pd['content']:
                if c.split(':')[0] == disc_id:
                    out.append((e, pd, c.split(':')[1] if ':' in c else None))
    return out


def media_name(v, e, pd):
    """물리 디스크의 매체 이름 — CD는 LIVE CD 이름, 같은 매체가 여러 장이면 번호"""
    if pd['media'] == 'CD':
        cd = next((x for x in v.get('cds', []) if x['mediaNo'] == pd['mediaNo']), None)
        return cd['label'] if cd else 'CD %d' % pd['mediaNo']
    n = sum(1 for x in e['discs'] if x['media'] == pd['media'])
    return '%s %d' % (pd['media'], pd['mediaNo']) if n > 1 else pd['media']


def pos_name(pd):
    return pd['printed'] if pd.get('printed') else '%d번째 디스크' % pd['pos']


def evidence(c):
    return c.get('evidence') or [c.get('basis', 'official')]


def ev_text(c):
    return ' · '.join(EV_KO.get(e, e) for e in evidence(c))


def gq(t):
    """세트리스트 특수 표기용: 투어명의 "…"를 “…”로"""
    import re as _re
    return _re.sub(r'"([^"]+)"', '“\\1”', t or '')


def load(artist='spitz'):
    p = HERE / 'data/live' / (artist + '.json')
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else None


def sort_date(v):
    return v.get('date') or v.get('sortDate') or '9999'


def fd(d, sep='.'):
    return (d or '').replace('-', sep)


def fdw(d):
    """세트리스트 전체 형식의 날짜: 전각 슬래시(YYYY／MM／DD)"""
    return (d or '').replace('-', '／')


def all_items(d):
    return d.get('items', []) + d.get('extra', [])


def concerts_of(L, v):
    C = {c['id']: c for c in L['concerts']}
    seen = []
    for d in v['discs']:
        for it in all_items(d):
            c = it.get('concert')
            if c and c not in seen:
                seen.append(c)
    for cd, t in cd_tracks(v):     # v6.0.2: CD에만 있는 보너스 트랙의 공연
        c = t.get('concert')
        if c and c not in seen and t['kind'] == 'song':
            seen.append(c)
    return [C[c] for c in seen]


def formats(v):
    f = []
    for e in v['editions']:
        for x in e.get('formats', []):
            if x not in f:
                f.append(x)
    for s in v.get('screenings', []):
        lab = SCR_KO[s['type']]
        if lab not in f:
            f.append(lab)
    return f


def works(L):
    """디스코그래피 카드용 작품 목록 — build.py와 test_site.py가 같은 값을 쓴다"""
    out = []
    sub = {s['id']: s for s in L['subtypes']}
    for v in L['videos']:
        main = [it for d in v['discs'] if d['kind'] in ('video', 'film') for it in d.get('items', [])
                if it['kind'] in ('song', 'mv') and not is_non_vocal_program(it)]
        cats = [e['catalog'] for e in v['editions'] if e.get('catalog')]
        venues = list(dict.fromkeys(c['venue'] for c in concerts_of(L, v) if c.get('venue')))
        fm = formats(v)
        out.append({'id': v['slug'], 'category': 'live-video', 'subtype': v['subtype'], 'subtypeLabel': sub[v['subtype']]['label'], 'seq': (v['officialNo'] or [0])[0],
                    'type': TYPE_EN[v['subtype']], 'title': v['title'], 'date': sort_date(v),
                    'dateNote': v.get('dateNote') if not v.get('date') else None, 'dateKind': v.get('dateKind'),
                    'cover': v.get('cover'), 'coverLarge': v.get('coverLarge'), 'coverFit': 'contain',
                    'format': ' · '.join(x for x in fm if x != 'CD') or None, 'catalog': ' / '.join(cats) or None,
                    'tracks': [it['title'] for it in main], 'search': venues + [v.get('fullTitle', '')] + [c.get('tour') or c.get('event') or '' for c in concerts_of(L, v)],
                    'theme': v['theme'], 'page': '%s/videos/%s/index.html' % (AP.cur().page_dir, v['slug']), 'pageStatus': 'v5', 'officialList': bool(v['officialNo'])})
    return out


def song_index(L):
    """곡 ID → [카드] — 공연 녹음 1건 = 카드 1장. 같은 녹음이 영상과 LIVE CD에 함께 실리면 한 카드에 CD 위치를 붙인다(v6.0.2).
    카드 = {'v': 영상 작품, 'd': 영상 디스크 또는 None, 'it': 영상 항목 또는 None, 'cds': [(CD, 트랙)]}"""
    idx = {}
    for v in sorted(L['videos'], key=sort_date):
        byperf = {}
        for d in v['discs']:
            for it in d.get('items', []):
                if it.get('song') and it['kind'] in ('song', 'mv'):
                    e = {'v': v, 'd': d, 'it': it, 'cds': []}
                    idx.setdefault(it['song'], []).append(e)
                    if it.get('perf'):
                        byperf.setdefault(it['perf'], e)
        for cd, t in cd_tracks(v):
            if t['kind'] != 'song' or not t.get('song'):
                continue
            e = byperf.get(t.get('perf'))
            if e is None:       # CD에만 있는 녹음(보너스 트랙)
                e = {'v': v, 'd': None, 'it': None, 'cds': []}
                idx.setdefault(t['song'], []).append(e)
                byperf[t['perf']] = e
            e['cds'].append((cd, t))
    return idx


def anchor(d, it):
    return '%s-%s' % (d['id'], ('%02d' % it['no']) if isinstance(it['no'], int) else it['no'])


def card_href(e):
    """카드의 주 링크 앵커 — 영상 항목이 있으면 영상, CD에만 있으면 CD 트랙"""
    return anchor(e['d'], e['it']) if e['it'] else e['cds'][0][1]['id']


def live_block(cx, R, sg, L, idx):
    """곡 항목용 미니 카드 묶음(접기/펼치기 가능 · L02 초기 상태 펼침). 공연 녹음 1건 = 카드 1장, LIVE CD 위치는 카드 안 보조 링크. 없으면 빈 문자열."""
    rows = idx.get(sg['id']) if sg else None
    if not rows:
        return ''
    C = {c['id']: c for c in L['concerts']}
    lis = []
    for e in rows:
        v, d, it = e['v'], e['d'], e['it']
        ref = it or e['cds'][0][1]
        c = C.get(ref.get('concert') or '')
        if ref['kind'] == 'mv':
            where = '뮤직비디오'
        elif c and c.get('kind') == 'rehearsal':
            where = '<span lang="ja">%s</span> · %s' % (esc(c.get('venue') or ''), esc(c.get('recordingType') or '리허설 음원'))
        elif c and c.get('date'):
            where = '<span class="num">%s</span>%s' % (fd(c['date']), (' · <span lang="ja">%s</span>' % esc(c['venue'])) if c.get('venue') else '')
        else:
            where = '공연 정보 미표기'
        base = '%s%s/videos/%s/index.html#' % (R, AP.cur().page_dir, v['slug'])
        meta = [esc(TYPE_EN[v['subtype']]), where]
        if it:
            meta.append('%s %s' % (esc(d['label']), esc(it['label'])))
            if it.get('officialVideo'):
                meta.append('공식 라이브 영상')
            subs = ''.join('<a class="rel-sub" href="%s"><span class="rel-sub-k">CD</span>같은 녹음 · %s</a>' % (attr(base + t['id']), esc(cd_where(v, cd, t))) for cd, t in e['cds'])
        else:
            cd, t = e['cds'][0]
            meta.append(esc(cd_where(v, cd, t)))
            subs = ''
        img = ('<img src="%s" alt="" width="64" height="64" loading="lazy" decoding="async">' % attr(AP.cur().cover_url(R, v['cover']))) if v.get('cover') \
            else '<span class="rel-empty" aria-hidden="true"></span>'
        lis.append('<li class="rel-item"><a href="%s"><span class="rel-cover">%s</span><span class="rel-text"><small>%s</small><b lang="ja">%s</b></span></a>%s</li>' % (
            attr(base + card_href(e)), img, ' · '.join(meta), esc(v['title']), subs))
    return ('<details class="versions rel-live" open><summary>라이브·영상 수록 <span class="badge badge--line">%d</span></summary><ul class="rel-list">%s</ul></details>' % (len(lis), ''.join(lis)))


def official_mv(cx, sg):
    """MV 모음 항목 → 곡 ID 기반 공식 MV 조회(새 기록을 만들지 않는다)"""
    if not sg:
        return None
    h = sg.get('home') or {}
    return cx.vc.official_mv_id(song_id=sg.get('id'), slug=h.get('release') or h.get('single'), anchor=h.get('anchor'))


def _head(L, v):
    sub = {s['id']: s for s in L['subtypes']}
    out = ['%s — %s' % (AP.cur().name, v.get('fullTitle', v['title'])), '분류: %s (%s)' % (sub[v['subtype']]['labelKo'], TYPE_EN[v['subtype']])]
    if v.get('date'):
        out.append('발매: %s · %s' % (fdw(v['date']), ' / '.join(e['catalog'] for e in v['editions'] if e.get('catalog'))))
    for s in v.get('screenings', []):
        out.append('%s: %s' % (SCR_KO[s['type']], fdw(s['date']) if s.get('date') else '날짜 미확인'))
    return out


def cd_line(C, t):
    """LIVE CD 한 줄 — `NN 曲名 [Live at 会場, YYYY／MM／DD]`(디스크 안 번호). 번호 미확정은 (곡순), SE는 연주곡이 아님을 적는다"""
    c = C.get(t.get('concert') or '')
    if t['kind'] == 'se':      # 입장 SE: 연주곡이 아니므로 Live at 표기를 붙이지 않는다
        return '%s %s（入場SE）' % (t['label'], t['title'])
    if c and c.get('kind') == 'rehearsal':
        return '%s %s（%s）「Live at %s, %s」' % (t['label'], t['title'], c.get('recordingType') or '', c.get('venue') or '', gq(c.get('tour')))
    return '%s %s [Live at %s, %s]' % (t['label'], t['title'], (c or {}).get('venue') or '회장 미표기', fdw(c['date']) if c and c.get('date') else '날짜 미표기')


def cd_block(L, v, cd, dur=False):
    C = {c['id']: c for c in L['concerts']}
    out = ['[%s] %s' % (cd['label'], cd_count(cd))]
    if cd['numbering'] != 'confirmed':
        out.append('※ ' + (cd.get('numberNote') or '트랙 번호 미확인 — 괄호 번호는 곡 순서'))
    out += [(cd_line(C, t) + ('\t' + mmss(t['duration']) if dur and t.get('duration') is not None else '')) for t in cd['tracks']]
    bon = [t for t in cd['tracks'] if t.get('bonus')]
    if bon:
        cs = list(dict.fromkeys(t['concert'] for t in bon))
        when = ' / '.join((fdw(C[x]['date']) if C[x].get('date') else (C[x].get('recordingType') or '녹음일 미확인')) for x in cs)
        out.append('※ Bonus Track: %s (%s)' % ('·'.join(t['label'] for t in bon), when))
    return out


def cd_text(L, v, only=None, dur=False):
    """LIVE CD 목록(복사·TXT) — 전체(CD마다 머리) 또는 한 장. 트랙 번호는 실제 디스크 안 번호(01부터), 전체 연속 번호를 쓰지 않는다"""
    cs = [c for c in v.get('cds', []) if only in (None, c['id'])]
    st = v.get('cdSet') or {}
    eds = ' / '.join(e['label'] for e in v['editions'] if e['id'] in st.get('editions', []))
    out = ['%s — %s' % (AP.cur().name, v.get('fullTitle', v['title'])),
           '%s: %s · %d장%s' % ('LIVE CD' if st.get('count', 0) > 1 or cs and cs[0]['label'] != 'CD' else 'CD', eds or '전 판 공통', st.get('count', 0),
                               (' · 전체 %d트랙' % st['trackTotal']) if st.get('trackTotal') else (' · 전체 %s트랙' % st['trackTotalNote']) if st.get('trackTotalNote') else '')]
    if dur:
        out.append('재생 시간: 정식 발매 CD 기준 트랙별 표시 시간(초 단위) · CD 합계 = 트랙 시간의 합')
    out.append('')
    for cd in cs:
        out += cd_block(L, v, cd, dur) + ['']
    if dur and only is None:
        parts = [('본편 공연곡', st['durationMain']), ('보너스 트랙', st['durationBonus']), ('입장 SE', st['durationSE'])]
        out.append('합계 %s — %s' % (hms(st['durationTotal']), ' · '.join('%s %s' % (k, hms(x)) for k, x in parts if x)))
    return '\n'.join(out).rstrip() + '\n'


def setlist_text(L, v, part='all'):
    """세트리스트 전체 형식(복사·TXT 저장용) — 날짜 YYYY／MM／DD, 곡 줄 `01 曲名 [Live at 会場, YYYY／MM／DD]`, MC는 Live at 없음.
    part='all': 공연 정보 + 영상 디스크 + LIVE CD(디스크별 실제 번호) / part='video': 공연 정보 + 영상 디스크만"""
    C = {c['id']: c for c in L['concerts']}
    out = _head(L, v) + ['']
    vids = {it.get('concert') for d in v['discs'] for it in all_items(d)}
    for c in concerts_of(L, v):
        if c['id'] == 'c-unknown' or (part == 'video' and c['id'] not in vids):
            continue
        name = c.get('event') or c.get('tour') or '공연명 미표기'
        n = perf_count(v, c['id'])
        st = c.get('setlist', {})
        if c.get('kind') == 'rehearsal':     # 관객 공연이 아닌 ゲネプロ 음원 — 날짜를 만들지 않는다
            out.append('녹음일 미확인｜%s %s' % (gq(c.get('tour') or name), c.get('recordingType') or ''))
            out.append('- 녹음일: 미확인')
            out.append('- 녹음 장소: %s' % (c.get('venue') or '미표기'))
            out.append('- 녹음 유형: %s (관객 공연 아님)' % (c.get('recordingType') or '리허설 음원'))
            out.append('- 확인된 수록: %d곡' % n)
            out.append('')
            continue
        sess = c.get('kind') == 'session'
        out.append('%s｜%s' % (fdw(c['date']) if c.get('date') else '날짜 미표기', name))
        out.append('- %s: %s' % ('녹화일' if sess else '공연일', fdw(c['date']) if c.get('date') else '미표기'))
        out.append('- %s: %s%s' % ('녹화 장소' if sess else '공연장', c.get('venue') or '미표기', (' (%s)' % c['place']) if c.get('place') else ''))
        if sess:
            out.append('- 유형: 촬영용 라이브 세션(관객 공연 아님)')
        out.append('- 확인된 세트리스트: %d곡 (%s)' % (st.get('count') or n, '전체 공연 확인' if st.get('status') == 'full-confirmed' else ('특전 음원' if st.get('status') == 'bonus-audio' else '영상·음원 수록 기준')))
        out.append('- 근거: %s' % ev_text(c))
        out.append('')
    for d in v['discs']:
        out.append('[%s]' % d['label'])
        for it in all_items(d):
            c = C.get(it.get('concert') or '')
            no = ('%02d' % it['no']) if isinstance(it['no'], int) else str(it['no'])
            if c and c.get('kind') == 'rehearsal' and it['kind'] == 'song':
                out.append('%s %s（%s）「Live at %s, %s」' % (no, it['title'], c.get('recordingType') or '', c.get('venue') or '', gq(c.get('tour'))))
                continue
            if it['kind'] == 'mc':
                out.append('%s' % it['title'])
                continue
            if is_non_vocal_program(it):
                out.append('%s %s' % (no, it['title']))
                continue
            line = '%s %s' % (no, it['title'])
            if it['kind'] == 'song' and c and c['id'] != 'c-unknown':
                line += ' [Live at %s, %s]' % (c.get('venue') or '회장 미표기', fdw(c['date']) if c.get('date') else '날짜 미표기')
            elif it['kind'] != 'song':
                line += ' (%s)' % KIND_KO.get(it['kind'], 'MV' if it['kind'] == 'mv' else it['kind'])
            if it.get('encore') or (it['label'] not in (no,) and not it['label'].isdigit()):
                line += ' · %s' % it['label']
            out.append(line)
        out.append('')
    if part == 'all' and v.get('cds'):
        out.append('=== LIVE CD — 트랙 번호는 디스크마다 01부터(실제 CD 번호) ===')
        for cd in v['cds']:
            out += cd_block(L, v, cd) + ['']
    return '\n'.join(out).rstrip() + '\n'


def place_label(v, e, pd):
    return ('%s 1장' % media_name(v, e, pd)) if len(e['discs']) == 1 else '%s — %s' % (pos_name(pd), media_name(v, e, pd))


def rng_label(d, rng):
    """'01-13' → 영상 항목 표기(앙코르는 EN 표기)"""
    a, b = (int(x) for x in rng.split('-'))
    lab = {it['no']: it['label'] for it in d.get('items', [])}
    return '%s–%s' % (lab.get(a, '%02d' % a), lab.get(b, '%02d' % b))


def _fmt_audio_track(tr):
    """음향 트랙 1건 포맷(음향 사양 · 채널 구성 · 샘플링/비트 깊이 — 근거 있는 항목만 출력)."""
    if isinstance(tr, str):
        return esc(tr)
    parts = []
    if tr.get('format'):
        parts.append(esc(tr['format']))
    if tr.get('channels'):
        parts.append(esc(tr['channels']))
    head = ' · '.join(parts)
    samp = esc(tr['sampling']) if tr.get('sampling') else ''
    if head and samp:
        return '%s <small class="muted">(%s)</small>' % (head, samp)
    return head or samp


def media_specs_html(v, refs):
    """V08: 매체별 영상·음향 사양 분리 표(디스크 구성 · 영상 사양 · 음향/채널/샘플링 · 러닝타임). 근거가 있는 작품만 출력."""
    spec_eds = [e for e in v.get('editions', []) if e.get('specs')]
    if not spec_eds:
        return ''
    rows = []
    for e in spec_eds:
        sp = e['specs']
        disc_col = esc(sp.get('discLayout') or '—')
        vid_col = esc(sp.get('video') or '—')
        auds = sp.get('audio') or []
        if auds:
            aud_col = '<ul class="spec-audio-list">%s</ul>' % ''.join('<li>%s</li>' % _fmt_audio_track(a) for a in auds)
        else:
            aud_col = '<span class="muted">표기 없음</span>'
        rt_col = esc(sp.get('runtime') or '—')
        note_col = ('<br><small class="muted">%s</small>' % esc(sp['note'])) if sp.get('note') else ''
        rows.append(
            '<tr><th scope="row">%s</th><td data-l="디스크 구성">%s</td><td data-l="영상 사양">%s</td>'
            '<td data-l="음향·채널·샘플링">%s%s</td><td data-l="러닝타임" class="num">%s</td></tr>'
            % (esc(e['label']), disc_col, vid_col, aud_col, note_col, rt_col)
        )
    return (
        '<h3 class="subhead" id="media-specs">매체별 영상·음향 사양</h3>'
        '<div class="table-wrap"><table class="data-table stack spec-table"><thead><tr>'
        '<th scope="col">매체·판</th><th scope="col">디스크 구성</th><th scope="col">영상 사양</th>'
        '<th scope="col">음향·채널·샘플링</th><th scope="col">러닝타임</th></tr></thead>'
        '<tbody>%s</tbody></table></div>' % ''.join(rows)
    )


def _hero_runtime_text(v):
    """V08: 대표 정보 표용 러닝타임 문자열(중복 제거 · 음향 사양 혼입 차단)."""
    ri = v.get('runtimeInfo')
    if ri:
        bits = []
        if ri.get('total'):
            bits.append(ri['total'])
        parts = ri.get('parts') or []
        if parts:
            p_str = ' · '.join('%s %s' % (p['label'], p['value']) for p in parts if p.get('label') and p.get('value'))
            if p_str:
                if bits:
                    bits[-1] = '%s (%s)' % (bits[-1], p_str)
                else:
                    bits.append(p_str)
        if ri.get('note'):
            bits.append(ri['note'])
        return ' · '.join(bits)
    rts = []
    for x in [d['runtime'] for d in v['discs'] if d.get('runtime') and d['kind'] in ('video', 'film')] + [e['runtime'] for e in v['editions'] if e.get('runtime')]:
        if x not in rts:
            rts.append(x)
    return ' · '.join(rts)


def _hero_audio_text(v):
    """V08: 대표 정보 표용 음향 사양 요약(근거가 있는 매체만 표시)."""
    if v.get('audioSummary'):
        return v['audioSummary']
    bits = []
    seen = set()
    for e in v.get('editions', []):
        auds = (e.get('specs') or {}).get('audio') or []
        if not auds:
            continue
        desc = ' / '.join(
            ' '.join(x for x in (a.get('format'), a.get('channels'), ('(%s)' % a['sampling']) if a.get('sampling') else '') if x)
            if isinstance(a, dict) else str(a)
            for a in auds
        )
        key = (e['label'], desc)
        if desc and key not in seen:
            seen.add(key)
            bits.append('%s: %s' % (e['label'], desc))
    return ' · '.join(bits)


def work_intro_html(R, d, refs):
    """V06: 복수 영상 작품 합본 내 개별 작품 소개·별도 아트워크 공통 카드(원본 비율 보존 · Adaptive Color 통합)."""
    wi = d.get('workIntro')
    art = d.get('artwork')
    if not wi and not art:
        return ''
    art_html = ''
    if art and art.get('src'):
        w_attr = (' width="%d"' % art['width']) if art.get('width') else ''
        h_attr = (' height="%d"' % art['height']) if art.get('height') else ''
        cap = ('<figcaption>%s</figcaption>' % esc(art['caption'])) if art.get('caption') else ''
        art_html = '<figure class="vwork-art"><img src="%s%s" alt="%s"%s%s loading="lazy" decoding="async">%s</figure>' % (
            R, attr(art['src']), attr(art.get('alt') or d['label']), w_attr, h_attr, cap
        )
    body_parts = []
    if wi:
        if wi.get('kicker'):
            body_parts.append('<p class="vwork-kicker">%s</p>' % esc(wi['kicker']))
        if wi.get('summary'):
            body_parts.append('<p class="vwork-summary">%s%s</p>' % (esc(wi['summary']), refs.line(wi.get('sources'), wi.get('refLabel') or d['label'])))
        facts = wi.get('facts') or []
        if facts:
            f_html = ''.join('<div class="vwork-fact"><dt>%s</dt><dd>%s</dd></div>' % (esc(f['label']), esc(f['value'])) for f in facts if f.get('label') and f.get('value'))
            if f_html:
                body_parts.append('<dl class="vwork-facts">%s</dl>' % f_html)
    cls = 'vwork-card vwork-card--art' if art_html else 'vwork-card'
    return '<div class="%s">%s<div class="vwork-body">%s</div></div>' % (cls, art_html, ''.join(body_parts))


def pkg_html(v, refs):
    """판별 물리 디스크 구성 — DISC n — 매체 m(매체별 번호) — 수록 내용(링크)"""
    blocks = []
    for e in v['editions']:
        if not e.get('discs'):
            continue
        lis = []
        for pd in e['discs']:
            cont = []
            for c in pd['content']:
                did, rng = (c.split(':') + [None])[:2]
                cd = next((x for x in v.get('cds', []) if x['id'] == did), None)
                d = next((x for x in v['discs'] if x['id'] == did), None)
                if cd:
                    cont.append('<a href="#disc-%s">%s</a>' % (cd['id'], ('%d트랙' % cd['trackCount']) if cd['trackCount'] else esc('SE + %d곡' % cd['songCount'])))
                elif d:
                    cont.append('<a href="#disc-%s">%s%s</a>' % (d['id'], esc(d['label']), (' ' + esc(rng_label(d, rng))) if rng else ''))
            lis.append('<li><b class="num">%s</b> <span class="pkg-media">%s</span> — %s</li>' % (
                esc(pos_name(pd) if len(e['discs']) > 1 else '1장'), esc(media_name(v, e, pd)), ' + '.join(cont) if cont else '<span class="muted">디스크별 수록 내용 배치 미확인</span>'))
        blocks.append('<div class="pkg"><p class="pkg-h"><b>%s</b> <small class="num muted">%s · %d장</small></p><ol class="pkg-discs">%s</ol><p class="tracklist-note">%s%s%s</p></div>' % (
            esc(e['label']), esc(e.get('catalog') or ''), len(e['discs']), ''.join(lis), esc(PKG_BASIS[e['discBasis']]), (' · ' + esc(e['discNote'])) if e.get('discNote') else '',
            refs.line(e['discSources'], '디스크 구성')))
    if not blocks:
        return ''
    return ('<h3 class="subhead" id="packages">판별 디스크 구성</h3><p class="tracklist-note">패키지 안 순서(DISC n)와 매체별 번호(DVD 1·LIVE CD 1)를 따로 적는다. '
            '같은 LIVE CD라도 판에 따라 몇 번째 디스크인지가 다르다.</p><div class="pkg-grid">%s</div>' % ''.join(blocks))


def cd_section(cx, L, v, refs, R):
    """LIVE CD 절 — CD마다 탭(스크립트 없이도 모든 CD가 차례로 보임), 트랙별 재생 시간(오른쪽 정렬), 디스크별·전체·재생 시간 포함 복사·TXT"""
    import release_render as RR
    C = {c['id']: c for c in L['concerts']}
    st = v['cdSet']
    eds = [e for e in v['editions'] if e['id'] in st['editions']]
    ved = next((e for e in v['editions'] if e['id'] == st.get('verifiedEdition')), None)
    single_lab = v['cds'][0]['label'] == 'CD'
    tabs, panels = [], []
    for cd in v['cds']:
        cnt = cd_count(cd)
        tabs.append('<button type="button" role="tab" id="tab-%s" aria-controls="disc-%s" aria-selected="%s" tabindex="%s">%s <small>%s</small></button>' % (
            cd['id'], cd['id'], 'true' if cd['mediaNo'] == 1 else 'false', '0' if cd['mediaNo'] == 1 else '-1', esc(cd['label']), esc(cnt)))
        # 이 CD의 주 공연(가장 많은 곡) — 다른 공연 녹음에만 곡마다 공연 정보를 적는다
        cc = [t.get('concert') for t in cd['tracks'] if t['kind'] == 'song']
        main_c = max(set(cc), key=cc.count) if cc else None
        lis = []
        for t in cd['tracks']:
            sg = cx.songs.get(t['song']) if t.get('song') else None
            title = '<span lang="ja">%s</span>' % esc(t['title'])
            if sg:
                h = sg.get('home') or {}
                hr = cx.href(R, h.get('release') or h.get('single'), h.get('anchor'))
                if hr:
                    title = '<a href="%s" lang="ja">%s</a>' % (attr(hr), esc(t['title']))
            tags, sub_ = [], []
            non_vocal = is_non_vocal_program(t)
            if t['kind'] == 'se':
                if not non_vocal:
                    tags.append('<span class="tag">%s</span>' % esc(t.get('tagLabel') or '입장 SE'))
                sub_.append(esc(t.get('note') or '연주곡이 아니므로 곡 수·공연 녹음에 넣지 않는다 · 표기는 일본어 위키 기준'))
            if t.get('bonus'):
                tags.append('<span class="tag tag--bonus">Bonus Track</span>')
            if t.get('encore') and not non_vocal:
                tags.append('<span class="tag">%s</span>' % esc(t['encore']))
            if t.get('version') and t['title'] not in t['version'] and not non_vocal:
                tags.append('<span class="tag">%s</span>' % esc(t['version']))
            if t['kind'] == 'song' and not t.get('song') and not non_vocal:
                tags.append('<span class="tag">음반 미수록 제목</span>')
            c = C.get(t.get('concert') or '')
            if t['kind'] == 'song' and c and c.get('kind') == 'rehearsal':
                sub_.append('<span lang="ja">%s</span> · %s · <span lang="ja">%s</span> · 녹음일 미확인 · 관객 공연 아님' % (esc(c.get('venue') or ''), esc(c.get('recordingType') or ''), esc(c.get('tour') or '')))
            elif t['kind'] == 'song' and c and (t.get('bonus') or t.get('concert') != main_c):
                sub_.append('<span lang="ja">%s</span> · <span class="num">%s</span>' % (esc(c.get('venue') or '회장 미표기'), fd(c['date']) if c.get('date') else '날짜 미표기'))
            if t.get('ref'):
                d_id, no = t['ref'].rsplit('-', 1)
                d = next(x for x in v['discs'] if x['id'] == d_id)
                it = next(x for x in d['items'] if ('%02d' % x['no']) == no)
                sub_.append('같은 녹음: 영상 <a href="#%s">%s %s</a>' % (attr(t['ref']), esc(d['label']), esc(it['label'])))
            elif t.get('bonus'):
                sub_.append('CD에만 있는 녹음 · 전체 연속 %d번째' % t['seq'])
            alias = ''.join('<span class="anchor-alias" id="%s"></span>' % attr(x) for x in t.get('legacy', []))
            dur = ('<span class="dur num" aria-label="재생 시간 %s">%s</span>' % (esc(mmss(t['duration'])), esc(mmss(t['duration'])))) if t.get('duration') is not None else '<span class="dur"></span>'
            lis.append('<li id="%s"%s>%s<span class="no num">%s</span><span class="t">%s%s%s</span>%s</li>' % (
                attr(t['id']), ' class="is-se"' if t['kind'] == 'se' else '', alias, esc(t['label']), title, ''.join(' ' + x for x in tags),
                ('<small>%s</small>' % ' · '.join(sub_)) if sub_ else '', dur))
        mc = C.get(main_c)
        where = '; '.join('%s %s' % (esc(e['label']), esc(pos_name(pd) + ' — ' + media_name(v, e, pd))) for e, pd, _ in placements(v, cd['id']))
        meta = ['<b>수록 판</b> %s' % (where or esc(' · '.join(e['label'] for e in eds)))]
        if mc:
            meta.append('<b>공연</b> <span class="num">%s</span> <span lang="ja">%s</span>%s' % (fd(mc['date']) if mc.get('date') else '날짜 미표기', esc(mc.get('venue') or ''),
                                                                                      (' + 보너스 트랙 %d곡(다른 날)' % cd['bonusCount']) if cd['bonusCount'] else ''))
        meta.append('<b>트랙</b> %d%s' % (cd['trackCount'], (' · 곡 %d%s' % (cd['songCount'], (' · 입장 SE %d(곡 수에 넣지 않음)' % cd['seCount']) if cd['seCount'] else ''))
                                         if (cd['seCount'] or cd['bonusCount']) else ''))
        ext = ''
        if cd.get('runtimeExternal'):
            ext = ' <small>(외부 표기 %s, 차이 %+d초%s)%s</small>' % (esc(cd['runtimeExternal']), cd['runtimeDiff'], (' — ' + esc(cd['runtimeNote'])) if cd.get('runtimeNote') else '',
                                                                  refs.line(cd.get('runtimeExternalSources') or [], 'LIVE CD'))
        meta.append('<b>재생 시간</b> <span class="num">%s</span> <small>트랙별 표시 시간 합계</small>%s' % (esc(cd['runtime'] or '미확인'), ext))
        xev = [e for e in (cd.get('externalEvidence') or {}).get('contents', []) if e not in ('none',)]
        ev_head = cd.get('evidenceLabel') or '정식 발매 실물 CD 확인'
        meta.append('<b>근거</b> %s%s%s' % (esc(ev_head), (' · 외부 대조: %s' % evk(xev)) if xev else '', refs.line(cd['sources'], 'LIVE CD')))
        note = ('<p class="tracklist-note">%s</p>' % esc(cd['note'])) if cd.get('note') else ''
        if cd['numbering'] != 'confirmed':
            note += '<p class="cd-warn">트랙 번호 미확정: %s.</p>' % esc(cd.get('numberNote') or '')
        name = '%s_%s' % (v['slug'], cd['id'].replace('cd', 'live-cd'))
        tools = ('<div class="setlist-tools cd-tools"><button class="btn" type="button" data-copy-target="cd-text-%s">%s 복사</button>'
                 '<button class="btn" type="button" data-txt-target="cd-text-%s" data-txt-name="SPHILATZ_%s.txt">%s TXT</button><span class="muted" data-copy-msg role="status"></span></div>'
                 '<pre class="setlist-full" id="cd-text-%s" lang="ja" hidden>%s</pre>') % (cd['id'], esc(cd['label']), cd['id'], attr(name), esc(cd['label']), cd['id'], esc(cd_text(L, v, cd['id'])))
        panels.append('<div class="cd-panel" id="disc-%s" role="tabpanel" aria-labelledby="tab-%s" tabindex="0"><h3 class="subhead">%s <span class="badge badge--line">CD</span>'
                      ' <small class="muted num">%s</small></h3><ul class="cd-meta">%s</ul>%s<ol class="vlist cdlist">%s</ol>%s</div>' % (
                          cd['id'], cd['id'], esc(cd['label']), esc(cnt), ''.join('<li>%s</li>' % m for m in meta), note, ''.join(lis), tools))
    lead = '<p class="tracklist-note">%s</p>' % esc(st['note'])
    if st.get('evidenceText'):
        lead += '<p class="cd-evidence"><b>근거</b> %s%s</p>' % (esc(st['evidenceText']), refs.line(st.get('evidenceSources') or st.get('sources') or [], 'LIVE CD'))
    else:
        lead += ('<p class="cd-evidence"><b>근거</b> 정식 발매 실물 음반 확인 — 트랙 번호·순서·재생 시간은 %s 동봉 CD 실물 기준, '
                 '공연일·공연장은 공식 부클릿 확인.%s%s</p>') % (
            esc(ved['label'] if ved else '정식 발매판'), (' 다른 판(%s)에도 같은 CD가 들어 있다고 판 구성에 표기돼 있어 같은 목록을 쓴다.' % esc(' · '.join(e['label'] for e in eds if e is not ved))) if len(eds) > 1 else '',
            refs.line(['operator_rip_v603'], 'LIVE CD'))
    if any(cd.get('runtimeExternal') for cd in v['cds']):
        lead += '<p class="tracklist-note">재생 시간: 외부 표기와 몇 초 차이가 나는 것은 파일마다 초 단위로 표시된 시간을 더한 합계이기 때문일 수 있다(프레임 단위 TOC는 확인하지 않음) — 두 값을 함께 적는다.</p>'
    lead += ('<p class="tracklist-note">동봉 판: %s. 영상과 같은 녹음은 영상 항목과 같은 공연 녹음 기록을 가리키며 따로 세지 않는다.%s</p>' % (
        esc(' · '.join(e['label'] for e in eds)), ' 트랙 번호는 디스크마다 01부터인 실제 CD 번호다(전체 연속 번호가 아님).' if not single_lab else '')) if eds else ''
    if st.get('officialCount'):
        oc = st['officialCount']
        lead += '<p class="tracklist-note">곡 수: 공식 표기 %d곡 — %s%s</p>' % (oc['songs'], esc(oc['note']), refs.line([oc['source']], 'LIVE CD'))
    for x in st.get('resolved', []):
        lead += '<p class="tracklist-note">확인: %s.</p>' % esc(x)
    for x in st.get('conflicts', []):
        lead += '<p class="cd-warn">자료 충돌: %s.</p>' % esc(x)
    for x in st.get('digital', []):
        lead += '<p class="tracklist-note">음원 공개: %s%s</p>' % (esc(x['note']), refs.line(x['sources'], 'LIVE CD'))
    alias = '<span class="anchor-alias" id="disc-cd"></span>' if not any(cd['id'] == 'cd' for cd in v['cds']) else ''
    tablist = ('<div class="cd-tabs" role="tablist" aria-label="%s" hidden>%s</div>' % (esc('LIVE CD' if not single_lab else 'CD'), ''.join(tabs))) if len(v['cds']) > 1 else ''
    alltools = ''
    if len(v['cds']) > 1:
        alltools = ('<div class="setlist-tools" data-export="live-cd"><button class="btn" type="button" data-copy-target="cd-text-all">LIVE CD 전체 복사</button>'
                    '<button class="btn" type="button" data-txt-target="cd-text-all" data-txt-name="SPHILATZ_%s_live-cd.txt">LIVE CD 전체 TXT</button><span class="muted" data-copy-msg role="status"></span></div>'
                    '<details class="versions"><summary>LIVE CD 전체 형식 보기</summary><pre class="setlist-full" id="cd-text-all" lang="ja">%s</pre></details>') % (attr(v['slug']), esc(cd_text(L, v)))
    lab = 'LIVE CD' if not single_lab else 'CD'
    alltools += ('<div class="setlist-tools" data-export="live-cd-duration"><button class="btn" type="button" data-copy-target="cd-text-dur">재생 시간 포함 복사</button>'
                 '<button class="btn" type="button" data-txt-target="cd-text-dur" data-txt-name="SPHILATZ_%s_live-cd_duration.txt">재생 시간 포함 TXT</button><span class="muted" data-copy-msg role="status"></span></div>'
                 '<p class="tracklist-note">재생 시간 포함 형식은 곡 줄 끝에 탭과 재생 시간을 붙인다(위의 %s 목록 형식은 파일 이름용이라 재생 시간을 넣지 않는다).</p>'
                 '<pre class="setlist-full" id="cd-text-dur" lang="ja" hidden>%s</pre>') % (attr(v['slug']), lab, esc(cd_text(L, v, dur=True)))
    return RR.section('live-cd', lab, alias + lead + tablist + '<div class="cd-panels">%s</div>' % ''.join(panels) + alltools,
                      '%d장 · %d Tracks · %s' % (st['count'], st['trackTotal'], st['runtime']))


def promo_videos_html(v):
    """영상 작품 개요 공식 홍보 영상 카드 (AG-08 STEP 02 V02: 트레일러 → SPOT/홍보 → 발췌 라이브 우선순위)."""
    promos = v.get('promoVideos') or []
    if not promos:
        return ''
    cards = []
    for p in promos:
        vid = p.get('id')
        if not vid:
            continue
        kind = p.get('kind') or 'promo'
        label = p.get('label') or '공식 홍보 영상'
        play = p.get('play') or (label + ' 재생')
        title = p.get('title') or v['title']
        ch = p.get('channelName') or ''
        pub = p.get('publishedAt') or ''
        rel = p.get('relation') or ''
        meta = ['<span class="mv-kind">%s</span>' % esc(label), '<span lang="ja">%s</span>' % esc(title)]
        if rel and rel != label:
            meta.append('<span>%s</span>' % esc(rel))
        if pub:
            meta.append('<span class="num">공개 %s</span>' % esc(fd(pub)))
        if ch:
            meta.append('<span class="mv-src">출처: %s</span>' % esc(ch))
        cards.append(
            '<div class="mv-item" data-type="%s">'
            '<div class="mv" data-yt="%s" data-type="%s" data-label="%s" data-play="%s" data-title="%s">'
            '<a href="https://www.youtube.com/watch?v=%s" target="_blank" rel="noopener noreferrer">YouTube에서 %s 보기</a>'
            '</div>'
            '<p class="mv-info">%s</p>'
            '</div>' % (
                attr(kind), attr(vid), attr(kind), attr(label), attr(play), attr('%s — %s' % (title, label)),
                attr(vid), esc(label), ''.join(meta)
            )
        )
    if not cards:
        return ''
    multi_cls = ' overview-promo--multi' if len(cards) > 1 else ''
    return '<div class="overview-promo%s" aria-label="공식 홍보 영상"><div class="mv-group" aria-label="공식 홍보 영상 %d편">%s</div></div>' % (
        multi_cls, len(cards), ''.join(cards)
    )


def song_notes_section(v, refs, research=False):
    """영상 수록곡 해설(songNotes: 앵커 → title·label·body·refs·table).
    수록 내용 절의 기존 앵커(#v1-01 등)는 그대로 두고 note-<앵커>를 새로 쓰며,
    존재하지 않는 앵커나 위험 HTML은 fail-closed로 차단한다."""
    import content_render as CR
    import release_render as RR
    notes = v.get('songNotes') or {}
    if not notes:
        return '', None
    order = [anchor(d, it) for d in v['discs'] for it in d.get('items', [])] + [
        t['id'] for cd in (v.get('cds') or []) for t in cd.get('tracks', [])
    ]
    valid = set(order)
    invalid = [k for k in notes if k not in valid]
    if invalid:
        raise ValueError('영상 %s songNotes에 존재하지 않는 수록곡 앵커: %s' % (v.get('slug'), ', '.join(invalid)))
    ordered_keys = [k for k in sorted(notes, key=lambda x: order.index(x)) if research or not notes[k].get('hold')]
    if not ordered_keys:
        return '', None
    rows, idx_items = [], []
    for k in ordered_keys:
        s = notes[k]
        num_lbl = s.get('label') or ''
        title_txt = s.get('title') or ''
        nid = 'note-' + k
        idx_items.append(
            '<li><a href="#%s"><span class="num">%s</span> <span lang="ja">%s</span></a></li>'
            % (attr(nid), esc(num_lbl), esc(title_txt))
        )
        more_tbls = ''.join(CR.table(mt) for mt in (s.get('moreTables') or []))
        body_html = CR.attach(CR.paras(s.get('body')), refs.line(s.get('refs'), '곡별 해설 – ' + title_txt))
        rows.append(
            '<section class="chapter" id="%s" aria-labelledby="%s-t">'
            '<h3 id="%s-t"><a href="#%s"><span class="num">%s</span> <span lang="ja">%s</span></a></h3>'
            '%s%s%s</section>'
            % (
                attr(nid), attr(nid), attr(nid), attr(k), esc(num_lbl), esc(title_txt),
                body_html, CR.table(s.get('table')), more_tbls,
            )
        )
    nav_html = (
        '<nav class="chapter-index song-note-index" aria-label="곡별 해설 차례"><ol>%s</ol></nav>' % ''.join(idx_items)
    ) if len(rows) >= 6 else ''
    return RR.section('song-notes', '곡별 해설', '%s<div class="prose">%s</div>' % (nav_html, ''.join(rows)), '%d곡' % len(rows)), ('song-notes', '곡별 해설')


def render(cx, L, v, out_root, research, order):
    import release_render as RR
    import content_render as CR
    import lyrics_render as LR
    R = '../../../'
    v_lyr = LR.load(cx.A.id, v['slug'])
    C = {c['id']: c for c in L['concerts']}
    sub = {s['id']: s for s in L['subtypes']}
    src = {s['id']: s for s in L['sources']}
    refs = CR.Refs({k: {'title': s['title'], 'pub': s.get('pub'), 'url': s.get('url') or '', 'date': s.get('date'),
                        'kind': kind_label(s.get('kind')), 'note': ('열람 %s' % s['viewed'].replace('-', '.')) if s.get('viewed') else ''} for k, s in src.items()}, 1)
    cons = [c for c in concerts_of(L, v) if c['id'] != 'c-unknown']
    # 본편(영상·영화 디스크)의 공연 — 하나면 곡마다 반복하지 않고, 보너스·CD의 다른 공연 곡에만 공연 정보를 붙인다
    main_ids = list(dict.fromkeys(it['concert'] for d in v['discs'] if d['kind'] in ('video', 'film') for it in d.get('items', []) if it.get('concert') and it['concert'] != 'c-unknown'))
    multi = len(main_ids) > 1
    single = C[main_ids[0]] if len(main_ids) == 1 else None
    body, toc = [], []
    # 개요
    li_ = v.get('leadIntro') or {}
    lead_ = CR.attach(CR.paras(li_.get('body')), refs.line(li_.get('refs'), '소개')) if li_.get('body') else ''
    ov = lead_ + ''.join('<p>%s%s</p>' % (esc(t), refs.line(k, '개요')) for t, k in v['overview'])
    body.append(RR.section('overview', '개요', '<div class="prose">%s</div>%s' % (ov, promo_videos_html(v))))
    toc.append(('overview', '개요'))
    # 작품 해설 (STEP 11D — story가 있을 때만 출력, 없으면 기존 출력 바이트 동일)
    if v.get('story'):
        st_html, st_toc = CR.story(v, refs, R, research)
        if st_html:
            body.append(st_html)
            toc.append(st_toc)
    # 공통 메시지 카드 섹션 (부클릿 메시지·기고문 등)
    msg_html, msg_toc = CR.messages_section(v, refs)
    if msg_html:
        body.append(msg_html)
        toc.append(msg_toc)
    # 공통 제작진·참여진 섹션 (AG-06 R1)
    cr_html, cr_toc = CR.credits_section(v, refs)
    if cr_html:
        body.append(cr_html)
        toc.append(cr_toc)
    # 판 구성
    if v['editions']:
        rows = ''.join('<tr><th scope="row">%s</th><td data-l="발매일" class="num">%s</td><td data-l="형태">%s</td><td data-l="품번" class="num">%s</td><td data-l="구성·비고">%s</td></tr>' % (
            esc(e['label']), fd(e['date']) if e.get('date') else '표기 없음', esc(' + '.join(e.get('formats', [])) or '표기 없음'), esc(e.get('catalog') or '—'),
            esc(' · '.join(x for x in (e.get('content'), e.get('note'), e.get('runtime'), ('공식 목록 ' + e['official']) if e.get('official') else None, '팬클럽 회원 한정' if e.get('fc') else None) if x)))
            for e in v['editions'])
        body.append(RR.section('editions', '판 구성', '<div class="table-wrap"><table class="data-table stack"><thead><tr><th scope="col">판</th><th scope="col">발매일</th><th scope="col">형태</th>'
                                                     '<th scope="col">품번</th><th scope="col">구성·비고</th></tr></thead><tbody>%s</tbody></table></div>' % rows + media_specs_html(v, refs) + pkg_html(v, refs), '%d종' % len(v['editions'])))
        toc.append(('editions', '판 구성'))
    # 수록 내용(영상 디스크) — LIVE CD는 아래 「LIVE CD」 절에서 실물 디스크 단위로
    cd_of = {}
    for cd_, t_ in cd_tracks(v):
        if t_.get('perf') and t_.get('ref'):
            cd_of.setdefault(t_['perf'], []).append((cd_, t_))
    parts = []
    for d in v['discs']:
        eds = [e['label'] for e in v['editions'] if e['id'] in d.get('editions', [])]
        badge_val = d['badge'] if 'badge' in d else DISC_KO.get(d['kind'], d['kind'])
        badge_html = (' <span class="badge badge--line">%s</span>' % esc(badge_val)) if badge_val else ''
        disc_aliases = ''.join('<span class="anchor-alias" id="disc-%s"></span>' % attr(x) for x in d.get('legacyIds', []))
        head = '%s<h3 class="subhead" id="disc-%s">%s%s%s%s</h3>' % (
            disc_aliases, d['id'], esc(d['label']), badge_html, (' <small class="muted">%s</small>' % esc(' · '.join(eds))) if eds else '',
            (' <small class="muted num">%s</small>' % esc(d['runtime'])) if d.get('runtime') else '')
        wcard = work_intro_html(R, d, refs)
        note = ('<p class="tracklist-note">%s</p>' % esc(d['note'])) if d.get('note') else ''
        pl = placements(v, d['id'])
        if pl:
            note += '<p class="disc-where">실물 디스크: %s</p>' % ' · '.join('%s <b>%s</b>%s' % (
                esc(e['label']), esc(place_label(v, e, pd)), (' <small class="num">(%s)</small>' % esc(rng_label(d, rng))) if rng else '') for e, pd, rng in pl)
        its = d.get('items', [])
        lis = []
        for it in its:
            sg = cx.songs.get(it['song']) if it.get('song') else None
            t = '<span lang="ja">%s</span>' % esc(it['title'])
            if sg:
                h = sg.get('home') or {}
                hr = cx.href(R, h.get('release') or h.get('single'), h.get('anchor'))
                if hr:
                    t = '<a href="%s" lang="ja">%s</a>' % (attr(hr), esc(it['title']))
            tags = []
            non_vocal = is_non_vocal_program(it)
            if not non_vocal:
                if it.get('encore'):
                    tags.append('<span class="tag">%s</span>' % esc(it['label']))
                if it['kind'] in KIND_KO:
                    tags.append('<span class="tag">%s</span>' % KIND_KO[it['kind']])
                if it.get('version') and it['title'] not in it['version']:
                    tags.append('<span class="tag">%s</span>' % esc(it['version']))
                if it['kind'] in ('song', 'mv') and not it.get('song'):
                    tags.append('<span class="tag">음반 미수록 제목</span>')
                elif it['kind'] == 'song' and sg and (sg.get('home') or {}).get('type') == 'video':
                    tags.append('<span class="tag">영상 수록 오리지널</span>')
            sub_ = []
            c = C.get(it.get('concert') or '')
            if it.get('titleNote'):
                sub_.append(esc(it['titleNote']))
            if it['kind'] == 'song' and c and c.get('kind') == 'rehearsal':
                sub_.append('<span lang="ja">%s</span> · %s · <span lang="ja">%s</span> · 녹음일 미확인 · 관객 공연 아님' % (esc(c.get('venue') or ''), esc(c.get('recordingType') or '리허설 음원'), esc(c.get('tour') or '')))
            elif it['kind'] == 'song' and c and c['id'] != 'c-unknown' and (multi or not single or c['id'] != single['id']):
                sub_.append('<span lang="ja">%s</span> · <span class="num">%s</span>' % (esc(c.get('venue') or '회장 미표기'), fd(c['date']) if c.get('date') else '날짜 미표기'))
            if it.get('note'):
                sub_.append(esc(it['note']))
            cdp = cd_of.get(it.get('perf')) if it.get('perf') else None
            if cdp:
                sub_.append('같은 녹음: %s' % ' · '.join('<a href="#%s">%s %s</a>' % (attr(t_['id']), esc(cd_['label']), esc(t_['label'] if t_.get('discTrack') else '곡순 %d' % t_['order'])) for cd_, t_ in cdp))
            live_btn = ''
            if it.get('officialVideo') and not non_vocal:
                live_btn = '<a class="live-btn" href="https://www.youtube.com/watch?v=%s" target="_blank" rel="noopener noreferrer" aria-label="%s 공식 라이브 영상 보기 (YouTube)"><span class="live-btn-ico" aria-hidden="true">▶</span>Live</a>' % (
                    attr(it['officialVideo']), attr(it['title']))
            if it['kind'] == 'mv' and sg:
                mv = official_mv(cx, sg)
                if mv:
                    sub_.append('<a href="https://www.youtube.com/watch?v=%s" target="_blank" rel="noopener noreferrer">▶ 공식 MV</a>' % attr(mv))
            alias = ''.join('<span class="anchor-alias" id="%s"></span>' % attr(x) for x in it.get('legacy', []))
            li_cls = ' class="has-live"' if live_btn else ''
            anc = anchor(d, it)
            lyr_key = ''
            lrec = v_lyr.get(anc)
            if lrec and lrec.get('status') == 'lyrics' and lrec.get('stanzas') and LR.is_lyrics_allowed(cx.A.id, 'video', v['slug'], anc):
                lyr_key = '<!--LYRICS:vid-%s-->' % anc
                sref = '%s:video:%s:%s' % (cx.A.id, v['slug'], anc)
                cx.cards[lyr_key] = LR.card(anc, it['title'], lrec['stanzas'], edition=lrec.get('edition', ''), source_ref=sref, extra_style='grid-column:1/-1;margin-top:8px')
            lis.append((it['no'], '<li id="%s"%s>%s<span class="no num">%s</span><span class="t">%s%s%s</span>%s%s</li>' % (
                anc, li_cls, alias, esc(it['label'] if not it.get('encore') else ('%02d' % it['no'])), t, ''.join(' ' + x for x in tags),
                ('<small>%s</small>' % ' · '.join(sub_)) if sub_ else '', live_btn, lyr_key)))
        if lis:
            # 영상 디스크가 판에 따라 여러 장으로 나뉘는 자리(예: DVD 2장) — 목록을 나눠 표시(번호는 그대로)
            cuts = sorted(d.get('splits', []), key=lambda x: x['before'])
            lst, cur = '', []
            for no, li in lis:
                cut = next((x for x in cuts if x['before'] == no), None)
                if cut and cur:
                    lst += '<ol class="vlist">%s</ol>' % ''.join(cur)
                    lst += '<p class="vsplit"><span>%s</span> %s · 근거: %s%s</p>' % (esc(cut['label']), esc(cut['note']), evk(cut['evidence']), refs.line(cut['sources'], '디스크 분할'))
                    cur = []
                cur.append(li)
            lst += '<ol class="vlist">%s</ol>' % ''.join(cur)
        else:
            lst = '<p class="muted">수록 내용 표기를 확인하지 못했다.</p>'
        parts.append('<div class="vdisc%s">%s%s%s%s</div>' % (' vdisc--work' if wcard else '', head, wcard, note, lst))
    if single:
        c = single
        lead = '<p class="tracklist-note">본편 모든 곡: <span lang="ja">%s</span> · <span class="num">%s</span> <small>(%s)</small> — 곡마다 반복하지 않는다(다른 공연 녹음에만 따로 적고, 복사·TXT에는 곡마다 들어간다).</p>' % (
            esc(c.get('venue') or '회장 미표기'), fd(c['date']) if c.get('date') else '날짜 미표기', ev_text(c))
    elif multi:
        lead = '<p class="tracklist-note">여러 공연을 엮은 작품 — 곡마다 녹음 공연일·회장을 적는다.%s</p>' % (
            ' 곡별 공연 정보는 실물 음반 및 공연 기록을 바탕으로 정리했다.' if any(d.get('perTrackBasis') == 'user' for d in v['discs']) else '')
    else:
        lead = '<p class="tracklist-note">공식 페이지에 녹음 공연일·회장 표기가 없다.</p>' if v['subtype'] != 'mv' else ''
    vtxt = setlist_text(L, v, 'video')
    vtools = ('<div class="setlist-tools" data-export="video"><button class="btn" type="button" data-copy-target="video-text">영상 목록 복사</button>'
              '<button class="btn" type="button" data-txt-target="video-text" data-txt-name="%s">영상 목록 TXT</button><span class="muted" data-copy-msg role="status"></span></div>'
              '<pre class="setlist-full" id="video-text" lang="ja" hidden>%s</pre>') % (attr('SPHILATZ_%s_video.txt' % v['slug']), esc(vtxt))
    body.append(RR.section('contents', '수록 내용', lead + ''.join(parts) + vtools))
    toc.append(('contents', '수록 내용'))
    # 곡별 해설 (STEP 11D — songNotes가 있을 때만 출력, 없으면 기존 출력 바이트 동일)
    sn_html, sn_toc = song_notes_section(v, refs, research)
    if sn_html:
        body.append(sn_html)
        toc.append(sn_toc)
    # v6.0.2 LIVE CD — 실물 디스크 단위(탭), 디스크별·전체 복사·TXT
    if v.get('cds'):
        body.append(cd_section(cx, L, v, refs, R))
        toc.append(('live-cd', 'LIVE CD'))
    # 공연 정보 + 세트리스트 복사·TXT
    if cons:
        cl = []
        for c in cons:
            st = c.get('setlist', {})
            n = perf_count(v, c['id'])
            basis = ev_text(c)
            head_d = ('녹음일 미확인' if c.get('kind') == 'rehearsal' else '날짜 미표기') if not c.get('date') else fdw(c['date'])
            cl.append('<li><b class="num">%s</b>｜<span lang="ja">%s</span>%s<br><small>%s <span lang="ja">%s</span> · 이 작품 수록 %d곡(고유 녹음)%s · 근거: %s%s</small>%s</li>' % (
                head_d, esc(c.get('event') or c.get('tour') or '공연명 미표기'), (' <span class="tag">%s</span>' % esc(c['recordingType'])) if c.get('recordingType') else '',
                '녹음 장소' if c.get('kind') == 'rehearsal' else ('녹화 장소' if c.get('kind') == 'session' else '공연장'), esc(c.get('venue') or '미표기'), n,
                (' · 확인된 공연 전체 %d곡' % st['count']) if st.get('status') == 'full-confirmed' else '', basis, refs.line(c['sources'], '공연 정보'),
                ('<br><small class="muted">%s</small>' % esc(' / '.join(x for x in (c.get('note'), st.get('note')) if x))) if (c.get('note') or st.get('note')) else ''))
        txt = setlist_text(L, v)
        tools = ('<div class="setlist-tools" data-setlist="%s"><button class="btn" type="button" data-setlist-copy>세트리스트 복사</button>'
                 '<button class="btn" type="button" data-setlist-txt="%s">TXT 저장</button><span class="muted" data-setlist-msg role="status"></span></div>'
                 + ('<p class="tracklist-note">세트리스트 = 공연 정보 + 영상 목록%s. 영상 목록만·LIVE CD만 따로 내보내려면 각 절의 버튼을 쓴다.</p>' % (' + LIVE CD(디스크별 실제 번호)' if v.get('cds') else ''))
                 + '<details class="versions"><summary>전체 형식 보기</summary><pre class="setlist-full" id="setlist-text" lang="ja">%s</pre></details>') % (
            attr(v['slug']), attr('SPHILATZ_%s_setlist.txt' % v['slug']), esc(txt))
        body.append(RR.section('concerts', '공연 정보', '<ul class="bullets concert-list">%s</ul>%s' % (''.join(cl), tools), '%d개 공연' % len(cons)))
        toc.append(('concerts', '공연 정보'))
    # 공개·상영 / 공식 영상
    med = []
    for s in v.get('screenings', []):
        med.append('<li><b>%s</b> <span class="num">%s</span> — %s%s</li>' % (SCR_KO[s['type']], fd(s['date']) if s.get('date') else '날짜 미확인', esc(s['note']), refs.line(s.get('sources'), '공개·상영')))
    offs = [(d, it) for d in v['discs'] for it in all_items(d) if it.get('officialVideo')]
    emb = ''
    if offs:
        VT, AL = cx.VTYPES, cx.ALLOWED
        aud = {a['id']: a for a in json.loads(AP.cur().data('videos').read_text(encoding='utf-8'))['videos']}
        for d, it in offs:
            a = aud.get(it['officialVideo'], {})
            ch = AL.get(a.get('channelId'), {}).get('name', a.get('channelName', ''))
            emb += ('<div class="mv-item" data-type="live"><div class="mv" data-yt="%s" data-type="live" data-label="%s" data-play="%s" data-title="%s">'
                    '<a href="https://www.youtube.com/watch?v=%s" target="_blank" rel="noopener noreferrer">YouTube에서 공식 라이브 영상 보기</a></div>'
                    '<p class="mv-info"><span class="mv-kind">%s</span><span lang="ja">「%s」</span><span>%s %s</span><span class="mv-src">출처: %s</span></p></div>') % (
                attr(it['officialVideo']), attr(VT['live']['label']), attr(VT['live']['play']), attr('%s — %s' % (it['title'], v['title'])), attr(it['officialVideo']),
                VT['live']['label'], esc(it['title']), esc(d['label']), esc(it['label']), esc(ch))
        emb = '<div class="mv-group" aria-label="공식 라이브 영상 %d편">%s</div><p class="tracklist-note">공식 채널 게시 확인.</p>' % (len(offs), emb)
    for m in v.get('media', []):
        med.append('<li><b>%s</b> — %s%s</li>' % (esc(m['title']), esc(m['status']), refs.line(m.get('sources'), '공식 영상')))
    if med or emb:
        body.append(RR.section('media', '공개·상영과 공식 영상', ('<ul class="bullets">%s</ul>' % ''.join(med) if med else '') + emb))
        toc.append(('media', '공개·상영·영상'))
    # 관련 작품
    rel = []
    vids = {x['slug']: x for x in L['videos']}
    for rid, why in v.get('related', []):
        if rid in vids:
            x = vids[rid]
            rel.append(('../%s/index.html' % rid, x.get('cover'), '%s · <span class="num">%s</span> · %s' % (esc(TYPE_EN[x['subtype']]), sort_date(x)[:4], esc(why)), x['title']))
        else:
            w = cx.works.get(rid) or cx.singles.get(rid)
            h = cx.href(R, rid)
            if w and h:
                lab = RR.eyebrow_of(w) if rid in cx.works else '%s Single' % RR.ordn(w['no'])
                rel.append((h, w.get('cover'), '%s · <span class="num">%s</span> · %s' % (esc(lab), w['date'][:4], esc(why)), w['title']))
    if rel:
        body.append(RR.section('related', '관련 작품', '<div class="rel-block">%s</div>' % cx.mini(R, rel)))
        toc.append(('related', '관련 작품'))
    if research and v.get('holds'):
        body.append('<section class="section wrap" id="holds" data-status="draft" aria-labelledby="h-holds"><div class="section-head"><h2 id="h-holds">확인 필요 항목</h2>'
                    '<span class="badge badge--draft">연구본 전용</span></div><ul class="bullets">%s</ul></section>' % ''.join('<li>%s</li>' % esc(h) for h in v['holds']))
    for k in v['sources']:
        refs.mark([k], '기본 정보')
    body.append(RR.section('sources', '참고문헌', RR.refs_html(refs)))
    toc.append(('sources', '참고문헌'))
    # 기본 정보
    info = [('분류', '%s <small class="muted">%s</small>' % (esc(sub[v['subtype']]['labelKo']), esc(('공식 목록 ' + ' · '.join('video-%02d' % n for n in v['officialNo'])) if v['officialNo'] else '공식 디스코그래피 영상 목록 외')))]
    eds_d = list(dict.fromkeys((e['date'], e['label']) for e in v['editions'] if e.get('date')))
    if v.get('date') and v['editions'] and len({d for d, _ in eds_d}) > 1:
        info.append(('발매일', ' · '.join('<span class="num">%s</span> <small class="muted">%s</small>' % (fd(d), esc(l)) for d, l in eds_d)))
    elif v.get('date') and v['editions']:
        info.append(('발매일', '<span class="num">%s</span>' % fd(v['date'])))
    elif v['editions']:
        info.append(('발매일', esc(v.get('dateNote') or '표기 없음')))
    else:
        info.append(('패키지', '없음 — 극장·온라인 공개 작품'))
    for s in v.get('screenings', []):
        info.append((SCR_KO[s['type']], '<span class="num">%s</span>' % fd(s['date']) if s.get('date') else '날짜 미확인'))
    if single:
        c = single
        lab_d, lab_v = ('녹화일', '녹화 장소') if c.get('kind') == 'session' else ('공연일', '공연장')
        info.append((lab_d, ('<span class="num">%s</span>' % fd(c['date'])) if c.get('date') else '표기 없음'))
        info.append((lab_v, ('<span lang="ja">%s</span>%s' % (esc(c['venue']), (' <small class="muted" lang="ja">%s</small>' % esc(c['place'])) if c.get('place') else '')) if c.get('venue') else '표기 없음'))
        if c.get('event') or c.get('tour'):
            info.append(('공연명', '<span lang="ja">%s</span>' % esc(c.get('event') or c.get('tour'))))
        others = [x for x in cons if x['id'] != c['id']]
        if others:
            info.append(('다른 녹음', '보너스·CD %d개 공연 — 공연 정보 참고' % len(others)))
    elif cons:
        ds = sorted(c['date'] for c in cons if c.get('date'))
        info.append(('공연', '%d개 공연%s — 곡별 표기' % (len(cons), (' · <span class="num">%s–%s</span>' % (ds[0][:4], ds[-1][:4])) if ds else '')))
    elif v['subtype'] != 'mv':
        info.append(('공연', '표기 없음'))
    fm = formats(v)
    if fm:
        info.append(('형태', esc(' · '.join(fm))))
    if v.get('cds'):
        st = v['cdSet']
        info.append(('LIVE CD' if v['cds'][0]['label'] != 'CD' else 'CD', '<a href="#live-cd">%d장 · %d Tracks · %s</a> <small class="muted">%s</small>' % (
            st['count'], st['trackTotal'], esc(st['runtime']), esc(st.get('editionLabel') or '전 판 동봉'))))
    cats = [e['catalog'] for e in v['editions'] if e.get('catalog')]
    if cats:
        info.append(('품번', '<span class="num">%s</span>' % esc(' / '.join(cats))))
    rt_text = _hero_runtime_text(v)
    if rt_text:
        info.append(('러닝타임', esc(rt_text)))
    aud_text = _hero_audio_text(v)
    if aud_text:
        info.append(('음향 사양', esc(aud_text)))
    if v.get('availability'):
        info.append(('판매', esc(v['availability'])))
    i = order.index(v)
    pager = RR.pager_links(order[i - 1] if i else None, order[i + 1] if i + 1 < len(order) else None, lambda x: '../%s/index.html' % x['slug'],
                           lambda x: TYPE_EN[x['subtype']], ('첫 영상 작품', '최신 영상 작품'))
    cover = AP.cur().cover_url(R, v['coverLarge']) if v.get('coverLarge') else None
    eyebrow = TYPE_EN[v['subtype']]
    ko = '%s · %s' % (sub[v['subtype']]['labelKo'], sort_date(v)[:4] if v.get('date') else '발매일 미표기')
    clab = v.get('coverLabel') or '영상물 표지'
    page = RR.page_shell(cx, R, v['slug'], eyebrow, v['title'], v['fullTitle'] if v['fullTitle'] != v['title'] else None, esc(ko), cover, v['title'] + ' ' + clab, info, '',
                         ''.join('<a href="#%s">%s</a>' % (a, esc(l)) for a, l in toc), ''.join(body), pager,
                         '%s — %s %s. 수록 내용, 공연일·공연장, 판 구성.' % (v['title'], AP.cur().label_ko(), sub[v['subtype']]['labelKo']), cover_label=clab)
    page = page.replace('<meta property="og:type" content="music.album">', '<meta property="og:type" content="video.other">')
    out = pathlib.Path(out_root) / AP.cur().page_dir / 'videos' / v['slug'] / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding='utf-8', newline='\n')
    return {'slug': v['slug'], 'items': sum(len(all_items(d)) for d in v['discs']), 'concerts': len(cons), 'cds': len(v.get('cds', [])), 'cdTracks': len(cd_tracks(v))}


def main(cx, out_root, research):
    L = load(cx.A.id)        # v8.0: 아티스트별 라이브 데이터(없으면 영상 페이지를 만들지 않는다)
    if not L:
        return []
    order = sorted(L['videos'], key=sort_date)
    return [render(cx, L, v, out_root, research, order) for v in order]
