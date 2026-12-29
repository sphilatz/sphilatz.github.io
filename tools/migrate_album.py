#!/usr/bin/env python3
"""기존(v4) 음반 페이지 → Hybrid Refined Editorial (STEP AG-04) 변환기

원칙:
- 콘텐츠(문장·표의 값·링크·영상 ID·앵커 ID)는 1글자도 바꾸지 않고 공통 UI 셸만 Hybrid Refined Editorial로 이식한다.
- 가사 카드는 단일 사이트 게시 권한 5튜플(data/publish-policy.json)에 승인된 곡만 dist/site HTML에 포함한다.
- 로컬 전체 가사 열람은 scripts/serve_site.py의 읽기 전용 로컬 뷰어를 통해 동일 가사 카드 v2 UI로 제공한다.
- 표준 라이브러리만 사용한다.
"""
import argparse, html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import content_render as CR
import lyrics_render as LR
import artist_profile as AP
import video_catalog as VC

HERE = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://sphilatz.github.io/'

JA = '\u3040-\u30ff\u31f0-\u31ff\uff66-\uff9f'
CJK = JA + '\u4e00-\u9fff\u3005\u3006\u30fc\u30fb\u301c'
_ja_run = re.compile('[「『（]?[%s]+(?:[（）、。][%s]+)*[」』）]?' % (CJK, CJK))
_terms_p = HERE / 'data/ja-terms.json'
TERMS = sorted(json.loads(_terms_p.read_text(encoding='utf-8'))['terms'], key=len, reverse=True) if _terms_p.exists() else []
_ja_quote = re.compile('[「『][^」』<>]*[%s][^」』<>]*[」』]' % CJK)

ICONS = {
    'vinyl': '<svg class="brand-mark" viewBox="0 0 28 28" fill="none" aria-hidden="true"><circle cx="14" cy="14" r="12" stroke="currentColor" stroke-width="2"/><circle cx="14" cy="14" r="7.5" stroke="currentColor" stroke-width="1" opacity=".45"/><circle cx="14" cy="14" r="3" fill="currentColor"/></svg>',
    'home': '<svg class="ic ic--sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 10.5L12 3l9 7.5"/><path d="M5 9.5V20h14V9.5"/></svg>',
    'search': '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.8-3.8"/></svg>',
    'moon': '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.5 14.5A8.5 8.5 0 1 1 9.5 3.5a6.8 6.8 0 0 0 11 11z"/></svg>',
    'menu': '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
    'close': '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>',
    'chevronDown': '<svg class="ic ic--sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>',
    'chevronLeft': '<svg class="ic ic--sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 6l-6 6 6 6"/></svg>',
    'chevronRight': '<svg class="ic ic--sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg>',
    'layers': '<svg class="ic ic--sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l9 4.5-9 4.5-9-4.5L12 3z"/><path d="M3 12.5L12 17l9-4.5"/><path d="M3 17l9 4.5 9-4.5"/></svg>',
    'disc': '<svg class="ic ic--sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="2.5"/></svg>',
    'music': '<svg class="ic ic--sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 18V6l11-2v12"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="17.5" cy="16" r="2.5"/></svg>',
    'users': '<svg class="ic ic--sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" aria-hidden="true"><circle cx="9" cy="8" r="3.2"/><path d="M3 19c0-3 2.7-5 6-5s6 2 6 5"/><circle cx="17" cy="9" r="2.5"/><path d="M17 14c2.2 0 4 1.4 4 4"/></svg>',
    'fileText': '<svg class="ic ic--sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6M8 13h8M8 17h5"/></svg>',
    'video': '<svg class="ic ic--sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M10 9l5 3-5 3V9z"/></svg>',
    'book': '<svg class="ic ic--sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v17H6.5A2.5 2.5 0 0 0 4 22V5.5z"/><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/></svg>',
    'clock': '<svg class="ic ic--sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/></svg>',
    'list': '<svg class="ic ic--sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" aria-hidden="true"><path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/></svg>',
}

MODULE_META = {
    'overview':   ('Artist Overview', 'Overview',   'layers',   'index.html'),
    'discography':('Discography',     'Discography','disc',     'discography/index.html'),
    'songs':      ('Songs',           'Songs',      'music',    'songs/index.html'),
    'members':    ('Members',         'Members',    'users',    'members/index.html'),
    'biography':  ('Biography',       'Biography',  'fileText', 'biography/index.html'),
    'live':       ('Live & Tour',     'Live & Tour','video',    'live/index.html'),
    'library':    ('Books & Interviews','Library',  'book',     'library/index.html'),
    'timeline':   ('Timeline',        'Timeline',   'clock',    'timeline/index.html'),
    'references': ('References',      'References', 'list',     'references/index.html'),
}


def mark_ja(fragment):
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
        res, pos = [], 0
        for qm in _ja_quote.finditer(part):
            res.append(('t', part[pos:qm.start()])); res.append(('j', qm.group(0))); pos = qm.end()
        res.append(('t', part[pos:]))
        res2 = []
        for kind, chunk in res:
            if kind == 'j' or not termre:
                res2.append((kind, chunk)); continue
            p2 = 0
            for tm in termre.finditer(chunk):
                res2.append(('t', chunk[p2:tm.start()])); res2.append(('j', tm.group(0))); p2 = tm.end()
            res2.append(('t', chunk[p2:]))
        res = [wrap(c) if k == 'j' else _ja_run.sub(lambda m: wrap(m.group(0)), c) for k, c in res2]
        out.append(''.join(res))
    h = ''.join(out)
    while True:
        h2 = re.sub(r'<span lang="ja"><span lang="ja">([^<]*)</span></span>', r'<span lang="ja">\1</span>', h)
        h2 = re.sub(r'(<span lang="ja">)([^<]*)<span lang="ja">([^<]*)</span>', r'\1\2\3', h2)
        if h2 == h:
            return h
        h = h2


def text(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s)).strip()


def attr(s):
    return html.escape(s, quote=True)


def strip_styles(s):
    return re.sub(r'\sstyle="[^"]*"', '', s)


def section(src, sid):
    m = re.search(r'<section class="panel" id="%s">(.*?)</section>' % re.escape(sid), src, re.S)
    return m.group(1) if m else None


def convert_tables(frag):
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
        width = max([len(hdr)] + [len(r) for r in cells]) if cells else len(hdr)
        spans, last_full = {}, None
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
    aud = json.loads((HERE / 'data/videos' / (artist + '.json')).read_text(encoding='utf-8'))
    A = json.loads((HERE / 'data/artists.json').read_text(encoding='utf-8'))
    a = next(x for x in A['artists'] if x['id'] == artist)
    kinds = set(a.get('channelPolicy', {}).get('allowedKinds', ['artist']))
    allowed = {c['channelId']: c for c in a.get('officialChannels', []) if c.get('kind', 'artist') in kinds}
    return aud['videos'], A['videoTypes'], allowed


CREDIT_LABELS = (('lyrics', '작사'), ('music', '작곡'), ('arrangement', '편곡'), ('orchestration', '오케스트레이션'))


def load_credits(artist, slug):
    p = HERE / 'data/credits' / (artist + '.json')
    if not p.exists():
        return {}
    a = next((a for a in json.loads(p.read_text(encoding='utf-8'))['albums'] if a['slug'] == slug), None)
    return {t['track']: t for t in a['tracks']} if a else {}


def credit_line(rec):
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
    rules = json.loads((HERE / 'data/legacy-text-rules.json').read_text(encoding='utf-8'))
    log = []
    for r in rules['album'].get(slug, []) + rules['global']:
        src, n = re.subn(r['find'], r['replace'], src)
        if n:
            log.append((r['why'], r['find'], n))
    return src, log


def number_refs(src):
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


COMPILATION_SKIP = ('cyclehit-box-1991-2017', 'cyclehit-playlist-2025-1991')
_RX = {}


def related_ctx(research):
    if research not in _RX:
        import release_render
        _RX[research] = release_render.Ctx(research)
    return _RX[research]


def artist_subnav(R, A, active_mod='discography'):
    """장문·상세 읽기 페이지 상단 가로 아티스트 서브내비 (Hybrid Refined Editorial)."""
    tabs = []
    for mid in A.active_modules():
        label, short, ic, rel = MODULE_META[mid]
        cur = ' aria-current="page"' if mid == active_mod else ''
        tabs.append('<a class="sub-tab" href="%s%s/%s"%s>%s<span>%s</span></a>' % (
            R, A.page_dir, rel, cur, ICONS[ic], html.escape(short)))
    return (
        '<div class="artist-subnav"><div class="wrap" role="navigation" aria-label="%s 아티스트 탐색">'
        '<a class="artist-subnav-title" href="%s%s"><span class="artist-subnav-dot" aria-hidden="true"></span>%s</a>%s'
        '</div></div>' % (attr(A.label_ko()), R, A.href, A.name_html(), ''.join(tabs))
    )


def header(R, cur, active_mod=''):
    """공통 Hybrid 전역 헤더 + 모바일 드로어.
    1~4팀: 직접 링크(홈 + 아티스트), 5팀 이상: 검색/드롭다운 아티스트 스위처 자동 전환."""
    pub_artists = AP.active()
    if len(pub_artists) <= 4:
        nav = ''.join('<a class="hdr-link" href="%s%s"%s%s>%s</a>' % (
            R, a.href, a.lang_attr(), ' aria-current="page"' if cur == a.id else '', html.escape(a.name)) for a in pub_artists)
        nav_html = '<a class="hdr-link" href="%sindex.html"%s>%s<span>홈</span></a>%s' % (
            R, ' aria-current="page"' if cur == 'home' else '', ICONS['home'], nav)
    else:
        items = ''.join('<a class="switcher-item" href="%s%s"%s>%s</a>' % (
            R, a.href, ' aria-current="true"' if cur == a.id else '', html.escape(a.name)) for a in pub_artists)
        nav_html = (
            '<a class="hdr-link" href="%sindex.html"%s>%s<span>홈</span></a>'
            '<div class="switcher"><button type="button" class="hdr-link" data-switcher-btn aria-expanded="false" aria-haspopup="true">아티스트 (%d) %s</button>'
            '<div class="switcher-menu" data-switcher-menu hidden>%s</div></div>'
            % (R, ' aria-current="page"' if cur == 'home' else '', ICONS['home'], len(pub_artists), ICONS['chevronDown'], items)
        )

    # Mobile Drawer
    drawer_global = '<a href="%sindex.html"%s>아카이브 홈</a>' % (R, ' aria-current="page"' if cur == 'home' else '') + ''.join(
        '<a href="%s%s"%s%s><span>%s</span></a>' % (R, a.href, a.lang_attr(), ' aria-current="page"' if cur == a.id and not active_mod else '', html.escape(a.name)) for a in pub_artists
    )
    drawer_inner = ''
    cur_art = next((a for a in pub_artists if a.id == cur), None)
    if cur_art:
        m_links = ''.join('<a href="%s%s/%s"%s><span>%s</span></a>' % (
            R, cur_art.page_dir, MODULE_META[m][3], ' aria-current="page"' if m == active_mod else '', html.escape(MODULE_META[m][0])) for m in cur_art.active_modules())
        drawer_inner = '<div class="drawer-group-label">%s 내부 탐색</div><div class="drawer-nav">%s</div>' % (html.escape(cur_art.label_ko()), m_links)

    drawer_html = (
        '<div class="drawer-backdrop" id="drawer-backdrop" hidden></div>'
        '<aside class="mobile-drawer" id="mobile-drawer" aria-label="모바일 탐색" hidden>'
        '<div class="drawer-head"><b>SPHILATZ</b><button type="button" class="hdr-btn hdr-btn--icon" data-drawer-close aria-label="메뉴 닫기">%s</button></div>'
        '<div class="drawer-group-label">전역 탐색</div><div class="drawer-nav">%s</div>%s'
        '</aside>' % (ICONS['close'], drawer_global, drawer_inner)
    )

    return (
        '<a class="skip" href="#main">본문으로 건너뛰기</a>'
        '<header class="site-header"><div class="wrap">'
        '<a class="brand" href="{R}index.html" aria-label="SPHILATZ Music Archive 홈">{V}<b>SPHILATZ</b><span>Music Archive</span></a>'
        '<nav class="site-nav hdr-nav" aria-label="주 메뉴">{N}</nav>'
        '<div class="hdr-actions">'
        '<button type="button" class="hdr-btn" data-search-open aria-label="아카이브 통합 검색 열기">{S}<span class="btn-label">검색</span><span class="kbd">/</span></button>'
        '<button type="button" class="hdr-btn icon-btn" data-theme-toggle aria-pressed="false" aria-label="다크 모드로 전환"><span data-theme-icon>{M}</span><span class="btn-label theme-label">다크</span></button>'
        '<button type="button" class="hdr-btn hdr-btn--icon hdr-mobile-btn" data-drawer-open aria-label="메뉴 열기" aria-expanded="false">{MENU}</button>'
        '</div></div></header>{DRAWER}'
    ).format(R=R, V=ICONS['vinyl'], N=nav_html, S=ICONS['search'], M=ICONS['moon'], MENU=ICONS['menu'], DRAWER=drawer_html)


def cover_term(category=None, work_type=None):
    """공통 작품 유형별 대표 이미지 표시 명칭 (STEP AG-04 R1 편집 정책)."""
    cat = (category or '').strip().lower()
    wt = (work_type or '').strip().lower()
    if cat == 'singles' or wt == 'single':
        return '싱글 표지'
    if cat in ('live-video', 'video') or wt in (
        'live video', 'live compilation', 'music video collection', 'concert film',
        'fan club exclusive', 'dvd', 'blu-ray', 'vhs', 'video',
    ):
        return '영상물 표지'
    if cat in (
        'studio', 'special', 'ep', 'collection', 'compilation', 'best', 'live',
        'cyclehit', 'other', 'album',
    ) or any(k in wt for k in ('album', 'ep', 'box', 'playlist', 'collection')):
        return '앨범 아트'
    return '커버 아트'


def cover_switch_label(category=None, work_type=None):
    """작품 유형별 커버 전환 컨트롤 레이블."""
    term = cover_term(category, work_type)
    if term == '싱글 표지':
        return '표지 전환'
    if term == '영상물 표지':
        return '영상물 표지 전환'
    if term == '앨범 아트':
        return '앨범 아트 전환'
    return '커버 아트 전환'


def footer_html(R=''):
    links = '<a href="%sindex.html">홈</a>' % R + ''.join(
        '<a href="%s%s"%s>%s</a>' % (R, a.href, a.lang_attr(), html.escape(a.name)) for a in AP.active()
    )
    return (
        '<footer class="site-footer"><div class="wrap"><div class="footer-grid">'
        '<div><b>SPHILATZ</b> Music Archive<br>'
        '독립적인 개인 음악 아카이브입니다. 아티스트 및 소속사와 공식적인 관계가 없습니다.<br>'
        '커버 아트와 공식 영상의 권리는 각 권리자에게 있습니다.</div>'
        '<div class="footer-links">%s</div>'
        '</div></div></footer>' % links
    )


FOOTER = footer_html('')


HEAD = '''<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<script>(function(){{document.documentElement.classList.add('js');var t;try{{t=localStorage.getItem('sphilatz-theme')}}catch(e){{}}if(t!=='light'&&t!=='dark')t=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';document.documentElement.setAttribute('data-theme',t);try{{var l=JSON.parse(localStorage.getItem('sphilatz-lyrics')||'{{}}')||{{}};['o','r','k'].forEach(function(k){{if(l[k]===false)document.documentElement.classList.add('lyr-hide-'+k)}})}}catch(e){{}}}})()</script>
<link rel="icon" href="{R}assets/v5/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{R}assets/v5/tokens-base.css">
<link rel="stylesheet" href="{R}assets/v5/themes.css">
<link rel="stylesheet" href="{R}assets/v5/sphilatz.css">
<script defer src="{R}assets/data/site-config.js"></script>
<script defer src="{R}assets/data/search-index.js"></script>
<script defer src="{R}assets/data/spitz-discography.js"></script>
<script defer src="{R}assets/v5/lyrics-card.js"></script>
<script defer src="{R}assets/v5/sphilatz.js"></script>'''


def head_for(R, artist):
    aid = artist.id if hasattr(artist, 'id') else artist
    return HEAD.format(R=R).replace('assets/data/spitz-discography.js', 'assets/data/%s-discography.js' % aid)


TEMPLATE = '''<!DOCTYPE html>
<html lang="ko" data-root="{R}" data-album="{slug}" data-artist-theme="spitz">
<head>
''' + HEAD + '''
<title>{title} | スピッツ | SPHILATZ MUSIC ARCHIVE</title>
<meta name="description" content="{desc}">
<meta property="og:type" content="music.album"><meta property="og:title" content="{title} — スピッツ">
<meta property="og:description" content="{desc}"><meta property="og:image" content="{cover}">
</head>
<body class="is-album-page">
{header}
{subnav}
<main id="main">
<section class="album-hero" aria-labelledby="album-title"><div class="wrap">
<figure class="cover-stack" data-cover-switch style="margin:0">
<div class="cover cover--hero"><img src="{cover}" alt="{title} 앨범 아트" width="800" height="800" fetchpriority="high"></div>
{switch}
</figure>
<div>
<nav class="breadcrumb" aria-label="현재 위치"><a href="{R}index.html">홈</a><span class="sep">/</span><a href="{R}spitz/index.html" lang="ja">スピッツ</a><span class="sep">/</span><a href="{R}spitz/discography/index.html">Discography</a><span class="sep">/</span><span aria-current="page">Studio Album {seq}</span></nav>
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


def prev_fallback(data, work):
    st = sorted([w for w in data['works'] if w['category'] == 'studio'], key=lambda w: w['seq'])
    i = st.index(work)
    p = st[i - 1] if i > 0 else None
    n = st[i + 1] if i + 1 < len(st) else None
    href = lambda w: ('../%s/index.html' % w['id']) if w.get('pageStatus') == 'v5' else (SITE + w['page'])
    a = ('<a class="prev" href="%s"><span><small>← 이전</small><b lang="ja">%s</b></span></a>' % (href(p), html.escape(p['title']))) if p else '<span class="end">첫 번째 정규 앨범</span>'
    b = ('<a class="next" href="%s"><span><small>다음 →</small><b lang="ja">%s</b></span></a>' % (href(n), html.escape(n['title']))) if n else '<span class="end">최신 정규 앨범</span>'
    return a + b


def migrate(repo, slug, out_root, with_notes=False):
    A = AP.use('spitz')
    data = json.loads((HERE / 'data/spitz-discography.json').read_text(encoding='utf-8'))
    work = next(w for w in data['works'] if w['id'] == slug)
    src = (pathlib.Path(repo) / 'spitz/albums' / slug / 'index.html').read_text(encoding='utf-8')
    src, norm_log = normalize_legacy(slug, src)
    src = number_refs(src)
    content = CR.load(slug)
    research = False   # AG-04 단일 사이트: 항상 게시 권한 정책(5튜플)으로만 동작
    notes = None
    ref_nums = [int(n) for n in re.findall(r'id="ref-(\d+)"', src)]
    refs = CR.Refs(content.get('refs', {}) if content else {}, (max(ref_nums) if ref_nums else 0) + 1)
    R = '../../../'
    report = {'slug': slug, 'ids_in': sorted(set(re.findall(r'\sid="([^"]+)"', src)))}
    CREDITS_RESTORED = [0]
    CREDITS_SHOWN = [0]
    CREDITS = load_credits('spitz', slug)
    RX = related_ctx(research)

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
                % (attr(cover), attr(title + ' 앨범 아트'), attr('오리지널 · ' + work['date'][:4]), work['date'][:4])]
        for e in editions:
            cap = '%s · %s · <a href="%s" target="_blank" rel="noopener noreferrer">공식 자료</a>' % (e['label'], e['date'].replace('-', '.'), e['source'])
            btns.append('<button class="chip" type="button" aria-pressed="false" data-cover-src="%s" data-cover-alt="%s" data-cover-caption="%s">%s</button>'
                        % (attr(R + 'assets/covers/spitz/' + (e.get('coverLarge') or e['cover'])), attr(title + ' ' + e['label'] + ' 앨범 아트'), attr(cap), e['label']))
        switch = '<div class="chip-row" role="group" aria-label="앨범 아트 전환" style="margin-top:12px">%s</div><figcaption>오리지널 · %s</figcaption>' % (''.join(btns), work['date'][:4])

    ids = re.findall(r'<section class="panel" id="([^"]+)">', src)
    labels = dict(re.findall(r'<a href="#([^"]+)">([^<]+)</a>', re.search(r'<nav class="tabs">(.*?)</nav>', src, re.S).group(1)))
    def h2(sid):
        sec = section(src, sid)
        return text(re.search(r'<h2>(.*?)</h2>', sec, re.S).group(1)) if sec else sid
    toc_items, body = [], []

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
        msg_html, msg_toc = CR.messages_section(content, refs)
        if msg_html:
            body.append(msg_html)
            toc_items.append(msg_toc)
        cr_html, cr_toc = CR.credits_section(content, refs)
        if cr_html:
            body.append(cr_html)
            toc_items.append(cr_toc)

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
        tail = text(tds[1].split('</a>', 1)[1]) if '</a>' in tds[1] else ''
        if tail:
            credits[m.group(1)] = tail
        extra = [(heads[i], text(tds[i])) for i in range(2, len(tds)) if i != di and i < len(heads) and text(tds[i])]
        if extra:
            credits[m.group(1)] = ' · '.join(([credits[m.group(1)]] if m.group(1) in credits else []) + ['%s %s' % kv for kv in extra])
    notes_tr = re.findall(r'<p class="muted">(.*?)</p>', tr)
    VIDS, VTYPES, ALLOWED = load_video_audit()
    LYR = LR.load('spitz', slug)
    VC_CAT = VC.SongVideoCatalog('spitz', VIDS, VTYPES, ALLOWED, RX.songs)
    mv_tracks = {}
    for a in re.findall(r'<article class="song" id="(track-\d+)">', src):
        sg_a = RX.by_place.get((slug, a))
        prim_a, more_a = VC_CAT.resolve(song_id=(sg_a or {}).get('id'), slug=slug, anchor=a, mode='studio', is_home=True)
        if prim_a or more_a:
            mv_tracks[a] = (prim_a, more_a)
    report['videos_removed'] = len(re.findall(r'<iframe', src))
    report['videos_by_type'] = {}
    for prim_a, more_a in mv_tracks.values():
        for _, v in list(prim_a) + list(more_a):
            report['videos_by_type'][v['type']] = report['videos_by_type'].get(v['type'], 0) + 1

    def badges(tid):
        if tid not in mv_tracks:
            return '<span></span>'
        prim_a, more_a = mv_tracks[tid]
        ts = list(dict.fromkeys(v['type'] for _, v in list(prim_a) + list(more_a)))
        return '<span class="badges">%s</span>' % ''.join('<span class="badge" title="%s">%s</span>' % (VTYPES[t]['label'], VTYPES[t]['badge']) for t in ts)
    tl = ''.join('<li><a href="#%s"><span class="no">%s</span><span class="t"><span lang="ja">%s</span>%s</span>%s<span class="d">%s</span></a></li>'
                 % (tid, int(n), t, ('<small class="credit">%s</small>' % credits[tid]) if tid in credits else '',
                    badges(tid), d) for n, tid, t, d in rows)
    total = len(rows)
    body.append('<section class="section wrap" id="tracks" aria-labelledby="h-tracks"><div class="section-head"><h2 id="h-tracks">%s</h2><span class="meta">%d곡</span></div>'
                '<ol class="tracklist">%s</ol>%s</section>' % (h2('tracks'), total, tl, ''.join('<p class="tracklist-note">%s</p>' % n for n in notes_tr if n.strip())))
    toc_items.append(('tracks', labels.get('tracks', '수록곡')))

    songs, LYR_CARDS = [], {}
    for aid, inner in re.findall(r'<article class="song" id="(track-\d+)">(.*?)</article>', src, re.S):
        head = re.search(r'<h3[^>]*>(.*?)</h3>', inner, re.S).group(1)
        sub = re.search(r'<small[^>]*>(.*?)</small>', head)
        name = text(re.sub(r'<small.*?</small>', '', head))
        num = aid.split('-')[1]
        dur = next((d for n, t, tt, d in rows if t == aid), '')
        bodyhtml = inner.split('<div class="song-body">', 1)[1].rsplit('</div>', 1)[0]
        prim_v, more_v = mv_tracks.get(aid, ([], []))
        vids = list(prim_v) + list(more_v)
        caps = {v: c for v, c in re.findall(r'<iframe[^>]*/embed/([\w-]+)[^>]*></iframe>\s*<p class="muted"[^>]*>(.*?)</p>', bodyhtml, re.S)}
        vlab = {v: c for c, v in re.findall(r'<p class="video-label">(.*?)</p>\s*<iframe[^>]*/embed/([\w-]+)', bodyhtml, re.S)}
        bodyhtml = re.sub(r'<p class="video-label">.*?</p>', '', bodyhtml, flags=re.S)
        credit = []
        for dm in re.findall(r'<details class="lyrics">(.*?)</details>', bodyhtml, re.S):
            credit += re.findall(r'<p class="muted"[^>]*>\s*(작사[^<]*?)\s*</p>', dm)
            credit += re.findall(r'<div class="song-credit">(.*?)</div>', dm, re.S)
        bodyhtml = re.sub(r'<details class="lyrics">.*?</details>', lambda mm: re.sub(r'<div class="song-credit">.*?</div>', '', mm.group(0), flags=re.S), bodyhtml, flags=re.S)
        credit += re.findall(r'<div class="song-credit">(.*?)</div>', bodyhtml, re.S)
        bodyhtml = re.sub(r'<div class="song-credit">.*?</div>', '', bodyhtml, flags=re.S)
        credit = list(dict.fromkeys(c.strip() for c in credit if c.strip()))
        CREDITS_RESTORED[0] += sum(1 for c in credit)
        crec = CREDITS.get(aid)
        if crec and crec.get('roles'):
            credit = [credit_line(crec)]
            CREDITS_SHOWN[0] += 1
        rest = re.sub(r'(<iframe[^>]*></iframe>)\s*<p class="muted"[^>]*>.*?</p>', r'\1', bodyhtml, flags=re.S)
        rest = re.sub(r'<iframe.*?</iframe>', '', rest, flags=re.S)
        rest = re.sub(r'<div>\s*</div>', '', rest)
        rest = re.sub(r'<p(?: class="muted")?(?: style="[^"]*")?>\s*</p>', '', rest)
        rest = re.sub(r'<details class="lyrics">.*?</details>', '', rest, flags=re.S)
        rest = re.sub(r'<pre class="lyric".*?</pre>', '', rest, flags=re.S)
        rest = strip_styles(rest).replace('<ul>', '<ul class="facts">', 1).strip()

        mv = VC_CAT.render_html(name, prim_v, more_v, legacy_vlab=vlab, legacy_caps=caps)

        lrec = LYR.get(aid)
        lyr = ''
        if lrec and lrec.get('status') == 'lyrics' and LR.is_lyrics_allowed('spitz', 'album', slug, aid):
            LYR_CARDS[aid] = LR.card(aid, name, lrec['stanzas'], edition=lrec.get('edition', ''), source_ref='spitz:album:%s:%s' % (slug, aid))
            lyr = '<!--LYRICS:%s-->' % aid
        nolyr = LR.meta_label(lrec)
        story = CR.song_story(content, aid, 'TRACK %s %s' % (num, name), refs, research) if content else ''
        sg = RX.by_place.get((slug, aid))
        if sg:
            rel = RX.related_singles(R, sg) + RX.appearances(R, sg, exclude=slug, skip=COMPILATION_SKIP, label='다른 수록 음반') + RX.live_block(R, sg)
            story += RX.versions(R, sg) + RX.lyrics_compare(R, sg, slug, aid) + (('<div class="rel-row">%s</div>' % rel) if rel else '')
            report['related'] = report.get('related', 0) + rel.count('<li>')
            report['version_blocks'] = report.get('version_blocks', 0) + (1 if sg.get('versions') else 0)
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

    toc = ''.join('<a href="#%s">%s</a>' % (i, l) for i, l in toc_items)
    seq = work['seq']
    page = TEMPLATE.format(
        R=R, slug=slug, title=html.escape(title), seq=seq, ko=html.escape(ko), cover=attr(cover),
        desc=attr('%s — 스핏츠 %d번째 정규 앨범. 수록곡, 제작 이야기, 발매 사양, 공연 기록.' % (title, seq)),
        info=info_html, switch=switch, toc=toc, body=''.join(body),
        header=header(R, 'spitz', 'discography'), subnav=artist_subnav(R, A, 'discography'),
        footer=footer_html(R), prev=prev_fallback(data, work))
    page = mark_ja(page)
    for aid_, card_ in LYR_CARDS.items():
        page = page.replace('<!--LYRICS:%s-->' % aid_, card_)
    out = pathlib.Path(out_root) / 'spitz/albums' / slug / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding='utf-8', newline='\n')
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


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('repo'); ap.add_argument('slug'); ap.add_argument('--out', default=str(HERE))
    ap.add_argument('--no-notes', action='store_true')
    a = ap.parse_args()
    out, rep = migrate(a.repo, a.slug, a.out, with_notes=False)
    print(json.dumps({k: v for k, v in rep.items() if k not in ('ids_in', 'ids_out')}, ensure_ascii=False))
    if rep['missing_ids']:
        sys.exit(1)
