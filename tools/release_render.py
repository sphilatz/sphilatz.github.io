#!/usr/bin/env python3
"""비정규 발매물·싱글 상세 페이지 (v5.6)

정규 앨범 18장(tools/migrate_album.py)과 같은 디자인·마크업으로, 기존 HTML 없이 데이터에서 페이지를 만든다.
  음반: <artist>/albums/<id>/index.html      ← data/releases/<artist>/<id>.json · 해설(data/content) · data/lyrics/<artist>/<id>.json
  싱글: <artist>/singles/single-NN/index.html ← data/singles/<artist>.json
곡 정보(크레딧·관련 싱글·버전 비교·가사·영상)는 공통 곡 데이터(data/songs/<artist>.json, tools/songs_build.py)에서 가져온다.
v8.0: 아티스트 인자(main(..., artist)). 경로·이름·테마 키는 tools/artist_profile.py가 정한다.
      새 아티스트는 정규 앨범(category studio)도 이 도구로 만든다 — 옛 페이지 변환(migrate_album.py)은 스핏츠 정규 앨범 18장 전용.
가사·해설은 곡의 home(대표 수록 위치) 한 곳에만 두고, 다른 음반의 같은 곡은 home으로 연결한다 — 같은 데이터를 두 번 관리하지 않는다.
공개용(--no-notes): 공개 권한이 확인된 곡(data/lyrics-public.json) 외에는 가사 카드가 없고, 보류 항목을 출력하지 않는다.
사용: python3 tools/release_render.py [--out DIR] [--no-notes]
표준 라이브러리만 사용한다."""
import argparse, html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import migrate_album as M
import content_render as CR
import lyrics_render as LR
import live_render as LV
import artist_profile as AP
import video_catalog as VC
import research_render as RES
from songs_build import key as skey

HERE = pathlib.Path(__file__).resolve().parent.parent
esc = lambda s: html.escape(str(s), quote=False)
attr = lambda s: html.escape(str(s), quote=True)
TYPE_KO = {'Special Album': '스페셜 앨범', 'Mini Album': '미니 앨범', 'EP': 'EP', 'Single Collection': '싱글 컬렉션', 'Box Set': 'BOX 세트',
           'Digital Playlist': '디지털 플레이리스트', 'Best Album': '베스트 앨범', 'Digital Best Album': '디지털 베스트 앨범',
           'Asia Best Album': '아시아 한정 베스트 앨범', 'Coupling Collection': '커플링 컬렉션', 'Live Album': '라이브 앨범',
           'Mini Album (Indies)': '인디즈 미니 앨범', 'Single': '싱글',
           'Studio Album': '정규 앨범'}   # v8.0: 새 아티스트의 정규 앨범도 데이터에서 만든다(스핏츠 정규 앨범은 옛 페이지 변환 — 이 표를 쓰지 않음)
ROLE_KO = {'title': '표제곡', 'double-a': '양A면', 'coupling': '커플링'}
FULL_CATS = ('special', 'ep')          # 모든 곡에 곡 항목을 두는 분류(신곡·커플링 모음). 컴필레이션은 home 곡·고유 판본만.
BEST_TYPES = ('Best Album', 'Digital Best Album', 'Asia Best Album', 'Single Collection', 'Box Set', 'Digital Playlist')


def is_best_album(w):
    """베스트 앨범/싱글 컬렉션 등 컴필레이션 판정(L01: 원래 수록 정규 앨범·싱글이 있는 곡의 중복 가사 카드 억제)."""
    return bool(w and w.get('type') in BEST_TYPES)


def ordn(n):
    return '%d%s' % (n, {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10 if n % 100 not in (11, 12, 13) else 0, 'th'))


def fdate(d):
    return (d or '').replace('-', '.')


def single_label(s):
    return s.get('seqLabel') or ('%s Single' % ordn(s['no']))


def eyebrow_of(w):
    if w['category'] == 'studio':
        return 'Studio Album %d' % w['seq']
    if w['category'] == 'singles':
        return w.get('seqLabel') or ('%s Single' % ordn(w['seq']))
    if w['category'] == 'special':
        return 'Special Album %d' % w['seq']
    return w['type']


class Ctx:
    def __init__(self, research, artist='spitz'):
        self.research = research
        self.A = A = AP.use(artist)           # v8.0: 아티스트별 경로·이름·이름공간
        self.D = json.loads(A.data('discography').read_text(encoding='utf-8'))
        self.works = {w['id']: w for w in self.D['works']}
        sp = A.data('singles')
        self.S = json.loads(sp.read_text(encoding='utf-8'))['singles'] if sp.exists() else []
        self.singles = {s['id']: s for s in self.S}
        so = A.data('songs')
        self.songs = {s['id']: s for s in json.loads(so.read_text(encoding='utf-8'))['songs']} if so.exists() else {}
        ovp = HERE / ('data/songs/%s-overrides.json' % A.id)
        self.song_aliases = json.loads(ovp.read_text(encoding='utf-8')).get('aliases', {}) if ovp.exists() else {}
        self.songs_by_title = {skey(s['title']): s for s in self.songs.values() if s.get('title')}
        self.rel = {f.stem: json.loads(f.read_text(encoding='utf-8')) for f in sorted(A.data('releases').glob('*.json'))}
        if A.data('videos').exists():
            self.VIDS, self.VTYPES, self.ALLOWED = M.load_video_audit(A.id)   # 허용 채널 = 이 아티스트의 officialChannels × channelPolicy
        else:
            self.VIDS, self.VTYPES, self.ALLOWED = [], json.loads((HERE / 'data/artists.json').read_text(encoding='utf-8'))['videoTypes'], {}
        self.vc = VC.SongVideoCatalog(A.id, self.VIDS, self.VTYPES, self.ALLOWED, self.songs)
        self.PUBLIC = LR.public_allowlist()
        self.credits = {}
        cp = A.data('credits')
        if cp.exists():
            for a in json.loads(cp.read_text(encoding='utf-8'))['albums']:
                for t in a['tracks']:
                    self.credits[(a['slug'], t['track'])] = t
        self.lyr = {}
        cp2 = HERE / 'data/lyrics/compare' / (A.id + '.json')   # 연구용 전용(가사 원문 구절) — 공개 빌드에서는 읽지 않는다
        self.lcmp = json.loads(cp2.read_text(encoding='utf-8'))['pairs'] if (research and cp2.exists()) else {}
        self.cards = {}          # 자리표시 → 가사 카드 HTML (mark_ja 뒤에 끼운다)
        self.by_place = {(a['release'], a['anchor']): sg for sg in self.songs.values() for a in sg['appearances']}
        self.by_single = {(x['single'], x['track']): sg for sg in self.songs.values() for x in sg['singles']}
        self.live = LV.load(A.id)                               # v6.0: 라이브·영상 작품
        self.live_idx = LV.song_index(self.live) if self.live else {}
        self.res_store = RES.ResearchStore(A.id)                # 확장 연구 아카이브(data/research/<artist>/)

    def live_block(self, R, sg):
        """곡 항목의 「라이브·영상 수록」 미니 카드(접기). 수록 영상이 없으면 빈 문자열."""
        return LV.live_block(self, R, sg, self.live, self.live_idx) if (self.live and sg) else ''

    def lyrics(self, rid):
        if rid not in self.lyr:
            self.lyr[rid] = LR.load(self.A.id, rid)
        return self.lyr[rid]

    def song(self, title):
        if not title:
            return None
        k = skey(title)
        if k in self.songs:
            return self.songs[k]
        if title in self.song_aliases:
            ak = skey(self.song_aliases[title]['song'])
            if ak in self.songs:
                return self.songs[ak]
        return self.songs_by_title.get(k)

    def href(self, R, rid, anchor=None):
        tail = ('#' + anchor) if anchor else ''
        if rid in self.singles:
            return '%s%s/singles/%s/index.html%s' % (R, self.A.page_dir, rid, tail)
        w = self.works.get(rid)
        if w and w.get('page') and w.get('pageStatus') == 'v5':
            return '%s%s%s' % (R, w['page'], tail)
        return None

    def home_label(self, sg):
        h = sg.get('home', {})
        if h.get('type') == 'single':
            s = self.singles[h['single']]
            return '%s 「%s」' % (single_label(s), s['title']), h['single'], h['anchor']
        w = self.works.get(h.get('release'), {})
        a = h.get('anchor', '')
        m = re.search(r'(\d+)$', a)
        tail = (' 보너스 %d' % int(m.group(1))) if a.startswith('bonus') else ((' TRACK %d' % int(m.group(1))) if m else '')
        return '『%s』%s' % (w.get('title', h.get('release')), tail), h.get('release'), a

    def credit_html(self, sg, writing_only=False):
        """곡 크레딧 한 줄. writing_only: 다른 녹음(데모·인디즈판·별도 믹스 등) — 편곡은 녹음마다 다를 수 있으므로 작사·작곡만 쓴다."""
        h = sg.get('home', {})
        rec = self.credits.get((h.get('release'), h.get('anchor')))
        if writing_only:
            roles = ((rec or {}).get('roles') or (sg.get('credits') or {}).get('roles') or {})
            roles = {k: v for k, v in roles.items() if k in ('lyrics', 'music') and v}
            return (M.credit_line({'roles': roles}) + ' · 이 판의 편곡 표기는 확인하지 못함') if roles else ''
        if rec and rec.get('roles'):
            return M.credit_line(rec)
        c = sg.get('credits')
        if not (c and c.get('roles')):
            return ''
        r = dict(c['roles'])
        join = r.pop('arrangementJoin', None) or c.get('arrangementJoin')
        line = M.credit_line({'roles': r})
        if join == 'with' and r.get('arrangement'):
            nm = '<span lang="ja">%s</span>' % esc(self.A.name)
            line = line.replace(' &amp; ' + nm, ' with ' + nm)
        if r.get('strings'):
            line += ' · 스트링스 편곡 ' + ' &amp; '.join('<span lang="ja">%s</span>' % esc(n) for n in r['strings'])
        if c.get('note'):
            line += ' <small class="muted">(%s)</small>' % esc(c['note'])
        return line

    # ---- 관련 항목 미니 카드 (64px 재킷) ---------------------------------------------
    def mini(self, R, items):
        li = ''.join('<li><a href="%s"><span class="rel-cover">%s</span><span class="rel-text"><small>%s</small><b lang="ja">%s</b></span></a></li>'
                     % (attr(h), ('<img src="%s" alt="" width="64" height="64" loading="lazy" decoding="async">' % attr(self.A.cover_url(R, c))) if c
                        else '<span class="rel-empty" aria-hidden="true"></span>', m, esc(t)) for h, c, m, t in items)
        return '<ul class="rel-list">%s</ul>' % li

    def related_singles(self, R, sg, exclude=None):
        items, seen = [], set()
        for x in sg.get('singles', []):
            if x['single'] == exclude or (x['single'], x['track']) in seen:
                continue
            seen.add((x['single'], x['track']))
            s_obj = self.singles.get(x['single'], {})
            sl = single_label(s_obj) if s_obj else ('%s Single' % ordn(x['no']))
            dig_tag = ' · 디지털' if (x.get('digitalOnly') and 'Digital' not in sl) else ''
            meta = '%s · <span class="num">%s</span> · %s%s%s' % (esc(sl), fdate(x['date']), ROLE_KO.get(x['role'], x['role']),
                                                                       (' · %s' % esc(x['version'])) if x.get('version') else '', dig_tag)
            items.append((self.href(R, x['single'], 'track-%02d' % x['track']), s_obj.get('cover'), meta, x['title']))
        if not items:
            return ''
        return '<div class="rel-block"><div class="label">관련 싱글</div>%s</div>' % self.mini(R, items)

    def appearances(self, R, sg, exclude=None, skip=(), label='수록 음반'):
        items, seen = [], set()
        for a in sorted(sg.get('appearances', []), key=lambda a: a.get('date') or ''):
            if a['release'] == exclude or a['release'] in seen or a['release'] in skip:
                continue
            w = self.works.get(a['release'])
            h = self.href(R, a['release'], a['anchor']) if w else None
            if not h:
                continue
            seen.add(a['release'])
            meta = '%s · <span class="num">%s</span>%s' % (esc(eyebrow_of(w)), fdate(w['date'])[:4], (' · %s' % esc(a['version'])) if a.get('version') else '')
            items.append((h, w.get('cover'), meta, w['title']))
        if not items:
            return ''
        return '<div class="rel-block"><div class="label">%s</div>%s</div>' % (label, self.mini(R, items))

    def song_anchor_in(self, sg, work_id, version_label=None):
        """곡 객체(sg)에서 특정 작품(싱글/음반)의 정확한 트랙 앵커를 찾는다. 모호하면 None 반환(임의 연결 금지)."""
        if not sg or not work_id:
            return None
        vnorm = (version_label or '').strip().lower()
        if work_id in self.singles:
            cands = [x for x in sg.get('singles', []) if x['single'] == work_id]
            if len(cands) == 1:
                return 'track-%02d' % cands[0]['track']
            if len(cands) > 1 and vnorm:
                matched = [x for x in cands if (x.get('version') or '').strip().lower() == vnorm]
                if len(matched) == 1:
                    return 'track-%02d' % matched[0]['track']
                if not any(x.get('version') for x in matched):
                    base_cands = [x for x in cands if not x.get('version')]
                    if len(base_cands) == 1 and 'instrumental' not in vnorm and 'live' not in vnorm and 'remix' not in vnorm:
                        return 'track-%02d' % base_cands[0]['track']
            return None
        cands = [a for a in sg.get('appearances', []) if a['release'] == work_id]
        if len(cands) == 1:
            return cands[0]['anchor']
        if len(cands) > 1 and vnorm:
            matched = [a for a in cands if (a.get('version') or '').strip().lower() == vnorm]
            if len(matched) == 1:
                return matched[0]['anchor']
            matched2 = [a for a in cands if (a.get('version') or '') and (a['version'].strip().lower() in vnorm or vnorm in a['version'].strip().lower())]
            if len(matched2) == 1:
                return matched2[0]['anchor']
            base_cands = [a for a in cands if not a.get('version') and not a.get('edition')]
            if len(base_cands) == 1:
                return base_cands[0]['anchor']
        return None

    def versions(self, R, sg):
        vs = sg.get('versions')
        if not vs:
            return ''
        rows = []
        for v in vs:
            where = []
            for w in v.get('where', []):
                anc = self.song_anchor_in(sg, w, v.get('label'))
                h = self.href(R, w, anc)
                lab = ('%s Single' % ordn(self.singles[w]['no'])) if w in self.singles else '『<span lang="ja">%s</span>』' % esc(self.works.get(w, {}).get('title', w))
                where.append(('<a href="%s">%s</a>' % (attr(h), lab)) if h else lab)
            rows.append('<tr><th scope="row" data-l="버전">%s</th><td data-l="수록">%s</td><td data-l="확인된 차이">%s</td></tr>'
                        % (esc(v['label']), ', '.join(where) or '—', esc(v['diff']) if v.get('diff') else '<span class="muted">비교 기준</span>'))
        return ('<details class="versions"><summary>발매 버전 비교 <span class="muted">%d</span></summary><div class="table-wrap"><table class="data-table stack">'
                '<thead><tr><th scope="col">버전</th><th scope="col">수록</th><th scope="col">확인된 차이</th></tr></thead><tbody>%s</tbody></table></div>'
                '<p class="tracklist-note">공식 표기·자료로 확인한 차이만 적었다. 음원을 직접 들어 비교하지 않았다.</p></details>' % (len(vs), ''.join(rows)))

    def lyrics_compare(self, R, sg, page_id, anchor):
        """가사 버전 비교(v5.6.1): 초기판 ↔ 정식판. 두 판 링크(양방향) + 표.
        공개용: 원문 없이 바뀐 위치·성격 요약(overrides.lyricsCompare). 연구용: 원문 구절·비교 문서 해석(data/lyrics/compare)까지."""
        lc = (sg or {}).get('lyricsCompare')
        if not lc:
            return ''
        def ref(x, kind):
            here = x['release'] == page_id and x['anchor'] == anchor
            h = '#' + x['anchor'] if x['release'] == page_id else self.href(R, x['release'], x['anchor'])
            lab = '<span lang="ja">%s</span>' % esc(x['label'])
            return '<li><span class="k">%s</span> %s <small class="muted">%s%s</small></li>' % (
                kind, ('<a href="%s">%s</a>' % (attr(h), lab)) if h else lab, esc(x['where']), ' · 이 항목' if here else '')
        links = '<ul class="lc-links">%s%s</ul>' % (ref(lc['early'], '초기판'), ref(lc['official'], '정식판'))
        rows = ''.join('<tr><th scope="row" data-l="위치">%s</th><td data-l="바뀐 점">%s</td></tr>' % (esc(r['where']), esc(r['summary'])) for r in lc['rows'])
        table = ('<div class="table-wrap"><table class="data-table stack"><thead><tr><th scope="col">위치</th><th scope="col">바뀐 점(요약)</th></tr></thead>'
                 '<tbody>%s</tbody></table></div>' % rows)
        rp = self.lcmp.get(lc['id'])
        research = ''
        if rp:
            rr = ''.join('<tr><th scope="row" data-l="위치">%s</th><td data-l="초기판" lang="ja">%s</td><td data-l="정식판" lang="ja">%s</td><td data-l="의미 변화">%s</td></tr>'
                         % (esc(r['where']), esc(r['early']), esc(r['official']), esc(r['meaning'])) for r in rp['rows'])
            research = ('<div class="lc-research" data-status="draft"><div class="label"><span class="badge badge--draft">연구본 전용</span> 원문 대조</div>'
                        '<div class="table-wrap"><table class="data-table stack"><thead><tr><th scope="col">위치</th><th scope="col">초기판</th><th scope="col">정식판</th>'
                        '<th scope="col">의미 변화</th></tr></thead><tbody>%s</tbody></table></div><p class="tracklist-note">비교 분석 문서의 해석: %s</p>'
                        '<p class="tracklist-note">출처: 사용자 제공 비교 분석 문서(2026-12-05) — 변경 위치·개수는 가사 데이터 구절 대조로 확인. 편집자의 독해이며 멤버의 확인된 발언이 아니다.</p></div>'
                        % (rr, esc(rp['reading'])))
        return ('<section class="lyr-compare" aria-labelledby="lc-%s-%s"><h4 class="lc-title" id="lc-%s-%s">가사 버전 비교 <small class="muted">%s</small></h4>%s%s'
                '<p class="lc-common">%s</p><p class="tracklist-note">%s</p>%s</section>'
                % (lc['id'], anchor, lc['id'], anchor, esc(lc['stats']), links, table, esc(lc['common']), esc(lc['note']), research))

    def videos_html(self, name, slug, aid, types=None, sg=None, mode='studio', is_home=True, skip_shared=False):
        primary, more_live = self.vc.resolve(
            song_id=(sg or {}).get('id'), slug=slug, anchor=aid, mode=mode, is_home=is_home, skip_shared=skip_shared
        )
        if types:
            primary = [(v, a) for v, a in primary if a['type'] in types]
            more_live = [(v, a) for v, a in more_live if a['type'] in types]
        if not primary and not more_live:
            return '', [], []
        return self.vc.render_html(name, primary, more_live), primary, more_live

    def video_badges(self, primary, more_live=()):
        vids = list(primary) + list(more_live)
        if not vids:
            return '<span></span>'
        ts = list(dict.fromkeys(a['type'] for _, a in vids))
        return '<span class="badges">%s</span>' % ''.join(
            '<span class="badge" title="%s">%s</span>' % (attr(self.VTYPES[t]['label']), esc(self.VTYPES[t]['badge']))
            for t in ts
        )

    def lyric_card(self, rid, anchor, name, cid, work_type='album'):
        """(자리표시, 곡 정보 라벨). 참조(ref)는 따라가서 원본 한 벌을 쓴다. 단일 사이트: 5튜플 게시 권한 확인 곡만."""
        rec = self.lyrics(rid).get(anchor) if rid else None
        src = (rid, anchor)
        src_wt = work_type
        if rec and rec.get('status') == 'ref':
            src = (rec['ref']['file'], rec['ref']['track'])
            src_wt = 'single' if src[0] in self.singles else ('video' if (self.live and any(v['slug'] == src[0] for v in self.live.get('videos', []))) else 'album')
            rec = self.lyrics(src[0]).get(src[1])
        if not rec:
            return '', ''
        if rec.get('status') in ('instrumental', 'no-lyrics'):
            return '', LR.meta_label(rec)
        if rec.get('status') != 'lyrics' or not LR.is_lyrics_allowed(self.A.id, src_wt, src[0], src[1]):
            return '', ''
        nmiss = sum(1 for st in rec['stanzas'] for l in st if not (l[1] and l[2]))
        note = (' · <span class="lyr-miss">발음·번역 자료 없는 줄 %d</span>' % nmiss) if nmiss else ''
        key = '<!--LYRICS:%s-->' % cid
        sref = '%s:%s:%s:%s' % (self.A.id, src_wt, src[0], src[1])
        self.cards[key] = LR.card(cid, name, rec['stanzas'], legend_note=note, edition=rec.get('edition', ''), source_ref=sref)
        return key, ''

    def song_article(self, R, page_id, anchor, no_label, meta_label, t, sg, full, story='', single_ctx=False, video_mode=None):
        name = t['title']
        tags = []
        if single_ctx:
            tags.append(ROLE_KO.get(t.get('role'), ''))
        if t.get('version') and t['version'] not in name:
            tags.append('<span class="tag">%s</span>' % esc(t['version']))
        if (sg or {}).get('cover'):
            tags.append('<span class="tag">커버 · 원곡 <span lang="ja">%s</span></span>' % esc(sg['cover']['originalArtist']))
        own = sg and sg.get('home', {}).get(('single' if single_ctx else 'release')) == page_id and sg['home'].get('anchor') == anchor
        tc_head, tc_detail = _track_credit_lines(t.get('trackCredits'))
        credit = tc_head if tc_head else (self.credit_html(sg, writing_only=bool(t.get('version')) and not own) if sg else '')
        mv, lyr, vids_meta = '', '', ''
        vmode = video_mode if video_mode is not None else ('single' if single_ctx else 'studio')
        if vmode != 'none':
            mv, vids, more_live = self.videos_html(
                name, page_id, anchor, sg=sg, mode=vmode, is_home=bool(own), skip_shared=VC.should_skip_shared(t)
            )
            all_vids = list(vids) + list(more_live)
            if all_vids:
                vids_meta = ' · ' + ' / '.join(dict.fromkeys(self.VTYPES[a['type']]['label'] for v, a in all_vids))
        if full:
            lyr, lab = self.lyric_card(page_id, anchor, name, anchor, work_type='single' if single_ctx else 'album')
            if lab:
                tags.append('<span class="tag">%s</span>' % esc(lab))
        rel = []
        if sg:
            rel.append(self.related_singles(R, sg, exclude=page_id if single_ctx else None))
            if single_ctx:
                rel.append(self.appearances(R, sg))
            elif full:
                rel.append(self.appearances(R, sg, exclude=page_id, skip=M.COMPILATION_SKIP if self.A.legacy else (), label='다른 수록 음반'))
            if full or single_ctx:
                rel.append(self.live_block(R, sg))
        link = ''
        if sg and sg.get('home') and not own:   # home이 다른 곳이면 늘 연결(공개본처럼 가사 카드가 없을 때도 빈 항목이 되지 않게)
            lab, hr, ha = self.home_label(sg)
            h = self.href(R, hr, ha)
            if h and hr != page_id:
                link = '<p class="song-link">가사·곡 해설 → <a href="%s" lang="ja">%s</a></p>' % (attr(h), esc(lab))
        live_src = ('<span class="live-src">｜%s</span>' % esc(t['liveSource'])) if t.get('liveSource') else ''
        head = ('<header class="song-head"><span class="no" aria-hidden="true">%s</span><div><h3 id="%s-t" lang="ja">%s%s</h3>'
                '<div class="meta">%s%s%s</div>%s</div></header>'
                % (no_label, anchor, esc(name), live_src, meta_label, ''.join(' · ' + x for x in tags if x), vids_meta,
                   ('<div class="song-credit">%s</div>' % credit) if credit else ''))
        vers = self.versions(R, sg) if (sg and full) else ''
        if sg and (full or single_ctx or t.get('version')):
            vers += self.lyrics_compare(R, sg, page_id, anchor)
        relh = ''.join(rel)
        relh = ('<div class="rel-row">%s</div>' % relh) if relh else ''
        callout = ''
        if sg and self.res_store and self.res_store.enabled:
            co_html = RES.render_song_callout(self.res_store, sg.get('id'), R)
            if co_html:
                ckey = '<!--RES_CO:%s:%s-->' % (page_id, anchor)
                self.cards[ckey] = co_html
                callout = ckey
        return '<article class="song%s" id="%s" aria-labelledby="%s-t">%s<div class="song-body">%s%s%s%s%s%s%s%s</div></article>' % (
            '' if full else ' song--compact', anchor, anchor, head, mv, lyr, tc_detail, link, story, vers, relh, callout)


def refs_html(refs):
    if not refs.order:
        return ''
    items = []
    for k in refs.order:
        d = refs.defs[k]
        n = refs.num(k)
        t = esc(d['title'])
        t = ('<a href="%s" target="_blank" rel="noopener noreferrer">%s</a>' % (attr(d['url']), t)) if d.get('url') else t
        meta = ' · '.join(x for x in (d.get('pub'), d.get('date'), d.get('kind')) if x)
        items.append('<li id="ref-%d">%s<span class="use">%s</span>%s<span class="use">참고 항목: %s</span></li>' % (
            n, t, esc(meta), ('<span class="use">%s</span>' % esc(d['note'])) if d.get('note') else '', esc(', '.join(refs.used.get(k, [])))))
    return '<ol class="refs" start="%d">%s</ol>' % (refs.start, ''.join(items))


def section(sid, title, inner, meta=''):
    return ('<section class="section wrap" id="%s" aria-labelledby="h-%s"><div class="section-head"><h2 id="h-%s">%s</h2>%s</div>%s</section>'
            % (sid, sid, sid, esc(title), ('<span class="meta">%s</span>' % meta) if meta else '', inner))


def pager_links(prev, nxt, href, label, ends):
    a = ('<a class="prev" href="%s"><span><small>← 이전 · %s</small><b lang="ja">%s</b></span></a>' % (attr(href(prev)), esc(label(prev)), esc(prev['title']))) if prev \
        else '<span class="end">%s</span>' % ends[0]
    b = ('<a class="next" href="%s"><span><small>다음 → · %s</small><b lang="ja">%s</b></span></a>' % (attr(href(nxt)), esc(label(nxt)), esc(nxt['title']))) if nxt \
        else '<span class="end">%s</span>' % ends[1]
    return a + b


def _track_credit_lines(tc):
    """싱글/판본 고유 트랙 상세 크레딧 렌더링 (작사·작곡·편곡 + 프로듀스·리믹스·엔지니어·라이브 녹음·연주자)."""
    if not tc:
        return '', ''
    nm = lambda ns: ' &amp; '.join('<span lang="ja">%s</span>' % esc(n) for n in ns)
    primary = []
    if tc.get('lyrics') and tc.get('lyrics') == tc.get('music'):
        primary.append('작사·작곡 ' + nm(tc['lyrics']))
    else:
        if tc.get('lyrics'):
            primary.append('작사 ' + nm(tc['lyrics']))
        if tc.get('music'):
            primary.append('작곡 ' + nm(tc['music']))
    if tc.get('arrangement'):
        if tc.get('arrangementDisplay'):
            primary.append('편곡 <span lang="ja">%s</span>' % esc(tc['arrangementDisplay']))
        else:
            primary.append('편곡 ' + nm(tc['arrangement']))
    if tc.get('remixed'):
        primary.append('Remixed by ' + nm(tc['remixed']))
    if tc.get('associated'):
        primary.append('With association of ' + nm(tc['associated']))
    head_line = ' · '.join(primary)

    detail_rows = []
    label_map = [
        ('produced', 'Produced by'),
        ('remixed', 'Remixed by'),
        ('associated', 'With association of'),
        ('recorded', 'Recorded by'),
        ('mixed', 'Mixed by'),
        ('recordedAndMixed', 'Recorded &amp; Mixed by'),
        ('engineered', 'Engineered by'),
    ]
    for key, lab in label_map:
        if tc.get(key):
            detail_rows.append('<tr><th scope="row">%s</th><td>%s</td></tr>' % (lab, nm(tc[key])))
    if tc.get('liveVenue') or tc.get('liveDate'):
        bits = []
        if tc.get('liveVenue'):
            bits.append('<span lang="ja">%s</span>' % esc(tc['liveVenue']))
        if tc.get('liveDate'):
            bits.append('<span class="num">%s</span>' % esc(fdate(tc['liveDate'])))
        detail_rows.append('<tr><th scope="row">Live Recorded</th><td>%s</td></tr>' % ' · '.join(bits))
    if tc.get('musicians'):
        m_items = ''.join('<li><b lang="ja">%s</b> — %s</li>' % (esc(m['name']), esc(m['roles'])) for m in tc['musicians'])
        detail_rows.append('<tr><th scope="row">참여 연주자</th><td><ul class="bullets" style="margin:0">%s</ul></td></tr>' % m_items)
    detail_html = ''
    if detail_rows:
        detail_html = '<div class="table-wrap"><table class="data-table"><tbody>%s</tbody></table></div>' % ''.join(detail_rows)
    return head_line, detail_html


def page_shell(cx, R, page_id, eyebrow, title, subtitle, ko, cover, cover_alt, info_rows, switch, toc, body, pager, desc, cover_label='커버 아트'):
    info = ''.join('<tr><th scope="row">%s</th><td>%s</td></tr>' % (esc(k), v) for k, v in info_rows)
    if cover:
        cov = '<div class="cover cover--hero is-contain"><img src="%s" alt="%s" width="800" height="800" fetchpriority="high"></div>' % (attr(cover), attr(cover_alt))
    else:
        cov = ('<div class="cover cover--hero is-empty" role="img" aria-label="%s (%s 없음)"><span lang="ja">%s<small>%s 없음</small></span></div>'
               % (attr(title), attr(cover_label), esc(title), esc(cover_label)))
    A = cx.A
    is_vid = bool(cx.live and any(v['slug'] == page_id for v in cx.live.get('videos', [])))
    active_mod = 'live' if (is_vid and A.module_enabled('live')) else 'discography'
    bc_mid_href = ('%s%s/live/index.html' % (R, A.page_dir)) if active_mod == 'live' else ('%s%s' % (R, A.discography_href))
    bc_mid_label = 'Live &amp; Tour' if active_mod == 'live' else 'Discography'
    breadcrumb = (
        '<nav class="breadcrumb" aria-label="현재 위치">'
        '<a href="%sindex.html">홈</a><span class="sep">/</span>'
        '<a href="%s%s"%s>%s</a><span class="sep">/</span>'
        '<a href="%s">%s</a><span class="sep">/</span>'
        '<span aria-current="page">%s</span></nav>'
        % (R, R, A.href, A.lang_attr(), esc(A.name), bc_mid_href, bc_mid_label, esc(eyebrow))
    )
    page = ('<!DOCTYPE html>\n<html lang="ko" data-root="{R}" data-album="{key}"{art}>\n<head>\n{HEAD}\n'
            '<title>{t} | {an} | SPHILATZ MUSIC ARCHIVE</title>\n<meta name="description" content="{desc}">\n'
            '<meta property="og:type" content="music.album"><meta property="og:title" content="{t} — {an}">\n<meta property="og:description" content="{desc}">{ogimg}\n'
            '</head>\n<body class="is-album-page">\n{header}\n{subnav}\n<main id="main">\n'
            '<section class="album-hero" aria-labelledby="album-title"><div class="wrap">\n<figure class="cover-stack" data-cover-switch style="margin:0">\n{cov}\n{switch}\n</figure>\n<div>\n'
            '{bc}\n<p class="eyebrow"><a href="{R}{ahref}"{alang}>{an}</a> · {eyebrow}</p>\n<h1 id="album-title" lang="ja">{t}</h1>\n{sub}<p class="ko">{ko}</p>\n'
            '<table class="info-table"><caption class="sr-only">기본 정보</caption>{info}</table>\n</div>\n</div></section>\n'
            '<nav class="toc" aria-label="페이지 목차"><div class="wrap">{toc}</div></nav>\n{body}\n'
            '<nav class="wrap pager" data-pager="{pid}" aria-label="이전·다음">{pager}</nav>\n</main>\n{footer}\n</body>\n</html>\n').format(
        R=R, pid=page_id, key=attr(A.theme_key(page_id)), art=A.html_attr(), an=esc(A.name), ahref=A.href, alang=A.lang_attr(), HEAD=M.head_for(R, A), t=esc(title), desc=attr(desc), ogimg=('<meta property="og:image" content="%s">' % attr(cover)) if cover else '',
        header=M.header(R, A.id, active_mod), subnav=M.artist_subnav(R, A, active_mod), bc=breadcrumb, cov=cov, switch=switch, eyebrow=esc(eyebrow), sub=('<p class="sub" lang="en">%s</p>\n' % esc(subtitle)) if subtitle else '',
        ko=ko, info=info, toc=toc, body=body, pager=pager, footer=M.footer_html(R))
    page = M.mark_ja(page)
    for k, v in cx.cards.items():
        page = page.replace(k, v)
    cx.cards = {}
    return page


def cover_switch(R, w, cover, A=None):
    if not w.get('editions'):
        return ''
    term = M.cover_term(w.get('category'), w.get('type'))
    sw_lab = M.cover_switch_label(w.get('category'), w.get('type'))
    btns = ['<button class="chip" type="button" aria-pressed="true" data-cover-src="%s" data-cover-alt="%s" data-cover-caption="%s">오리지널 %s</button>'
            % (attr(cover), attr(w['title'] + ' ' + term), attr('오리지널 · ' + w['date'][:4]), w['date'][:4])]
    for e in w['editions']:
        cap = '%s · %s' % (e['label'], fdate(e['date']))
        if e.get('source'):
            cap += ' · <a href="%s" target="_blank" rel="noopener noreferrer">공식 자료</a>' % e['source']
        btns.append('<button class="chip" type="button" aria-pressed="false" data-cover-src="%s" data-cover-alt="%s" data-cover-caption="%s">%s</button>'
                    % (attr((A or AP.cur()).cover_url(R, e.get('coverLarge') or e['cover'])), attr(w['title'] + ' ' + e['label'] + ' ' + term), attr(cap), esc(e['label'])))
    return '<div class="chip-row" role="group" aria-label="%s" style="margin-top:12px">%s</div><figcaption>오리지널 · %s</figcaption>' % (attr(sw_lab), ''.join(btns), w['date'][:4])


def low_caption(w):
    """내부 해상도/가공 메모는 독자용 화면에 노출하지 않는다(coverQuality 필드는 내부 메타로 유지)."""
    return ''


def render_release(cx, rid, out_root):
    r, w = cx.rel[rid], cx.works[rid]
    R = '../../../'
    content = CR.load(rid) or {}
    refs = CR.Refs(content.get('refs', {}), 1)
    research = cx.research
    body, toc = [], []
    # v8.0: 새 아티스트 음반은 정규 앨범 페이지와 같은 추가 섹션(sections[].after)·이어지는 이야기(시리즈)를 지원한다.
    #       스핏츠(호환 모드) 비정규 음반 페이지는 v6.0.4 출력 그대로 둔다.
    extra = CR.extra_sections(content, refs, R, research) if (content and not cx.A.legacy) else {}

    def add_extra(after):
        for e_id, e_lab, e_html in extra.get(after, []):
            body.append(e_html)
            toc.append((e_id, e_lab))
    intro = content.get('intro', [])
    if intro:
        ov = '<p class="lead">%s</p>' % intro[0] + ('<div class="prose intro-more">%s</div>' % CR.paras(intro[1:]) if intro[1:] else '')
        ov = CR.attach(ov, refs.line(content.get('introRefs'), '음반 소개')) + CR.table(content.get('introTable'))
        body.append(section('overview', '음반 소개', ov))
        toc.append(('overview', '음반 소개'))
        add_extra('overview')
    st_html, st_toc = CR.story(content, refs, R, research) if content.get('story') else ('', None)
    if st_html:
        body.append(st_html)
        toc.append(st_toc)
        add_extra('story')
    msg_html, msg_toc = CR.messages_section(content, refs)
    if msg_html:
        body.append(msg_html)
        toc.append(msg_toc)
    cr_html, cr_toc = CR.credits_section(content, refs)
    if cr_html:
        body.append(cr_html)
        toc.append(cr_toc)
    full_cat = w['category'] in FULL_CATS
    best_album = is_best_album(w)
    vmode = 'none' if w['category'] == 'live' else ('studio' if w['category'] == 'studio' else 'album_other')
    lyr = cx.lyrics(rid)
    tl_parts, articles = [], []
    multi = len(r['discs']) > 1
    ntr = 0
    for di, d in enumerate(r['discs']):
        items = []
        for t in d['tracks']:
            ntr += 1
            anchor = ('d%d-track-%02d' % (di + 1, t['no'])) if multi else 'track-%02d' % t['no']
            sg = cx.song(t.get('song') or t['title'])
            home = (sg or {}).get('home', {})
            own = home.get('release') == rid and home.get('anchor') == anchor
            suppress_best_lyrics = best_album and bool(sg and home and not own)
            full = own or ((not suppress_best_lyrics) and (lyr.get(anchor) or {}).get('status') in ('lyrics', 'ref', 'instrumental', 'no-lyrics'))
            v_prim, v_more = cx.vc.resolve(
                song_id=(sg or {}).get('id'), slug=rid, anchor=anchor, mode=vmode, is_home=bool(own),
                skip_shared=VC.should_skip_shared(t),
            )
            has_vid = bool(v_prim or v_more)
            s_rec = (content.get('songs') or {}).get(anchor)
            has_story = bool(s_rec and (research or not s_rec.get('hold')))
            show = full or (full_cat and not multi) or has_vid or has_story
            sub = []
            if t.get('origin'):
                sub.append(esc(t['origin']))
            if (sg or {}).get('cover'):
                sub.append('원곡 <span lang="ja">%s</span>' % esc(sg['cover']['originalArtist']))
            if show:
                link, arrow = '#' + anchor, ''
            else:
                hr, ha = (cx.home_label(sg)[1:] if sg and sg.get('home') else (None, None))
                link = cx.href(R, hr, ha) or '#'
                arrow = '<span class="go" aria-hidden="true">→</span>'
            live_src = ('<span class="live-src">｜%s</span>' % esc(t['liveSource'])) if t.get('liveSource') else ''
            ver = (' <small class="ver">%s</small>' % esc(t['version'])) if t.get('version') and t['version'] not in t['title'] else ''
            dur = ('<span class="num">%s</span>' % esc(t['duration'])) if t.get('duration') else ''
            tail_d = (dur + (' ' + arrow if arrow else '')) if dur else arrow
            li_id = '' if show else (' id="%s"' % anchor)
            badges_html = cx.video_badges(v_prim, v_more)
            items.append('<li%s><a href="%s"><span class="no">%d</span><span class="t"><span lang="ja">%s</span>%s%s%s</span>%s<span class="d">%s</span></a></li>'
                         % (li_id, attr(link), t['no'], esc(t['title']), live_src, ver, ('<small class="credit">%s</small>' % ' · '.join(sub)) if sub else '', badges_html, tail_d))
            if show:
                no_label = ('%d-%02d' % (di + 1, t['no'])) if multi else '%02d' % t['no']
                story = CR.song_story(content, anchor, 'TRACK %s %s' % (no_label, t['title']), refs, research)
                articles.append(cx.song_article(R, rid, anchor, no_label, ('DISC %d · TRACK %d' % (di + 1, t['no'])) if multi else 'TRACK %d' % t['no'], t, sg, full, story, video_mode=vmode))
        head = ''
        if d.get('title'):
            lk = cx.href(R, d['link']) if d.get('link') else None
            head = '<h3 class="disc-title" id="disc-%d">%s%s</h3>' % (di + 1, esc(d['title']), (' <a class="disc-link" href="%s">음반 페이지 →</a>' % attr(lk)) if lk else '')
        tl_parts.append('%s<ol class="tracklist">%s</ol>' % (head, ''.join(items)))
    bonus_html = ''
    for e in r.get('editions', []):
        if not e.get('bonus'):
            continue
        items = []
        for t in e['bonus']:
            anchor = 'bonus-%02d' % t['no']
            sg = cx.song(t.get('song') or t['title'])
            v_prim, v_more = cx.vc.resolve(
                song_id=(sg or {}).get('id'), slug=rid, anchor=anchor, mode=vmode, is_home=True,
                skip_shared=VC.should_skip_shared(t),
            )
            items.append('<li><a href="#%s"><span class="no">%d</span><span class="t"><span lang="ja">%s</span>%s</span>%s<span class="d"></span></a></li>'
                         % (anchor, t['no'], esc(t['title']), ('<small class="credit">%s</small>' % esc(t['origin'])) if t.get('origin') else '', cx.video_badges(v_prim, v_more)))
            story = CR.song_story(content, anchor, '보너스 %s' % t['title'], refs, research)
            articles.append(cx.song_article(R, rid, anchor, 'B%d' % t['no'], '%s 보너스 CD · TRACK %d' % (esc(e['label']), t['no']), t, sg, True, story, video_mode=vmode))
        bonus_html += ('<h3 class="disc-title" id="bonus">%s 보너스 CD <small class="muted"><span class="num">%s</span> · <span class="num">%s</span></small></h3>'
                       '<ol class="tracklist tracklist--bonus">%s</ol><p class="tracklist-note">이 판에만 실린 곡이다. 통상반·리마스터판·BOX의 수록곡 수에는 들어가지 않는다.</p>'
                       % (esc(e['label']), fdate(e['date']), esc(e.get('catalog') or ''), ''.join(items)))
    note = '' if full_cat and not multi else ('<p class="tracklist-note">→ 표시 곡은 가사·곡 해설이 있는 원래 수록 음반(또는 싱글) 페이지로 이어진다. '
                                              '같은 곡의 가사·해설을 음반마다 따로 두지 않는다.</p>')
    body.append(section('tracks', '수록곡', ''.join(tl_parts) + bonus_html + note, '%d곡%s' % (ntr, ' · %d장' % len(r['discs']) if multi else '')))
    toc.append(('tracks', '수록곡'))
    add_extra('tracks')
    if articles:
        body.append(section('songs', '곡별 상세', ''.join(articles)))
        toc.append(('songs', '곡별 상세'))
        add_extra('songs')
    eds = r.get('editions', [])
    if eds:
        rows = ''.join('<tr><th scope="row" data-l="판">%s</th><td data-l="발매일" class="num">%s</td><td data-l="품번" class="num">%s</td><td data-l="내용">%s</td></tr>' % (
            esc(e['label']), fdate(e.get('date')), esc(e.get('catalog') or '—'),
            esc(e.get('note') or '') + ((' · 보너스: ' + ', '.join('「%s」' % esc(b['title']) for b in e['bonus'])) if e.get('bonus') else '')) for e in eds)
        body.append(section('editions', '발매 사양', '<div class="table-wrap"><table class="data-table stack"><thead><tr><th scope="col">판</th><th scope="col">발매일</th>'
                            '<th scope="col">품번</th><th scope="col">내용</th></tr></thead><tbody>%s</tbody></table></div>'
                            '<p class="tracklist-note">보너스가 표시된 판만 곡 구성이 다르다. 표지만 다른 판은 위 앨범 아트 전환에서 볼 수 있다.</p>' % rows))
        toc.append(('editions', '발매 사양'))
    if eds:
        add_extra('editions')
    if not cx.A.legacy:
        c_html, c_toc = CR.connections(content, cx.D['works'], refs, R, slug=rid)
        if c_html:
            body.append(c_html)
            toc.append(c_toc)
    res_src_key = ''
    if cx.res_store and cx.res_store.enabled:
        tr_anc_map = {}
        for di_, d_ in enumerate(r['discs']):
            for t_ in d_['tracks']:
                a_ = ('d%d-track-%02d' % (di_ + 1, t_['no'])) if multi else 'track-%02d' % t_['no']
                sg_ = cx.song(t_.get('song') or t_['title'])
                if sg_ and sg_.get('id') not in tr_anc_map:
                    tr_anc_map[sg_['id']] = a_
        res_html, res_src_html, res_toc = RES.render_release_dossier(cx.res_store, rid, R, tr_anc_map)
        if res_html:
            rkey = '<!--RES_DOSSIER:%s-->' % rid
            cx.cards[rkey] = res_html
            body.append(rkey)
            toc.append(res_toc)
        if res_src_html:
            res_src_key = '<!--RES_SRC:%s-->' % rid
            cx.cards[res_src_key] = '<div class="research-dossier research-dossier--sources" data-research-lang="ko" style="margin-top:20px">%s</div>' % res_src_html
    refs.mark(r.get('sources'), '기본 정보·수록곡')
    body.append(section('sources', '참고문헌', '<p class="tracklist-note">본문의 [번호]는 아래 목록으로 이어진다. 외부 기사 문장은 옮기지 않고 한국어로 요약했으며, '
                                            '목록마다 실제로 열람한 범위를 적었다.</p>' + refs_html(refs) + res_src_key))
    toc.append(('sources', '참고문헌'))
    hh = CR.research_holds(content, research)
    if hh:
        body.append(hh)
        toc.append(('holds', '공개 보류'))
    studio = w['category'] == 'studio'      # v8.0: 새 아티스트의 정규 앨범(데이터 생성) — 번호순, 정규 앨범 끝 표기
    same = sorted([x for x in cx.D['works'] if x['category'] == w['category'] and x.get('pageStatus') == 'v5'],
                  key=(lambda x: x['seq']) if studio else (lambda x: (x['date'], x.get('seq', 0))))
    i = same.index(w)
    pager = pager_links(same[i - 1] if i else None, same[i + 1] if i + 1 < len(same) else None, lambda x: '../%s/index.html' % x['id'],
                        eyebrow_of, ('첫 번째 정규 앨범', '최신 정규 앨범') if studio else ('이 분류의 첫 음반', '이 분류의 마지막 음반'))
    cover = cx.A.cover_url(R, w.get('coverLarge') or w['cover']) if w.get('cover') else None
    tko = '베스트 앨범(레코드 회사 기획)' if (cx.A.legacy and w['type'] == 'Best Album') else TYPE_KO.get(w['type'], w['type'])
    cterm = M.cover_term(w.get('category'), w.get('type'))
    page = page_shell(cx, R, rid, eyebrow_of(w), w['title'], w.get('subtitle'), '%s · %s' % (esc(tko), w['date'][:4]), cover, w['title'] + ' ' + cterm,
                      [(k, esc(v)) for k, v in r['info']], cover_switch(R, w, cover, cx.A) or low_caption(w), ''.join('<a href="#%s">%s</a>' % (a, esc(l)) for a, l in toc),
                      ''.join(body), pager, '%s — %s %s. 수록곡, 발매 이야기, 발매 사양.' % (w['title'], cx.A.label_ko(), tko), cover_label=cterm)
    out = pathlib.Path(out_root) / cx.A.page_dir / 'albums' / rid / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding='utf-8', newline='\n')
    return {'id': rid, 'tracks': ntr, 'articles': len(articles), 'cards': page.count('data-lyrics-card'), 'videos': page.count('data-yt="'),
            'refs': len(refs.order), 'holds': page.count('data-status="draft"')}


def render_single(cx, s, out_root):
    R = '../../../'
    content = CR.load(s['id']) or {}
    osite = cx.A.site.get('officialSite')
    rdefs = {}
    if s.get('refs'):
        rdefs.update(s['refs'])
    elif osite:
        rdefs.update({
            'page': {'title': '「%s」 공식 디스코그래피' % s['title'], 'pub': osite['pub'], 'url': s.get('official') or '', 'kind': '공식 자료',
                     'note': '발매일·품번·수록곡 확인 · 열람 %s' % osite['viewed']},
            'list': {'title': osite['singleListTitle'], 'pub': osite['pub'], 'url': osite['singleListUrl'], 'kind': '공식 자료',
                     'note': '싱글 번호·디지털 싱글 여부 확인 · 열람 %s' % osite['viewed']},
        })
    if content.get('refs'):
        rdefs.update(content['refs'])
    refs = CR.Refs(rdefs, 1)
    body, toc, articles, items = [], [], [], []
    intro = content.get('intro', [])
    if intro:
        ov = '<p class="lead">%s</p>' % intro[0] + ('<div class="prose intro-more">%s</div>' % CR.paras(intro[1:]) if intro[1:] else '')
        ov = CR.attach(ov, refs.line(content.get('introRefs'), '싱글 소개')) + CR.table(content.get('introTable'))
        body.append(section('overview', '싱글 소개', ov))
        toc.append(('overview', '싱글 소개'))
    st_html, st_toc = CR.story(content, refs, R, cx.research) if content.get('story') else ('', None)
    if st_html:
        body.append(st_html)
        toc.append(st_toc)
    msg_html, msg_toc = CR.messages_section(content, refs)
    if msg_html:
        body.append(msg_html)
        toc.append(msg_toc)
    cr_html, cr_toc = CR.credits_section(content, refs)
    if cr_html:
        body.append(cr_html)
        toc.append(cr_toc)
    for t in s['tracks']:
        anchor = 'track-%02d' % t['no']
        sg = cx.by_single.get((s['id'], t['no'])) or cx.song(t['song'])   # 공통 곡 데이터의 연결을 우선(제목 표기와 무관)
        home = (sg or {}).get('home', {})
        own = home.get('single') == s['id'] and home.get('anchor') == anchor
        v_prim, v_more = cx.vc.resolve(
            song_id=(sg or {}).get('id'), slug=s['id'], anchor=anchor, mode='single', is_home=bool(own),
            skip_shared=VC.should_skip_shared(t),
        )
        dur = ('<span class="num">%s</span>' % esc(t['duration'])) if t.get('duration') else ''
        items.append('<li><a href="#%s"><span class="no">%d</span><span class="t"><span lang="ja">%s</span><small class="credit">%s%s</small></span>%s<span class="d">%s</span></a></li>'
                     % (anchor, t['no'], esc(t['title']), ROLE_KO.get(t['role'], t['role']), (' · %s' % esc(t['version'])) if t.get('version') and t['version'] not in t['title'] else '', cx.video_badges(v_prim, v_more), dur))
        story = CR.song_story(content, anchor, 'TRACK %02d %s' % (t['no'], t['title']), refs, cx.research) if content else ''
        art = cx.song_article(R, s['id'], anchor, '%02d' % t['no'], 'TRACK %d' % t['no'], t, sg, own or bool(story or t.get('trackCredits')), story=story, single_ctx=True, video_mode='single')
        if '<!--LYRICS:' not in art:
            card = ''
            ver_text = '%s %s' % (t.get('title') or '', t.get('version') or '')
            if not re.search(r'\binstrumental\b', ver_text, re.I):
                card, _ = cx.lyric_card(s['id'], anchor, t['title'], anchor, work_type='single')
                if not card and sg:
                    h_type = home.get('type') if home else None
                    h_slug = home.get('release') if h_type == 'release' else (home.get('single') if h_type == 'single' else home.get('video'))
                    h_wt = 'album' if h_type == 'release' else (h_type or 'album')
                    if h_slug and home.get('anchor'):
                        card, _ = cx.lyric_card(h_slug, home['anchor'], t['title'], anchor, work_type=h_wt)
                    if not card:
                        for app in sg.get('appearances', []):
                            card, _ = cx.lyric_card(app.get('release'), app.get('anchor'), t['title'], anchor, work_type='album')
                            if card:
                                break
            if card:
                mv_end = re.search(r'(<div class="mv-group">.*?</div>|<div class="mv-item"[^>]*>.*?</div>\s*</div>)', art, re.S)
                if mv_end:
                    art = art[:mv_end.end()] + card + art[mv_end.end():]
                else:
                    art = art.replace('<div class="song-body">', '<div class="song-body">' + card, 1)
        articles.append(art)
    body.append(section('tracks', '수록곡', '<ol class="tracklist">%s</ol>' % ''.join(items), '%d곡' % len(s['tracks'])))
    toc.append(('tracks', '수록곡'))
    body.append(section('songs', '곡별 상세', ''.join(articles)))
    toc.append(('songs', '곡별 상세'))
    if s.get('bandCredits'):
        bc = s['bandCredits']
        brows = ''.join('<tr><th scope="row" lang="ja">%s</th><td>%s</td></tr>' % (esc(m['name']), esc(m['roles'])) for m in bc.get('members', []))
        if bc.get('specialThanks'):
            brows += '<tr><th scope="row">Special Thanks</th><td>%s</td></tr>' % esc(', '.join(bc['specialThanks']))
        bnote = ('<p class="tracklist-note">%s%s</p>' % (esc(bc['note']), refs.line(bc.get('refs'), '싱글 공통 크레딧'))) if bc.get('note') else ''
        body.append(section('credits', '싱글 공통 크레딧', '<div class="table-wrap"><table class="data-table"><tbody>%s</tbody></table></div>%s' % (brows, bnote)))
        toc.append(('credits', '싱글 공통 크레딧'))
    if s.get('editionsTable'):
        erows = ''.join(
            '<tr><th scope="row" data-l="판본">%s</th><td data-l="발매일" class="num">%s</td><td data-l="형태">%s</td><td data-l="품번" class="num">%s</td><td data-l="비고">%s%s</td></tr>'
            % (esc(e['label']), esc(fdate(e.get('date'))), esc(e.get('format') or '—'), esc(e.get('catalog') or '—'),
               esc(e.get('note') or ''), refs.line(e.get('refs'), '발매 판본'))
            for e in s['editionsTable']
        )
        body.append(section('editions', '발매 판본', '<div class="table-wrap"><table class="data-table stack"><thead><tr><th scope="col">판본</th><th scope="col">발매일</th><th scope="col">형태</th><th scope="col">품번</th><th scope="col">비고</th></tr></thead><tbody>%s</tbody></table></div>' % erows))
        toc.append(('editions', '발매 판본'))
    res_src_key = ''
    if cx.res_store and cx.res_store.enabled:
        tr_anc_map = {}
        for t_ in s['tracks']:
            a_ = 'track-%02d' % t_['no']
            sg_ = cx.by_single.get((s['id'], t_['no'])) or cx.song(t_['song'])
            if sg_ and sg_.get('id') not in tr_anc_map:
                tr_anc_map[sg_['id']] = a_
        res_html, res_src_html, res_toc = RES.render_release_dossier(cx.res_store, s['id'], R, tr_anc_map)
        if res_html:
            rkey = '<!--RES_DOSSIER:%s-->' % s['id']
            cx.cards[rkey] = res_html
            body.append(rkey)
            toc.append(res_toc)
        if res_src_html:
            res_src_key = '<!--RES_SRC:%s-->' % s['id']
            cx.cards[res_src_key] = '<div class="research-dossier research-dossier--sources" data-research-lang="ko" style="margin-top:20px">%s</div>' % res_src_html
    base_ref_keys = [k for k in (list(s['refs']) if s.get('refs') else (['page', 'list'] if osite else [])) if k in rdefs]
    refs.mark(base_ref_keys, '싱글 기본 정보')
    body.append(section('sources', '참고문헌', refs_html(refs) + res_src_key))
    toc.append(('sources', '참고문헌'))
    sl = single_label(s)
    info = [('번호', esc(sl)), ('발매일', '<span class="num">%s</span>' % fdate(s['date'])),
            ('형태', esc(s['format']) + (' (디지털 싱글)' if s['digitalOnly'] and '디지털' not in s['format'] else ''))]
    if s.get('label'):
        info.append(('레이블', esc(s['label'])))
    if s.get('catalog'):
        info.append(('품번', '<span class="num">%s</span>%s' % (esc(s['catalog']), (' <small class="muted">%s</small>' % esc(s['catalogNote'])) if s.get('catalogNote') else '')))
    if s.get('tieup'):
        info.append(('타이업', esc(s['tieup'])))
    for e in s.get('editions', []):
        info.append(('재발매반' if e.get('isReissue') else '다른 판', '%s · <span class="num">%s</span> · <span class="num">%s</span>' % (esc(e['label']), fdate(e['date']), esc(e.get('catalog', '')))))
    if s.get('coverNote'):
        info.append(('싱글 표지', esc(s['coverNote'])))
    S = cx.S if cx.A.legacy else sorted(cx.S, key=lambda x: (x['date'], x['no']))
    i = S.index(s)
    pager = pager_links(S[i - 1] if i else None, S[i + 1] if i + 1 < len(S) else None, lambda x: '../%s/index.html' % x['id'],
                        single_label, ('데뷔 싱글', '최신 싱글'))
    cover = cx.A.cover_url(R, s.get('coverLarge') or s['cover']) if (s.get('coverLarge') or s.get('cover')) else None
    cterm = M.cover_term('singles', 'Single')
    page = page_shell(cx, R, s['id'], sl, s['title'], None, '싱글 · %s%s' % (s['date'][:4], ' · 디지털 싱글' if s['digitalOnly'] else ''),
                      cover, s['title'] + ' ' + cterm, info, '', ''.join('<a href="#%s">%s</a>' % (a, esc(l)) for a, l in toc), ''.join(body), pager,
                      '%s — %s %s. 수록곡, 수록 음반, 공식 영상.' % (s['title'], cx.A.label_ko(), sl), cover_label=cterm)
    out = pathlib.Path(out_root) / cx.A.page_dir / 'singles' / s['id'] / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding='utf-8', newline='\n')
    return {'id': s['id'], 'cards': page.count('data-lyrics-card'), 'videos': page.count('data-yt="')}


def main(out_root, research, artist='spitz'):
    cx = Ctx(research, artist)
    return {'releases': [render_release(cx, rid, out_root) for rid in cx.rel], 'singles': [render_single(cx, s, out_root) for s in cx.S],
            'videos': LV.main(cx, out_root, research), 'song_pages': RES.render_all_songs(cx, out_root)}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=str(HERE))
    ap.add_argument('--no-notes', action='store_true')
    ap.add_argument('--artist', default='spitz')
    a = ap.parse_args()
    rep = main(a.out, not a.no_notes, a.artist)
    for x in rep['releases']:
        print(json.dumps(x, ensure_ascii=False))
    print('singles', len(rep['singles']), 'cards', sum(x['cards'] for x in rep['singles']), 'videos', sum(x['videos'] for x in rep['singles']))
