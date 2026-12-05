#!/usr/bin/env python3
"""기존(v4) 음반 페이지 → v5 공통 템플릿 변환기

사용:
  python3 tools/migrate_album.py <기존 저장소 경로> <slug> [--out <출력 루트>]
예:
  python3 tools/migrate_album.py ../sphilatz.github.io kettle --out .

원칙
- 콘텐츠(문장·표의 값·링크·영상 ID·앵커 ID)는 바꾸지 않고 마크업만 v5 구조로 옮긴다.
- 가사는 기존 페이지에서 직접 옮기지 않는다. data/lyrics/<artist>/<slug>.json(tools/lyrics_import.py)에서 공통 가사 카드로 만든다.
  연구용 빌드는 가사가 있는 모든 곡에, 공개용 빌드는 공개 권한이 확인된 곡(data/lyrics-public.json)에만 카드를 넣는다 (v5.4)
- 영상은 data/videos/<artist>.json 검수 기록에서 곡마다 여러 편을 유형 순서(MV → 라이브 → 음원 → 기타)로 넣는다 (v5.4)
- 'ORIGINAL ALBUM' 표기는 'Studio Album'으로 통일한다.
- v5.6: 곡마다 공통 곡 데이터(data/songs/spitz.json)의 발매 버전 비교·관련 싱글·다른 수록 음반 미니 카드를 덧붙인다(기존 콘텐츠는 그대로).
- data/notes/<slug>.json 이 있으면 '제작 노트'(연구 초안)를 덧붙인다.
표준 라이브러리만 사용한다.
"""
import argparse, html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import content_render as CR
import lyrics_render as LR

HERE = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://sphilatz.github.io/'


JA = '\u3040-\u30ff\u31f0-\u31ff\uff66-\uff9f'
CJK = JA + '\u4e00-\u9fff\u3005\u3006\u30fc\u30fb\u301c'
_ja_run = re.compile('[「『（]?[%s]+(?:[（）、。][%s]+)*[」』）]?' % (CJK, CJK))
_terms_p = HERE / 'data/ja-terms.json'
TERMS = sorted(json.loads(_terms_p.read_text(encoding='utf-8'))['terms'], key=len, reverse=True) if _terms_p.exists() else []
_ja_quote = re.compile('[「『][^」』<>]*[%s][^」』<>]*[」』]' % CJK)


def mark_ja(fragment):
    """텍스트 속 일본어 구간을 <span lang="ja">로 감싼다 (태그·속성·title·script·style 제외).
    대상: 「」『』 인용, 용어집(data/ja-terms.json) 고유명사, 그 밖의 가나·한자 구간 전부.
    v5.1: 이 아카이브의 본문 한자는 일본어 인명·지명·공연장·곡명이므로 한자만 있는 구간도 일본어로 표시한다
    (예: 木村豊, 渋谷公会堂). 한국어 한자 표기가 필요한 문장이 생기면 원문에 lang="ko"를 직접 달면 된다."""
    out, skip = [], 0
    for part in re.split(r'(<[^>]+>)', fragment):
        if part.startswith('<'):
            tag = re.match(r'</?\s*([a-zA-Z0-9]+)', part)
            name = tag.group(1).lower() if tag else ''
            if name in ('script', 'style', 'title', 'textarea'):
                skip += -1 if part.startswith('</') else 1
            out.append(part)
            continue
        if skip or not part.strip():
            out.append(part)
            continue
        def wrap(s):
            return '<span lang="ja">%s</span>' % s
        termre = re.compile('(?<![%s])(%s)(?![%s])' % (CJK, '|'.join(map(re.escape, TERMS)), CJK)) if TERMS else None
        res = []
        pos = 0
        for qm in _ja_quote.finditer(part):           # 1) 「」『』 안의 일본어
            res.append(('t', part[pos:qm.start()])); res.append(('j', qm.group(0))); pos = qm.end()
        res.append(('t', part[pos:]))
        res2 = []
        for kind, chunk in res:                        # 2) 용어집의 고유명사
            if kind == 'j' or not termre:
                res2.append((kind, chunk)); continue
            p2 = 0
            for tm in termre.finditer(chunk):
                res2.append(('t', chunk[p2:tm.start()])); res2.append(('j', tm.group(0))); p2 = tm.end()
            res2.append(('t', chunk[p2:]))
        res = [wrap(c) if k == 'j' else _ja_run.sub(lambda m: wrap(m.group(0)), c) for k, c in res2]  # 3) 가나가 있는 구간
        out.append(''.join(res))
    html = ''.join(out)
    # 이미 lang="ja"인 요소 안에서 생긴 중복 span 정리
    while True:
        h2 = re.sub(r'<span lang="ja"><span lang="ja">([^<]*)</span></span>', r'<span lang="ja">\1</span>', html)
        h2 = re.sub(r'(<span lang="ja">)([^<]*)<span lang="ja">([^<]*)</span>', r'\1\2\3', h2)
        if h2 == html:
            return html
        html = h2


def text(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s)).strip()


def attr(s):
    return html.escape(s, quote=True)


def strip_styles(s):
    s = re.sub(r'\sstyle="[^"]*"', '', s)
    return s


def section(src, sid):
    m = re.search(r'<section class="panel" id="%s">(.*?)</section>' % re.escape(sid), src, re.S)
    return m.group(1) if m else None


def convert_tables(frag):
    """table.track → 의미 구조(caption/thead/tbody/tfoot)를 갖춘 data-table"""
    def one(m):
        rows = re.findall(r'<tr>(.*?)</tr>', m.group(0), re.S)
        cells = [re.findall(r'<(t[hd])([^>]*)>(.*?)</t[hd]>', r, re.S) for r in rows]
        caption, head, body, foot = None, None, [], []
        if cells and len(cells[0]) == 1 and 'colspan' in cells[0][0][1]:
            caption = cells.pop(0)[0][2]
        if cells and (any(c[0] == 'th' for c in cells[0]) or all(re.fullmatch(r'[A-Z0-9 .()/\-]+', text(c[2]) or '-') for c in cells[0])):
            head = cells.pop(0)
        if cells and len(cells[-1]) == 1 and 'colspan' in cells[-1][0][1]:
            foot = [cells.pop()]
        hdr = [text(c[2]) for c in head] if head else []
        # 기존 표의 병합 셀 누락 복원: 열이 모자란 행은 직전 묶음의 첫 칸을 rowspan으로 확장
        width = max([len(hdr)] + [len(r) for r in cells]) if cells else len(hdr)
        spans = {}
        last_full = None
        for ri, r in enumerate(cells):
            if len(r) == width:
                last_full = ri
            elif last_full is not None and len(r) == width - 1:
                spans[last_full] = spans.get(last_full, 1) + 1
        kv = not head and width == 2
        out = ['<div class="table-wrap"><table class="data-table%s">' % ('' if kv else ' stack')]
        if caption:
            out.append('<caption>%s</caption>' % strip_styles(caption))
        if head:
            out.append('<thead><tr>%s</tr></thead>' % ''.join('<th scope="col">%s</th>' % strip_styles(c[2]) for c in head))
        out.append('<tbody>')
        for ri, r in enumerate(cells):
            tds = []
            off = 1 if len(r) == width - 1 and spans else 0
            for i, c in enumerate(r):
                lab = hdr[i + off] if i + off < len(hdr) else ''
                if ri in spans and i == 0:
                    c = (c[0], c[1] + ' rowspan="%d"' % spans[ri], c[2])
                tds.append('<td data-l="%s"%s>%s</td>' % (attr(lab), re.sub(r'\sstyle="[^"]*"', '', c[1]), strip_styles(c[2])))
            if kv and tds:
                tds[0] = re.sub(r'^<td data-l="[^"]*"', '<th scope="row"', tds[0])[:-5] + '</th>'
            out.append('<tr>%s</tr>' % ''.join(tds))
        out.append('</tbody>')
        for r in foot:
            out.append('<tfoot><tr><td colspan="%d">%s</td></tr></tfoot>' % (max(1, len(hdr)), strip_styles(r[0][2])))
        out.append('</table></div>')
        return ''.join(out)
    frag = re.sub(r'<div class="table-scroll">\s*(<table class="track">.*?</table>)\s*</div>', lambda m: m.group(1), frag, flags=re.S)
    return re.sub(r'<table class="track">.*?</table>', one, frag, flags=re.S)


def convert_bullets(frag):
    """연속된 <p>• …</p> 를 목록으로"""
    def run(m):
        items = re.findall(r'<p>\s*•\s*(.*?)</p>', m.group(0), re.S)
        return '<ul class="bullets">%s</ul>' % ''.join('<li>%s</li>' % i for i in items)
    return re.sub(r'(?:<p>\s*•.*?</p>\s*)+', run, frag, flags=re.S)


def convert_generic(frag):
    frag = convert_tables(frag)
    frag = convert_bullets(frag)
    frag = re.sub(r'<h3>', '<h3 class="subhead">', frag)
    frag = frag.replace('<ol class="reference-list">', '<ol class="refs">')
    frag = re.sub(r'<div class="muted reference-meta">(.*?)</div>', r'<span class="use">\1</span>', frag, flags=re.S)
    frag = frag.replace('class="muted reference-meta"', 'class="tracklist-note"')
    frag = re.sub(r'\[(\d+)\]', r'<a class="fn" href="#ref-\1">[\1]</a>', frag) if '<ol' not in frag else frag
    return strip_styles(frag)


def load_video_audit(artist='spitz'):
    """data/videos/<artist>.json(검수 결과)과 data/artists.json(허용 채널·영상 유형 표기).
    허용 채널 = 아티스트의 officialChannels 중 channelPolicy.allowedKinds(아티스트 공식·레이블)에 드는 채널 (v5.4)"""
    aud = json.loads((HERE / 'data/videos' / (artist + '.json')).read_text(encoding='utf-8'))
    A = json.loads((HERE / 'data/artists.json').read_text(encoding='utf-8'))
    a = next(x for x in A['artists'] if x['id'] == artist)
    kinds = set(a.get('channelPolicy', {}).get('allowedKinds', ['artist']))
    allowed = {c['channelId']: c for c in a.get('officialChannels', []) if c.get('kind', 'artist') in kinds}
    return aud['videos'], A['videoTypes'], allowed


CREDIT_LABELS = (('lyrics', '작사'), ('music', '작곡'), ('arrangement', '편곡'), ('orchestration', '오케스트레이션'))


def load_credits(artist, slug):
    """data/credits/<artist>.json → {track-NN: 레코드} (v5.5, tools/credits_build.py 생성)"""
    p = HERE / 'data/credits' / (artist + '.json')
    if not p.exists():
        return {}
    a = next((a for a in json.loads(p.read_text(encoding='utf-8'))['albums'] if a['slug'] == slug), None)
    return {t['track']: t for t in a['tracks']} if a else {}


def credit_line(rec):
    """크레딧 한 줄(v5.5 공통 형식): 작사·작곡 이름 · 편곡 이름 & 이름 — 이름은 원어(lang="ja"). 빈 역할은 쓰지 않는다."""
    r = rec['roles']
    nm = lambda ns: ' &amp; '.join('<span lang="ja">%s</span>' % html.escape(n) for n in ns)
    parts = []
    if r.get('lyrics') and r.get('lyrics') == r.get('music'):
        parts.append('작사·작곡 ' + nm(r['lyrics']))
    else:
        parts += ['%s %s' % (lab, nm(r[k])) for k, lab in CREDIT_LABELS[:2] if r.get(k)]
    parts += ['%s %s' % (lab, nm(r[k])) for k, lab in CREDIT_LABELS[2:] if r.get(k)]
    return ' · '.join(parts)


def track_videos(videos, types, allowed, slug, aid):
    """곡 하나의 공식 영상 목록: 유지(keep) + 허용 채널 + 알려진 유형만, 같은 영상 ID는 한 번만, 유형 순서 → order 순"""
    seen, out = set(), []
    for v in videos:
        if v['slug'] != slug or v['track'] != aid or v.get('action') not in ('keep', 'replace'):
            continue
        vid = v.get('replacement') or v['id']
        if vid in seen or v.get('channelId') not in allowed or v.get('type') not in types:
            continue
        seen.add(vid)
        out.append((vid, v))
    return sorted(out, key=lambda x: (types[x[1]['type']].get('order', 9), x[1].get('order', 1)))


def normalize_legacy(slug, src):
    """공개용 문구 정리(v5.3): data/legacy-text-rules.json. (변환된 HTML, [(규칙, 적용 횟수)]) 반환"""
    rules = json.loads((HERE / 'data/legacy-text-rules.json').read_text(encoding='utf-8'))
    log = []
    for r in rules['album'].get(slug, []) + rules['global']:
        src, n = re.subn(r['find'], r['replace'], src)
        if n:
            log.append((r['why'], r['find'], n))
    return src, log


def number_refs(src):
    """번호 없는 기존 참고문헌 목록(1~10집)에 ref-N 앵커를 붙인다 — 새 해설이 같은 번호 체계로 기존 출처를 가리키도록(v5.3)"""
    m = re.search(r'(<section class="panel" id="sources">.*?</section>)', src, re.S)
    if not m or 'id="ref-' in m.group(1):
        return src
    n = [0]
    first_ol = re.search(r'<ol class="reference-list">(.*?)</ol>', m.group(1), re.S)
    if not first_ol:
        return src
    body = re.sub(r'<li>', lambda mm: (n.__setitem__(0, n[0] + 1) or '<li id="ref-%d">' % n[0]), first_ol.group(1))
    new_sec = m.group(1).replace(first_ol.group(0), '<ol class="reference-list">%s</ol>' % body, 1)
    return src.replace(m.group(1), new_sec, 1)


COMPILATION_SKIP = ('cyclehit-box-1991-2017', 'cyclehit-playlist-2025-1991')   # 디스크별 음반과 같은 음원을 모은 묶음 — 정규 앨범 곡 카드에서는 생략
_RX = {}


def related_ctx(research):
    """v5.6 공통 곡 데이터 문맥(tools/release_render.Ctx) — 정규 앨범 페이지에도 같은 미니 카드·버전 비교 블록을 쓴다"""
    if research not in _RX:
        import release_render
        _RX[research] = release_render.Ctx(research)
    return _RX[research]


def migrate(repo, slug, out_root, with_notes=True):
    data = json.loads((HERE / 'data/spitz-discography.json').read_text(encoding='utf-8'))
    work = next(w for w in data['works'] if w['id'] == slug)
    src = (pathlib.Path(repo) / 'spitz/albums' / slug / 'index.html').read_text(encoding='utf-8')
    src, norm_log = normalize_legacy(slug, src)
    src = number_refs(src)
    notes_p = HERE / 'data/notes' / (slug + '.json')
    content = CR.load(slug)
    research = with_notes
    # v5.2: 공개 콘텐츠(data/content)가 있는 음반은 연구 초안(data/notes) 대신 콘텐츠를 쓴다
    notes = json.loads(notes_p.read_text(encoding='utf-8')) if (with_notes and notes_p.exists() and not content) else None
    ref_nums = [int(n) for n in re.findall(r'id="ref-(\d+)"', src)]
    refs = CR.Refs(content.get('refs', {}) if content else {}, (max(ref_nums) if ref_nums else 0) + 1)
    R = '../../../'
    report = {'slug': slug, 'ids_in': sorted(set(re.findall(r'\sid="([^"]+)"', src)))}
    CREDITS_RESTORED = [0]
    CREDITS_SHOWN = [0]
    CREDITS = load_credits('spitz', slug)
    RX = related_ctx(research)

    # hero / info
    info = re.findall(r'<tr><th>(.*?)</th><td>(.*?)</td></tr>', src.split('class="info"')[1].split('</table>')[0], re.S)
    info_html = ''.join('<tr><th scope="row">%s</th><td>%s</td></tr>' % (k, re.sub(r'<br\s*/?>', ' · ', v)) for k, v in info)
    ko = text(re.search(r'<h1[^>]*>.*?</h1>\s*<p class="muted">(.*?)</p>', src, re.S).group(1))
    title = work['title']
    big = work.get('coverLarge', work['cover'])
    cover = R + 'assets/covers/spitz/' + big
    editions = work.get('editions', [])
    switch = ''
    if editions:
        btns = ['<button class="chip" type="button" aria-pressed="true" data-cover-src="%s" data-cover-alt="%s" data-cover-caption="%s">오리지널 %s</button>'
                % (attr(cover), attr(title + ' 앨범 재킷'), attr('오리지널 · ' + work['date'][:4]), work['date'][:4])]
        for e in editions:
            cap = '%s · %s · <a href="%s" target="_blank" rel="noopener noreferrer">공식 자료</a>' % (e['label'], e['date'].replace('-', '.'), e['source'])
            btns.append('<button class="chip" type="button" aria-pressed="false" data-cover-src="%s" data-cover-alt="%s" data-cover-caption="%s">%s</button>'
                        % (attr(R + 'assets/covers/spitz/' + (e.get('coverLarge') or e['cover'])), attr(title + ' ' + e['label'] + ' 재킷'), attr(cap), e['label']))
        switch = '<div class="chip-row" role="group" aria-label="재킷 전환">%s</div><figcaption>오리지널 · %s</figcaption>' % (''.join(btns), work['date'][:4])

    # panels
    ids = re.findall(r'<section class="panel" id="([^"]+)">', src)
    labels = dict(re.findall(r'<a href="#([^"]+)">([^<]+)</a>', re.search(r'<nav class="tabs">(.*?)</nav>', src, re.S).group(1)))
    def h2(sid):
        sec = section(src, sid)
        return text(re.search(r'<h2>(.*?)</h2>', sec, re.S).group(1)) if sec else sid
    toc_items = []
    body = []

    ov = section(src, 'overview')
    ov_inner = re.sub(r'<h2>.*?</h2>', '', ov, count=1, flags=re.S)
    ov_inner = re.sub(r'<p>', '<p class="lead">', ov_inner, count=1)
    body.append('<section class="section wrap" id="overview" aria-labelledby="h-overview"><div class="section-head"><h2 id="h-overview">%s</h2></div>%s%s</section>'
                % (h2('overview'), strip_styles(ov_inner), CR.intro(content, refs) if content else ''))
    toc_items.append(('overview', labels.get('overview', '앨범 소개')))
    if content:
        st_html, st_toc = CR.story(content, refs, R, research)
        if st_html:
            body.append(st_html)
            toc_items.append(st_toc)

    if notes:
        es = []
        for i, e in enumerate(notes['essay']):
            es.append('<h3>%s</h3><p>%s</p>' % (html.escape(e['h']), html.escape(e['p'])))
            pq = notes.get('pullquote')
            if pq and pq['after'] == i:
                es.append('<figure class="pullquote"><blockquote>%s</blockquote><figcaption>%s — %s</figcaption></figure>' % (html.escape(pq['text']), pq['who'], pq['src']))
        side = ''.join('<div class="n"><b>%s</b>%s</div>' % (html.escape(e['h']), e['src']) for e in notes['essay'])
        voices = ''.join('<div class="voice"><span class="av" lang="ja" aria-hidden="true">%s</span><div><p>%s</p><span class="src">%s (%s) · %s%s</span></div></div>'
                         % (v['av'], html.escape(v['t']), v['ko'], v['part'], v['src'], ('<span class="verify">%s</span>' % v['verify']) if v.get('verify') else '') for v in notes['voices'])
        srcs = ' · '.join('%s%s' % (s['title'], (' (%s)' % s['date'].replace('-', '.')) if s.get('date') else '') for s in notes['sources'])
        body.append('<section class="section wrap" id="notes" aria-labelledby="h-notes" data-status="draft"><div class="section-head"><h2 id="h-notes">제작 노트</h2><span class="badge badge--draft">연구 초안</span></div>'
                    '<p class="draft-note">%s</p><div class="cols"><div class="prose">%s</div><aside class="side-notes" aria-label="근거">%s<div class="n"><b>자료</b>%s</div></aside></div>'
                    '<h3 class="subhead">멤버들의 말 <small class="muted">요약</small></h3><div class="voices">%s</div></section>' % (notes['label'], ''.join(es), side, srcs, voices))
        toc_items.append(('notes', '제작 노트'))

    # tracks
    tr = section(src, 'tracks')
    heads = [text(h) for h in re.findall(r'<th>(.*?)</th>', (re.search(r'<thead>(.*?)</thead>', tr, re.S) or re.search('()', '')).group(1))]
    rows, credits = [], {}
    for r in re.findall(r'<tr>(.*?)</tr>', tr.split('</thead>')[-1], re.S):
        tds = re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)
        m = re.search(r'href="#(track-\d+)"[^>]*>(.*?)</a>', r, re.S)
        if len(tds) < 3 or not m:
            continue
        di = heads.index('시간') if '시간' in heads else len(tds) - 1
        rows.append((text(tds[0]), m.group(1), m.group(2), text(tds[di])))
        # 제목 칸에서 링크 뒤에 붙은 표기(예: <small>Bonus track</small>)도 보존 (v5.2)
        tail = text(tds[1].split('</a>', 1)[1]) if '</a>' in tds[1] else ''
        if tail:
            credits[m.group(1)] = tail
        extra = [(heads[i], text(tds[i])) for i in range(2, len(tds)) if i != di and i < len(heads) and text(tds[i])]
        if extra:
            credits[m.group(1)] = ' · '.join(([credits[m.group(1)]] if m.group(1) in credits else []) + ['%s %s' % kv for kv in extra])
    notes_tr = re.findall(r'<p class="muted">(.*?)</p>', tr)   # v5.3: 트랙 리스트 아래 메모 전부 보존
    VIDS, VTYPES, ALLOWED = load_video_audit()
    LYR = LR.load('spitz', slug)
    PUBLIC_LYR = LR.public_allowlist()
    mv_tracks = {a: track_videos(VIDS, VTYPES, ALLOWED, slug, a) for a in re.findall(r'<article class="song" id="(track-\d+)">', src)}
    mv_tracks = {a: v for a, v in mv_tracks.items() if v}
    report['videos_removed'] = len(re.findall(r'<iframe', src))
    report['videos_by_type'] = {}
    for vs in mv_tracks.values():
        for _, v in vs:
            report['videos_by_type'][v['type']] = report['videos_by_type'].get(v['type'], 0) + 1

    def badges(tid):
        if tid not in mv_tracks:
            return '<span></span>'
        ts = list(dict.fromkeys(v['type'] for _, v in mv_tracks[tid]))
        return '<span class="badges">%s</span>' % ''.join('<span class="badge" title="%s">%s</span>' % (VTYPES[t]['label'], VTYPES[t]['badge']) for t in ts)
    tl = ''.join('<li><a href="#%s"><span class="no">%s</span><span class="t"><span lang="ja">%s</span>%s</span>%s<span class="d">%s</span></a></li>'
                 % (tid, int(n), t, ('<small class="credit">%s</small>' % credits[tid]) if tid in credits else '',
                    badges(tid), d) for n, tid, t, d in rows)
    total = len(rows)
    body.append('<section class="section wrap" id="tracks" aria-labelledby="h-tracks"><div class="section-head"><h2 id="h-tracks">%s</h2><span class="meta">%d곡</span></div>'
                '<ol class="tracklist">%s</ol>%s</section>' % (h2('tracks'), total, tl, ''.join('<p class="tracklist-note">%s</p>' % n for n in notes_tr if n.strip())))
    toc_items.append(('tracks', labels.get('tracks', '수록곡')))

    # songs
    songs = []
    LYR_CARDS = {}
    for aid, inner in re.findall(r'<article class="song" id="(track-\d+)">(.*?)</article>', src, re.S):
        head = re.search(r'<h3[^>]*>(.*?)</h3>', inner, re.S).group(1)
        sub = re.search(r'<small[^>]*>(.*?)</small>', head)
        name = text(re.sub(r'<small.*?</small>', '', head))
        num = aid.split('-')[1]
        dur = next((d for n, t, tt, d in rows if t == aid), '')
        bodyhtml = inner.split('<div class="song-body">', 1)[1].rsplit('</div>', 1)[0]
        vids = mv_tracks.get(aid, [])
        # 영상 아래 캡션(기존 페이지의 <p class="muted">)은 해당 영상 바로 아래로 옮기고, 제거된 영상의 캡션은 넣지 않는다 (v5.3)
        caps = {v: c for v, c in re.findall(r'<iframe[^>]*/embed/([\w-]+)[^>]*></iframe>\s*<p class="muted"[^>]*>(.*?)</p>', bodyhtml, re.S)}
        # 영상 위 제목 줄(기존 <p class="video-label">)도 해당 영상에 붙인다. 유형 이름과 같은 글자('공식 MV')는 영상 정보 줄과 겹치므로 생략 (v5.4)
        vlab = {v: c for c, v in re.findall(r'<p class="video-label">(.*?)</p>\s*<iframe[^>]*/embed/([\w-]+)', bodyhtml, re.S)}
        bodyhtml = re.sub(r'<p class="video-label">.*?</p>', '', bodyhtml, flags=re.S)
        # 작사·작곡 표기(v5.4 복원): 기존 페이지에서 가사 접기 상자 안에 있던 표기는 v5.3에서 상자와 함께 빠졌다 → 곡 정보 줄 아래로 옮긴다
        credit = []
        for dm in re.findall(r'<details class="lyrics">(.*?)</details>', bodyhtml, re.S):
            credit += re.findall(r'<p class="muted"[^>]*>\s*(작사[^<]*?)\s*</p>', dm)
            credit += re.findall(r'<div class="song-credit">(.*?)</div>', dm, re.S)
        bodyhtml = re.sub(r'<details class="lyrics">.*?</details>', lambda mm: re.sub(r'<div class="song-credit">.*?</div>', '', mm.group(0), flags=re.S), bodyhtml, flags=re.S)
        credit += re.findall(r'<div class="song-credit">(.*?)</div>', bodyhtml, re.S)
        bodyhtml = re.sub(r'<div class="song-credit">.*?</div>', '', bodyhtml, flags=re.S)
        credit = list(dict.fromkeys(c.strip() for c in credit if c.strip()))
        CREDITS_RESTORED[0] += sum(1 for c in credit)
        # v5.5: 크레딧은 data/credits/<artist>.json(기존 표기 우선 + 프로젝트 자료 보충)으로 224곡을 한 형식·한 위치에 표시
        crec = CREDITS.get(aid)
        if crec and crec.get('roles'):
            credit = [credit_line(crec)]
            CREDITS_SHOWN[0] += 1
        rest = re.sub(r'(<iframe[^>]*></iframe>)\s*<p class="muted"[^>]*>.*?</p>', r'\1', bodyhtml, flags=re.S)
        rest = re.sub(r'<iframe.*?</iframe>', '', rest, flags=re.S)
        rest = re.sub(r'<div>\s*</div>', '', rest)
        rest = re.sub(r'<p(?: class="muted")?(?: style="[^"]*")?>\s*</p>', '', rest)   # 문구 정리 뒤 남은 빈 문단
        had_lyrics = 'class="lyrics"' in rest or 'class="lyric"' in rest
        rest = re.sub(r'<details class="lyrics">.*?</details>', '', rest, flags=re.S)
        rest = re.sub(r'<pre class="lyric".*?</pre>', '', rest, flags=re.S)
        rest = strip_styles(rest).replace('<ul>', '<ul class="facts">', 1).strip()
        def vlabel(a):
            return VTYPES[a['type']]['label'] + ((' · ' + a['versionNote']) if a.get('versionNote') else '')

        def vinfo(v, a):
            """영상 아래 정보 줄: 유형 · (라이브) 공연명 · 공연일 · 공연장 · 출처 채널. 확인되지 않은 값은 넣지 않는다."""
            bits = ['<span class="mv-kind">%s</span>' % VTYPES[a['type']]['label']]
            lv = a.get('live') or {}
            if lv.get('event'):
                bits.append('<span>%s</span>' % html.escape(lv['event']))
            if lv.get('date'):
                bits.append('<span>%s</span>' % lv['date'].replace('-', '.'))
            if lv.get('venue'):
                bits.append('<span>%s</span>' % html.escape(lv['venue']))
            if a.get('versionNote'):
                bits.append('<span>%s</span>' % html.escape(a['versionNote']))
            bits.append('<span class="mv-src">출처: %s</span>' % html.escape(ALLOWED[a['channelId']]['name']))
            return '<p class="mv-info">%s</p>' % ''.join(bits)
        mv = ''.join('<div class="mv-item" data-type="%s"><div class="mv" data-yt="%s" data-type="%s" data-label="%s" data-play="%s" data-title="%s"><a href="https://www.youtube.com/watch?v=%s" target="_blank" rel="noopener noreferrer">YouTube에서 %s 보기</a></div>%s%s</div>'
                     % (a['type'], v, a['type'], attr(vlabel(a)), attr(VTYPES[a['type']]['play']), attr('%s — %s' % (name, vlabel(a))), v, vlabel(a),
                        vinfo(v, a), ''.join('<p class="mv-cap">%s</p>' % c for c in (
                            vlab.get(v) if text(vlab.get(v, '')) not in ('', VTYPES[a['type']]['label']) else None,
                            caps.get(v)) if c)) for v, a in vids)
        if len(vids) > 1:
            mv = '<div class="mv-group" aria-label="공식 영상 %d편">%s</div>' % (len(vids), mv)
        # 가사 카드(v5.4): mark_ja 뒤에 끼워 넣도록 자리표시만 둔다. 공개용 빌드는 공개 권한이 확인된 곡만
        lrec = LYR.get(aid)
        lyr = ''
        if lrec and lrec.get('status') == 'lyrics' and (research or ('spitz', slug, aid) in PUBLIC_LYR):
            LYR_CARDS[aid] = LR.card(aid, name, lrec['stanzas'], edition=lrec.get('edition', ''))
            lyr = '<!--LYRICS:%s-->' % aid
        nolyr = LR.meta_label(lrec)
        story = CR.song_story(content, aid, 'TRACK %s %s' % (num, name), refs, research) if content else ''
        # v5.6: 공통 곡 데이터(data/songs) 기준 — 발매 버전 비교, 관련 싱글·다른 수록 음반 미니 카드(양방향 링크)
        sg = RX.by_place.get((slug, aid))
        if sg:
            rel = RX.related_singles(R, sg) + RX.appearances(R, sg, exclude=slug, skip=COMPILATION_SKIP, label='다른 수록 음반') + RX.live_block(R, sg)
            story += RX.versions(R, sg) + RX.lyrics_compare(R, sg, slug, aid) + (('<div class="rel-row">%s</div>' % rel) if rel else '')
            report['related'] = report.get('related', 0) + rel.count('<li>')
            report['version_blocks'] = report.get('version_blocks', 0) + (1 if sg.get('versions') else 0)
        if notes and aid in notes['songs']:
            story = '<div class="song-story" data-status="draft"><div class="label">제작 비화 <span class="badge badge--draft">연구 초안</span></div><div class="prose">%s</div></div>' % ''.join(
                '<h3>%s</h3><p>%s</p><span class="src">%s%s</span>' % (html.escape(s['h']), html.escape(s['p']), s['src'], ('<span class="verify">%s</span>' % s['verify']) if s.get('verify') else '')
                for s in notes['songs'][aid])
        songs.append('<article class="song" id="%s" aria-labelledby="%s-t"><header class="song-head"><span class="no" aria-hidden="true">%s</span><div><h3 id="%s-t" lang="ja">%s</h3>'
                     '<div class="meta">TRACK %s%s%s%s%s</div>%s</div></header><div class="song-body">%s%s%s%s</div></article>'
                     % (aid, aid, num, aid, name, num, (' · %s' % dur) if dur else '', (' · <span>%s</span>' % sub.group(1)) if sub else '',
                        (' · <span class="tag">%s</span>' % nolyr) if nolyr else '',
                        (' · ' + ' / '.join(dict.fromkeys(VTYPES[a['type']]['label'] for v, a in vids))) if vids else '',
                        ''.join('<div class="song-credit">%s</div>' % c for c in credit),
                        mv, lyr, rest, story))
    body.append('<section class="section wrap" id="songs" aria-labelledby="h-songs"><div class="section-head"><h2 id="h-songs">%s</h2></div>%s</section>' % (h2('songs'), ''.join(songs)))
    toc_items.append(('songs', labels.get('songs', '곡별 상세')))

    extra = CR.extra_sections(content, refs, R, research) if content else {}
    for e_id, e_lab, e_html in extra.get('songs', []):
        body.append(e_html); toc_items.append((e_id, e_lab))
    for sid in ids:
        if sid in ('overview', 'tracks', 'songs'):
            continue
        sec = section(src, sid)
        inner = re.sub(r'<h2>.*?</h2>', '', sec, count=1, flags=re.S)
        lab = labels.get(sid) or h2(sid)
        if sid == 'sources':
            c_html, c_toc = CR.connections(content, data['works'], refs, R, slug=slug)
            if c_html:
                body.append(c_html); toc_items.append(c_toc)
            inner = inner + refs.html()
        body.append('<section class="section wrap" id="%s" aria-labelledby="h-%s"><div class="section-head"><h2 id="h-%s">%s</h2></div>%s</section>' % (sid, sid, sid, h2(sid), convert_generic(inner)))
        toc_items.append((sid, lab))
        for e_id, e_lab, e_html in extra.get(sid, []):
            body.append(e_html); toc_items.append((e_id, e_lab))
    if content:
        body.append(CR.research_holds(content, research))
    if notes:
        body[-1] = body[-1].replace('</section>', '<h3 class="subhead">제작 노트 근거 자료 <small class="muted">비공개 연구 자료 · 링크 없음</small></h3><ul class="bullets">%s</ul></section>' % ''.join(
            '<li>%s%s — %s</li>' % (s['title'], (' (%s)' % s['date'].replace('-', '.')) if s.get('date') else '', s['kind']) for s in notes['sources']))

    toc = ''.join('<a href="#%s">%s</a>' % (i, l) for i, l in toc_items)
    seq = work['seq']
    page = TEMPLATE.format(
        R=R, slug=slug, title=html.escape(title), seq=seq, ko=html.escape(ko), cover=attr(cover),
        desc=attr('%s — 스핏츠 %d번째 정규 앨범. 수록곡, 제작 이야기, 발매 사양, 공연 기록.' % (title, seq)),
        info=info_html, switch=switch, toc=toc, body=''.join(body), header=header(R, 'spitz'), footer=FOOTER,
        prev=prev_fallback(data, work))
    page = mark_ja(page)
    for aid_, card_ in LYR_CARDS.items():
        page = page.replace('<!--LYRICS:%s-->' % aid_, card_)
    out = pathlib.Path(out_root) / 'spitz/albums' / slug / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding='utf-8')
    report['ids_out'] = sorted(set(re.findall(r'\sid="([^"]+)"', page)))
    report['missing_ids'] = [i for i in report['ids_in'] if i not in report['ids_out']]
    report['lyrics_blocks_removed'] = src.count('class="lyrics"')
    report['videos'] = len(re.findall(r'data-yt="', page))
    report['lyric_cards'] = len(LYR_CARDS)
    report['song_credits'] = CREDITS_RESTORED[0]
    report['song_credits_shown'] = CREDITS_SHOWN[0]
    report['lyric_lines'] = sum(c.count('<p class="ln">') for c in LYR_CARDS.values())
    report['videos_in'] = len(re.findall(r'<iframe', src))
    report['normalized'] = sum(n for _, _, n in norm_log)
    return out, report


def prev_fallback(data, work):
    st = sorted([w for w in data['works'] if w['category'] == 'studio'], key=lambda w: w['seq'])
    i = st.index(work)
    p = st[i - 1] if i > 0 else None
    n = st[i + 1] if i + 1 < len(st) else None
    # JS가 없을 때의 대체 링크. 아직 v5가 아닌 페이지는 공개 사이트 주소(항상 유효)를 쓴다.
    href = lambda w: ('../%s/index.html' % w['id']) if w.get('pageStatus') == 'v5' else (SITE + w['page'])
    a = ('<a class="prev" href="%s"><span><small>← 이전</small><b lang="ja">%s</b></span></a>' % (href(p), html.escape(p['title']))) if p else '<span class="end">첫 번째 정규 앨범</span>'
    b = ('<a class="next" href="%s"><span><small>다음 →</small><b lang="ja">%s</b></span></a>' % (href(n), html.escape(n['title']))) if n else '<span class="end">최신 정규 앨범</span>'
    return a + b


BRAND = ('<svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="15" fill="currentColor"/>'
         '<circle cx="16" cy="16" r="10.5" fill="none" stroke="var(--al-bg)" stroke-opacity=".35"/>'
         '<circle cx="16" cy="16" r="7" fill="none" stroke="var(--al-bg)" stroke-opacity=".35"/><circle cx="16" cy="16" r="3.2" fill="var(--al-bg)"/></svg>')
MOON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>'


def header(R, cur):
    return ('<a class="skip" href="#main">본문으로 건너뛰기</a><header class="site-header"><div class="wrap">'
            '<a class="brand" href="{R}index.html" aria-label="SPHILATZ Music Archive 홈">{B}<b>SPHILATZ</b><span>Music Archive</span></a>'
            '<nav class="site-nav" aria-label="주 메뉴"><a href="{R}index.html"{h}>홈</a><a href="{R}spitz/index.html" lang="ja"{s}>スピッツ</a>'
            '<button class="icon-btn" type="button" data-theme-toggle aria-pressed="false" aria-label="다크 모드로 전환">{M}<span class="theme-label">다크</span></button></nav>'
            '</div></header>').format(R=R, B=BRAND, M=MOON, h=' aria-current="page"' if cur == 'home' else '', s=' aria-current="page"' if cur == 'spitz' else '')


HEAD = '''<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<script>(function(){{var t;try{{t=localStorage.getItem('sphilatz-theme')}}catch(e){{}}if(t!=='light'&&t!=='dark')t=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';document.documentElement.setAttribute('data-theme',t);try{{var l=JSON.parse(localStorage.getItem('sphilatz-lyrics')||'{{}}')||{{}};['o','r','k'].forEach(function(k){{if(l[k]===false)document.documentElement.classList.add('lyr-hide-'+k)}})}}catch(e){{}}}})()</script>
<link rel="icon" href="{R}assets/v5/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{R}assets/v5/sphilatz.css">
<link rel="stylesheet" href="{R}assets/v5/themes.css">
<script defer src="{R}assets/data/site-config.js"></script>
<script defer src="{R}assets/data/spitz-discography.js"></script>
<script defer src="{R}assets/v5/sphilatz.js"></script>'''

FOOTER = ('<footer class="site-footer"><div class="wrap"><b>SPHILATZ</b> Music Archive<br>'
          '독립적인 개인 음악 아카이브입니다. 아티스트 및 소속사와 공식적인 관계가 없습니다.<br>'
          '음반 재킷과 공식 영상의 권리는 각 권리자에게 있습니다.</div></footer>')

TEMPLATE = '''<!DOCTYPE html>
<html lang="ko" data-root="{R}" data-album="{slug}">
<head>
''' + HEAD + '''
<title>{title} | スピッツ | SPHILATZ MUSIC ARCHIVE</title>
<meta name="description" content="{desc}">
<meta property="og:type" content="music.album"><meta property="og:title" content="{title} — スピッツ">
<meta property="og:description" content="{desc}"><meta property="og:image" content="{cover}">
</head>
<body>
{header}
<main id="main">
<section class="album-hero" aria-labelledby="album-title"><div class="wrap">
<figure class="cover-stack" data-cover-switch style="margin:0">
<div class="cover cover--hero"><img src="{cover}" alt="{title} 앨범 재킷" width="800" height="800" fetchpriority="high"></div>
{switch}
</figure>
<div>
<p class="eyebrow"><a href="{R}spitz/index.html" lang="ja">スピッツ</a> · Studio Album {seq}</p>
<h1 id="album-title" lang="ja">{title}</h1>
<p class="ko">{ko}</p>
<table class="info-table"><caption class="sr-only">음반 기본 정보</caption>{info}</table>
</div>
</div></section>
<nav class="toc" aria-label="앨범 목차"><div class="wrap">{toc}</div></nav>
{body}
<nav class="wrap pager" data-pager="{slug}" aria-label="이전·다음 음반">{prev}</nav>
</main>
{footer}
</body>
</html>
'''


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('repo'); ap.add_argument('slug'); ap.add_argument('--out', default=str(HERE))
    ap.add_argument('--no-notes', action='store_true', help='연구 초안(제작 노트)을 넣지 않는다 — 공개용 빌드')
    a = ap.parse_args()
    out, rep = migrate(a.repo, a.slug, a.out, with_notes=not a.no_notes)
    print(json.dumps({k: v for k, v in rep.items() if k not in ('ids_in', 'ids_out')}, ensure_ascii=False))
    if rep['missing_ids']:
        sys.exit(1)
