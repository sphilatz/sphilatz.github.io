#!/usr/bin/env python3
"""Hybrid Refined Editorial (STEP AG-04) 페이지 셸 및 안 A 정보 구조 렌더러

생성 페이지:
  - index.html                             (Modern Editorial 대문 — C01)
  - 404.html                               (누락 페이지 안내 — 게시 아티스트 Overview + Discography)
  - design/components.html                 (단일 디자인 시스템 견본 + 가사 카드 v2 안전 견본)
  - <artist>/index.html                    (Artist Overview — Refined Archive C02 + #<cat> 해시 호환)
  - <artist>/discography/index.html        (Discography — PC 줄바꿈 / 모바일 스와이프+화살표 카테고리 UX)
  - <artist>/songs/index.html              (통합 Songs 색인 → 실제 상세 URL#track-NN 직결)
  - <artist>/members/index.html            (Members 목록 — 밴드 전용, 솔로 자동 차단)
  - <artist>/members/<slug>/index.html     (Member 상세 — 크레딧 자동 집계)
  - <artist>/live/index.html               (Live & Tour 허브 — 데이터 있는 아티스트만 활성)
  - <artist>/timeline/index.html           (연대표 — 발매·싱글·영상·결성/데뷔 자동 병합)
  - <artist>/references/index.html         (공개 참고문헌 통합 허브)
"""
import argparse, html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import migrate_album as M
import lyrics_render as LR
import live_render as LV
import artist_profile as AP
import biography_render as BR

HERE = M.HERE
LIVE = M.SITE
esc = lambda s: html.escape(str(s), quote=False)
attr = lambda s: html.escape(str(s), quote=True)


def head(R, extra='', artist=None, inline_head=''):
    h = M.head_for(R, artist) if artist else M.HEAD.format(R=R)
    if inline_head:
        h = inline_head.strip() + '\n' + h
    if extra:
        js = '<script defer src="%sassets/v5/sphilatz.js"></script>' % R
        assert js in h
        h = h.replace(js, extra.strip() + '\n' + js)
    return h


def _load_artist_bundle(A):
    """아티스트 1팀의 공개 집계용 실제 데이터 로드(가사/비공개 파일은 읽지 않는다)."""
    d = json.loads(A.data('discography').read_text(encoding='utf-8'))
    singles = json.loads(A.data('singles').read_text(encoding='utf-8'))['singles'] if A.data('singles').exists() else []
    live = LV.load(A.id)
    videos = live.get('videos', []) if live else []
    songs_data = json.loads(A.data('songs').read_text(encoding='utf-8')) if A.data('songs').exists() else {'songs': [], 'counts': {'songs': 0}}
    members_data = json.loads(A.data('members').read_text(encoding='utf-8')) if A.data('members').exists() else {'memberships': []}
    enabled_cats = {c['id'] for c in d['categories'] if c.get('enabled')}
    albums = [w for w in d['works'] if w['category'] in enabled_cats]
    studio = sorted([w for w in albums if w['category'] == 'studio'], key=lambda w: w['seq'])
    total_works = len(albums) + len(singles) + len(videos)
    return {
        'disco': d,
        'albums': albums,
        'studio': studio,
        'singles': singles,
        'live': live,
        'videos': videos,
        'songs': songs_data.get('songs', []),
        'song_count': songs_data.get('counts', {}).get('songs', len(songs_data.get('songs', []))),
        'memberships': members_data.get('memberships', []),
        'total_works': total_works,
    }


def _load_persons():
    pdir = HERE / 'data/persons'
    if not pdir.exists():
        return {}
    out = {}
    for f in sorted(pdir.glob('*.json')):
        obj = json.loads(f.read_text(encoding='utf-8'))
        out[obj['id']] = obj
    return out


def _member_credits_index(A, bundle, persons):
    """기존 data/credits/<artist>.json + data/songs/<artist>.json 에서 person.creditAliases 기반 크레딧 자동 집계."""
    alias_to_pid = {}
    for pid, p in persons.items():
        for al in p.get('creditAliases', []):
            alias_to_pid[al] = pid
    by_pid = {pid: {'lyrics': [], 'music': [], 'arrangement': [], 'tracks': {}} for pid in persons}
    works_by_id = {w['id']: w for w in bundle['disco']['works']}
    singles_by_id = {s['id']: s for s in bundle['singles']}

    def add_credit(pid, role, title, release_title, year, href):
        rec = by_pid[pid]['tracks'].setdefault((title, href), {'title': title, 'work': release_title, 'year': year, 'href': href, 'roles': []})
        if role not in rec['roles']:
            rec['roles'].append(role)
        if role in ('lyrics', 'music', 'arrangement'):
            by_pid[pid][role].append(title)

    # 1) data/credits/<artist>.json (Spitz 18 studio albums = 224 tracks)
    cp = A.data('credits')
    if cp.exists():
        cdata = json.loads(cp.read_text(encoding='utf-8'))
        for alb in cdata.get('albums', []):
            w = works_by_id.get(alb['slug'], {})
            w_page = w.get('page') or ('%s/albums/%s/index.html' % (A.page_dir, alb['slug']))
            w_title = w.get('title') or alb.get('title') or alb['slug']
            w_year = (w.get('date') or '')[:4]
            for tr in alb.get('tracks', []):
                href = '%s#%s' % (w_page, tr['track'])
                for role in ('lyrics', 'music', 'arrangement'):
                    for nm in (tr.get('roles') or {}).get(role) or []:
                        pid = alias_to_pid.get(nm)
                        if pid:
                            add_credit(pid, role, tr['title'], w_title, w_year, href)

    # 2) data/songs/<artist>.json (non-studio / single songs with inline credits)
    for sg in bundle['songs']:
        roles = (sg.get('credits') or {}).get('roles') or {}
        if not roles:
            continue
        h = sg.get('home') or {}
        if h.get('type') == 'single' and h.get('single') in singles_by_id:
            s_obj = singles_by_id[h['single']]
            href = '%s/singles/%s/index.html#%s' % (A.page_dir, h['single'], h.get('anchor', ''))
            w_title = s_obj['title']
        elif h.get('release') in works_by_id:
            w_obj = works_by_id[h['release']]
            href = '%s#%s' % (w_obj.get('page', ''), h.get('anchor', ''))
            w_title = w_obj['title']
        else:
            continue
        w_year = (sg.get('firstDate') or '')[:4]
        for role in ('lyrics', 'music', 'arrangement'):
            for nm in roles.get(role) or []:
                pid = alias_to_pid.get(nm)
                if pid:
                    add_credit(pid, role, sg['title'], w_title, w_year, href)

    return by_pid


def _rail_html(R, A, bundle, active_mod, compact=False):
    """Refined Archive (C02) 좌측 아티스트 레일."""
    counts = {
        'overview': '',
        'discography': str(bundle['total_works']),
        'songs': str(bundle['song_count']),
        'members': str(len(bundle['memberships'])),
        'live': str(len(bundle['videos'])) if bundle['videos'] else '',
        'timeline': str(len(bundle['studio']) + (1 if A.formed else 0)) + '+',
        'references': '출처',
        'biography': '서사',
        'library': '문헌',
    }
    nav_items = []
    for mid in A.active_modules():
        label, short, ic, rel = M.MODULE_META[mid]
        cur = ' aria-current="page"' if mid == active_mod else ''
        cnt = ('<span class="rn-cnt">%s</span>' % esc(counts.get(mid, ''))) if counts.get(mid) else ''
        nav_items.append('<a href="%s%s/%s"%s><span class="rn-left">%s<span>%s</span></span>%s</a>' % (
            R, A.page_dir, rel, cur, M.ICONS[ic], esc(label), cnt))

    is_ov = active_mod == 'overview'
    name_tag = ('<h1%s>%s</h1>' % (A.lang_attr(), esc(A.name))) if is_ov else (
        '<a class="rail-name" href="%s%s"%s>%s</a>' % (R, A.href, A.lang_attr(), esc(A.name)))
    sub_parts = [x for x in (A.name_ko, A.name_en) if x]
    bc = (
        '<nav class="breadcrumb" aria-label="현재 위치"><a href="%sindex.html">홈</a><span class="sep">/</span><span aria-current="page">%s</span></nav>'
        % (R, esc(A.name))
    ) if is_ov else ''

    photo_html = ''
    if A.photo:
        photo_html = '<div class="rail-photo"><img src="%s%s" alt="%s 대표 사진" style="object-position:%s" width="1200" height="800"></div>' % (
            R, attr(A.photo), attr(A.name), attr(A.photo_position))

    facts_html = ''
    if not compact:
        rows = []
        if A.formed:
            rows.append('<tr><th>결성</th><td class="num">%s</td></tr>' % esc(A.formed))
        if A.major_debut:
            rows.append('<tr><th>데뷔</th><td class="num">%s</td></tr>' % esc(A.major_debut.replace('-', '.')))
        act_ko = {'active': '활동 중', 'hiatus': '활동 휴지', 'disbanded': '해산', 'deceased': '활동 종료'}.get(A.activity_status, '')
        ent_ko = {'band': '%d인조 밴드' % len(bundle['memberships']) if bundle['memberships'] else '밴드', 'solo': '솔로 아티스트', 'duo': '듀오'}.get(A.entity_type, A.entity_type)
        rows.append('<tr><th>편성</th><td>%s%s</td></tr>' % (esc(ent_ko), (' (%s)' % act_ko) if act_ko else ''))
        if A.label:
            rows.append('<tr><th>레이블</th><td>%s</td></tr>' % esc(A.label))
        facts_html = '<table class="rail-facts" aria-label="기본 활동 정보"><tbody>%s</tbody></table>' % ''.join(rows)

    return (
        '<aside class="artist-rail" aria-label="%s 프로필 및 탐색">%s'
        '<div class="rail-identity">%s%s<div class="ko">%s</div></div>'
        '<nav class="rail-nav" aria-label="%s 내부 메뉴">%s</nav>%s</aside>'
        % (attr(A.label_ko()), photo_html, bc, name_tag, esc(' · '.join(sub_parts)), attr(A.label_ko()), ''.join(nav_items), facts_html)
    )


def _work_card_static(R, A, w):
    cterm = M.cover_term(w.get('category'), w.get('type'))
    cov = ('<img src="%s" alt="%s %s" loading="lazy" decoding="async" width="480" height="480">' % (
        attr(A.cover_url(R, w['cover'])), attr(w['title']), attr(cterm))) if w.get('cover') else (
        '<span lang="ja">%s</span>' % esc(w['title']))
    cls = 'cover is-contain' if w.get('cover') else 'cover is-empty'
    tlab = ('Studio Album %d' % w['seq']) if w['category'] == 'studio' else w.get('type', '')
    return (
        '<a class="work-card" href="%s%s" data-album="%s">'
        '<div class="%s">%s</div>'
        '<div class="type">%s</div>'
        '<div class="title" lang="ja">%s</div>'
        '<div class="date">%s</div>'
        '</a>' % (R, attr(w['page']), attr(A.theme_key(w['id'])), cls, cov, esc(tlab), esc(w['title']), esc((w.get('date') or '').replace('-', '.')))
    )


def home(R=''):
    """Modern Editorial (C01) 사이트 대문 — 게시 아티스트(publishStatus=='published') 균형 2열 배치, 빈 자리표시자 0건."""
    pub = AP.active()
    bundles = {a.id: _load_artist_bundle(a) for a in pub}
    tot_works = sum(b['total_works'] for b in bundles.values())
    tot_songs = sum(b['song_count'] for b in bundles.values())

    plates = []
    curated = []
    for A in pub:
        b = bundles[A.id]
        photo = ('<a class="artist-photo-link" href="%s%s" tabindex="-1" aria-hidden="true">'
                 '<img src="%s%s" alt="%s 대표 사진" style="object-position:%s" width="1200" height="800" fetchpriority="high"></a>'
                 % (R, A.href, R, attr(A.photo), attr(A.name), attr(A.photo_position))) if A.photo else ''
        meta_bits = []
        if A.formed:
            meta_bits.append('%s–' % A.formed[:4])
        meta_bits.append('작품 %d' % b['total_works'])
        meta_bits.append('고유 곡 %d' % b['song_count'])
        if b['videos']:
            meta_bits.append('영상 %d' % len(b['videos']))
        plates.append(
            '<article class="artist-plate" data-artist-theme="%s">%s'
            '<div class="plate-body">'
            '<div class="accent-rule" aria-hidden="true"></div>'
            '<div class="plate-top"><a class="plate-name" href="%s%s"%s>%s</a><span class="plate-ko">%s</span></div>'
            '<div class="plate-meta">%s</div>'
            '<p class="plate-desc">%s</p>'
            '<div class="plate-actions">'
            '<a class="btn btn--primary" href="%s%s">아티스트 아카이브 →</a>'
            '<a class="btn" href="%s%s">Discography</a>'
            '</div></div></article>'
            % (A.id, photo, R, A.href, A.lang_attr(), esc(A.name), esc(A.name_ko),
               ''.join('<span>%s</span>' % esc(x) for x in meta_bits), esc(A.summary),
               R, A.href, R, A.discography_href)
        )
        # Pick 3 balanced representative studio albums per artist (latest 2 + iconic earlier)
        st = b['studio']
        picks = []
        if A.id == 'spitz':
            for slug in ('kettle', 'himitsu-studio', 'indigo-chiheisen'):
                w = next((x for x in st if x['id'] == slug), None)
                if w:
                    picks.append((A, w))
        elif A.id == 'mrchildren':
            for slug in ('ubugoe', 'shinkai', 'discovery'):
                w = next((x for x in st if x['id'] == slug), None)
                if w:
                    picks.append((A, w))
        if not picks and st:
            picks = [(A, x) for x in st[-3:][::-1]]
        curated.extend(picks)

    curated_html = ''.join(_work_card_static(R, A, w) for A, w in curated[:6])
    nos_artists = ''.join('<li><a href="%s%s"><b>%s</b><span class="status">아티스트 아카이브 →</span></a></li>' % (R, a.href, esc(a.name)) for a in pub)

    return M.mark_ja(f'''<!DOCTYPE html>
<html lang="ko" data-root="{R}" data-page-type="home">
<head>
{head(R, '<script defer src="' + R + 'assets/data/artists.js"></script>')}
<title>SPHILATZ MUSIC ARCHIVE</title>
<meta name="description" content="좋아하는 아티스트의 음반·수록곡·크레딧·공식 영상·제작 이야기를 출처 기반으로 기록하는 독립 음악 아카이브.">
<meta property="og:title" content="SPHILATZ MUSIC ARCHIVE"><meta property="og:type" content="website">
<meta property="og:description" content="좋아하는 아티스트의 음반·수록곡·크레딧·공식 영상·제작 이야기를 출처 기반으로 기록하는 독립 음악 아카이브.">
</head>
<body>
{M.header(R, 'home')}
<main id="main">
<section class="home-masthead wrap" aria-labelledby="home-title">
  <div class="home-masthead-inner">
    <div>
      <div class="home-kicker">SPHILATZ MUSIC ARCHIVE</div>
      <h1 id="home-title">출처 기반 음악 아카이브</h1>
      <p class="home-lead">음반, 수록곡, 크레딧, 공식 영상, 공연 기록과 제작 이야기를 아티스트별로 체계적으로 기록합니다.</p>
    </div>
    <ul class="home-metrics" aria-label="아카이브 전체 현황">
      <li><b>{len(pub)}</b><span>아티스트</span></li>
      <li><b>{tot_works}</b><span>등록 작품</span></li>
      <li><b>{tot_songs}</b><span>고유 수록곡</span></li>
    </ul>
  </div>
  <div class="artist-grid" id="artists">{''.join(plates)}</div>
  <noscript><ul class="artists">{nos_artists}</ul></noscript>
</section>

<section class="section wrap" aria-labelledby="h-curated">
  <div class="section-head">
    <h2 id="h-curated">대표 음반 아카이브</h2>
    <span class="meta">수록곡 · 크레딧 · 공식 영상 · 발매 사양</span>
  </div>
  <div class="curated-grid">{curated_html}</div>
</section>

<section class="section wrap" id="about" aria-labelledby="h-about">
  <h2 id="h-about" class="sr-only">아카이브 원칙</h2>
  <div class="principles">
    <div class="principle"><h3>출처 기반 기록</h3><p>음반 기본 정보, 발매 사양, 공식 영상, 공연 기록과 제작 이야기에 확인 가능한 출처와 열람 범위를 함께 적습니다.</p></div>
    <div class="principle"><h3>아티스트 중심 확장 구조</h3><p>모든 아티스트는 공통 데이터 스키마와 정보 구조 위에서 일관된 탐색 경험을 제공하며, 자료가 확인된 모듈만 활성화합니다.</p></div>
    <div class="principle"><h3>곡별 대표 수록 위치(Home)</h3><p>동일 곡이 싱글·컴필레이션·라이브에 반복 수록되어도 대표 수록 음반의 트랙 앵커 한 곳을 중심으로 모든 연결을 잇습니다.</p></div>
  </div>
</section>
</main>
{M.footer_html(R)}
</body>
</html>
''')


def overview(artist='spitz', R='../', bio_override=None, preview_mode=False):
    """안 A Artist Overview (<artist>/index.html) — Refined Archive C02 + 선택적 #<cat> 해시 호환."""
    A = AP.use(artist)
    b = _load_artist_bundle(A)
    persons = _load_persons()
    cred_idx = _member_credits_index(A, b, persons)

    bio_card = ''
    if bio_override is not None:
        bio_card = BR.overview_card_html(A, bio_override, R, preview_mode=preview_mode)
    elif A.module_enabled('biography'):
        try:
            bio_obj = json.loads(A.data('biography').read_text(encoding='utf-8'))
            ok_bio, _ = BR.validate_biography_publishable(bio_obj)
            if ok_bio:
                bio_card = BR.overview_card_html(A, bio_obj, R, preview_mode=False)
        except Exception:
            bio_card = ''
    bio_card_block = ('\n\n  ' + bio_card) if bio_card else ''

    # Dynamic hash compatibility script (AG-02 §3.1): ONLY redirect known discography category hashes!
    cat_ids = ['all'] + [c['id'] for c in b['disco']['categories'] if c.get('enabled')]
    cats_js = '{' + ','.join('%s:1' % json.dumps(cid) for cid in cat_ids) + '}'
    hash_script = (
        '<script>(function(){var h=(location.hash||"").slice(1).toLowerCase();'
        'var cats=%s;if(h&&cats[h]){location.replace("./discography/index.html#"+encodeURIComponent(h));}})();</script>'
        % cats_js
    )

    # Noscript explicit category fallback links
    nos_cats = ' · '.join('<a href="discography/index.html#%s">%s</a>' % (c['id'], esc(c['label'])) for c in sorted(b['disco']['categories'], key=lambda x: x['order']) if c.get('enabled'))

    # Representative 6 studio albums (newest 6)
    rep_albums = b['studio'][-6:][::-1]
    albums_html = ''.join(_work_card_static(R, A, w) for w in rep_albums)

    # Confirmed members summary table (if band with memberships)
    members_sec = ''
    if A.module_enabled('members') and b['memberships']:
        mrows = []
        for ms in sorted(b['memberships'], key=lambda x: x.get('order', 99)):
            p = persons.get(ms['personId'])
            if not p:
                continue
            pn = p['primaryName']
            roles = ' · '.join(ms.get('roles', []))
            period = ' / '.join('%s–%s' % (pr['start']['display'], pr['end']['display'] if pr.get('end') else '현재') for pr in ms.get('periods', []))
            ccount = len(cred_idx.get(p['id'], {}).get('tracks', {}))
            cnote = ('%d곡' % ccount) if ccount else '프로필 보기'
            mrows.append(
                '<tr><td><a href="members/%s/index.html"><b lang="%s">%s</b></a> <small class="muted">%s</small></td>'
                '<td>%s</td><td class="num">%s</td><td class="r"><a href="members/%s/index.html">%s</a></td></tr>'
                % (p['id'], attr(pn.get('lang', 'ja')), esc(pn['native']), esc(pn.get('ko', '')),
                   esc(roles), esc(period), p['id'], esc(cnote))
            )
        members_sec = (
            '<section id="ov-members" aria-labelledby="h-ov-members">'
            '<div class="section-head"><h2 id="h-ov-members">Members</h2><a class="section-link" href="members/index.html">멤버 상세 보기 →</a></div>'
            '<div class="table-card"><table class="data-table stack"><thead><tr><th>이름</th><th>담당</th><th>활동 기간</th><th class="r">크레딧·상세</th></tr></thead>'
            '<tbody>%s</tbody></table></div></section>' % ''.join(mrows)
        )

    # 4-box stats
    stat_boxes = [
        (b['total_works'], '등록 작품'),
        (len(b['studio']), '정규 앨범'),
        (b['song_count'], '고유 수록곡'),
        (len(b['videos']) if b['videos'] else len(b['albums']), '영상 작품' if b['videos'] else '등록 음반'),
    ]
    stats_html = ''.join('<div class="stat-box"><b>%d</b><span>%s</span></div>' % (n, esc(lab)) for n, lab in stat_boxes)

    desc = '%s 아티스트 아카이브 — 대표 음반, 전체 디스코그래피, 수록곡 색인, 멤버 정보.' % A.label_ko()
    return M.mark_ja(f'''<!DOCTYPE html>
<html lang="ko" data-root="{R}" data-page-type="overview"{A.html_attr()}>
<head>
{head(R, artist=A, inline_head=hash_script)}
<title>{esc(A.name)} — Artist Overview | SPHILATZ MUSIC ARCHIVE</title>
<meta name="description" content="{attr(desc)}">
<meta property="og:title" content="{esc(A.name)} — Artist Overview | SPHILATZ MUSIC ARCHIVE"><meta property="og:type" content="website">
</head>
<body>
{M.header(R, A.id, 'overview')}
<main id="main" class="wrap archive-shell">
{_rail_html(R, A, b, 'overview', compact=False)}
<div class="archive-main">
  <section class="summary-box" id="ov-summary" aria-label="아티스트 요약">
    <p>{esc(A.summary)}</p>
    <div class="summary-actions">
      <a class="btn btn--primary" href="discography/index.html">전체 디스코그래피 보기 →</a>
      <a class="btn" href="songs/index.html">전체 수록곡 색인 ({b['song_count']}곡)</a>
    </div>
    <noscript><p class="muted" style="font-size:var(--fs-xs)">카테고리 바로가기: {nos_cats}</p></noscript>
  </section>{bio_card_block}

  <section class="stat-strip" id="ov-stats" aria-label="아카이브 주요 통계">{stats_html}</section>

  <section id="ov-albums" aria-labelledby="h-ov-albums">
    <div class="section-head"><h2 id="h-ov-albums">대표 정규 앨범</h2><a class="section-link" href="discography/index.html#studio">정규 앨범 전체 보기 →</a></div>
    <div class="ov-album-grid">{albums_html}</div>
  </section>

  {members_sec}
</div>
</main>
{M.footer_html(R)}
</body>
</html>
''')


def discography(R='../../', artist='spitz'):
    """안 A Discography (<artist>/discography/index.html, data-root="../../")
    - Refined Archive 컴팩트 좌측 레일 + 우측 디스코그래피 앱
    - AG-04 §7: 데스크톱 자동 줄바꿈 / 모바일 가로 스와이프 + 좌우 chevron 버튼 + 가장자리 힌트
    - 기존 모든 기능(검색·카테고리·카테고리별/발매순·최신순/오래된순·재킷/목록·에디션 전환·싱글/영상 필터) 100% 보존."""
    A = AP.use(artist)
    b = _load_artist_bundle(A)
    data = b['disco']
    studio = sorted([w for w in data['works'] if w['category'] == 'studio'], key=lambda w: w['seq'])
    nos = ''.join(f'<li><a href="{(R + w["page"]) if w.get("pageStatus") == "v5" else LIVE + w["page"]}">{esc(w["title"])}</a> ({w["date"][:4]})</li>' for w in studio)
    cats = sorted([c for c in data['categories'] if c['enabled'] and c['id'] not in ('studio', 'singles')], key=lambda c: c['order'])
    for c in cats:
        ws = sorted([w for w in data['works'] if w['category'] == c['id'] and w.get('pageStatus') == 'v5'], key=lambda w: w['date'])
        if ws:
            nos += '</ol><h2>%s</h2><ol>' % esc(c['label']) + ''.join(f'<li><a href="{R}{w["page"]}">{esc(w["title"])}</a> ({w["date"][:4]})</li>' for w in ws)
    if b['singles']:
        nos += '</ol><h2>Singles</h2><ol>' + ''.join(f'<li><a href="../singles/{x["id"]}/index.html">{esc(x["title"])}</a> ({x["date"][:4]})</li>' for x in b['singles'])
    if b['videos']:
        nos += '</ol><h2>Live &amp; Video</h2><ol>' + ''.join(f'<li><a href="../videos/{v["slug"]}/index.html">{esc(v["title"])}</a> ({(v.get("date") or "")[:4]})</li>' for v in b['videos'])

    labels = {c['id']: c['label'] for c in data['categories']}
    desc = A.site.get('discographyDescription') or '%s 디스코그래피 — 앨범명·수록곡 검색, 카테고리별·발매순 보기.' % A.label_ko()
    an = esc(A.name)
    grid = '<svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><rect x="1" y="1" width="6" height="6" rx="1"/><rect x="9" y="1" width="6" height="6" rx="1"/><rect x="1" y="9" width="6" height="6" rx="1"/><rect x="9" y="9" width="6" height="6" rx="1"/></svg>'
    lst = '<svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><rect x="1" y="2" width="14" height="2" rx="1"/><rect x="1" y="7" width="14" height="2" rx="1"/><rect x="1" y="12" width="14" height="2" rx="1"/></svg>'

    return M.mark_ja(f'''<!DOCTYPE html>
<html lang="ko" data-root="{R}" data-page-type="discography"{A.html_attr()}>
<head>
{head(R, artist=A)}
<title>{an} — Discography | SPHILATZ MUSIC ARCHIVE</title>
<meta name="description" content="{attr(desc)}">
<meta property="og:title" content="{an} — Discography | SPHILATZ MUSIC ARCHIVE"><meta property="og:type" content="website">
</head>
<body>
{M.header(R, A.id, 'discography')}
<main id="main" class="wrap archive-shell archive-shell--compact">
{_rail_html(R, A, b, 'discography', compact=True)}
<div class="archive-main">
  <header class="page-head--inline">
    <nav class="breadcrumb" aria-label="현재 위치"><a href="{R}index.html">홈</a><span class="sep">/</span><a href="../index.html"{A.lang_attr()}>{an}</a><span class="sep">/</span><span aria-current="page">Discography</span></nav>
    <h1>Discography</h1>
    <p class="lead-sm">{esc(desc)}</p>
    <ul class="disco-stats" id="disco-stats" aria-label="수록 현황"></ul>
  </header>

  <div class="disco-bar--inline">
    <div class="cat-strip" data-cat-strip>
      <button type="button" class="cat-nav-btn cat-nav-btn--prev" aria-label="이전 카테고리 보기" disabled>{M.ICONS['chevronLeft']}</button>
      <nav class="chip-row" id="disco-cats" aria-label="음반 카테고리"></nav>
      <button type="button" class="cat-nav-btn cat-nav-btn--next" aria-label="다음 카테고리 보기">{M.ICONS['chevronRight']}</button>
    </div>
    <div class="disco-controls">
      <input class="field" id="disco-q" type="search" placeholder="앨범명 · 수록곡 · 연도 검색" aria-label="앨범명, 수록곡명, 연도로 검색" autocomplete="off">
      <div class="opts">
        <div class="seg" role="group" aria-label="배열 방식"><button type="button" data-arrange="grouped" title="카테고리별로 나누어 보기">카테고리별</button><button type="button" data-arrange="chrono" title="카테고리 구분 없이 하나의 목록">발매순 통합</button></div>
        <div class="seg" role="group" aria-label="정렬"><button type="button" data-sort="new">최신순</button><button type="button" data-sort="old">오래된순</button></div>
        <div class="seg" role="group" aria-label="표시 방식"><button type="button" data-view="grid" aria-label="커버 보기">{grid}커버</button><button type="button" data-view="list" aria-label="목록 보기">{lst}목록</button></div>
      </div>
      <span class="count disco-count" id="disco-count" aria-live="polite"></span>
    </div>
  </div>

  <div id="disco"><div id="disco-out"><noscript><h2>{esc(labels.get('studio', 'Albums'))}</h2><ol>{nos}</ol><p>자바스크립트를 켜면 전체 카테고리·검색·보기 전환을 사용할 수 있습니다.</p></noscript></div></div>
</div>
</main>
{M.footer_html(R)}
</body>
</html>
''')


def songs_index(artist='spitz', R='../../'):
    """통합 Songs 색인 (<artist>/songs/index.html) — 모든 고유 곡을 대표 수록 위치(home URL#track-NN)로 직접 연결."""
    A = AP.use(artist)
    b = _load_artist_bundle(A)
    works_by_id = {w['id']: w for w in b['disco']['works']}
    singles_by_id = {s['id']: s for s in b['singles']}
    videos_by_slug = {v['slug']: v for v in b['videos']}
    live_idx = LV.song_index(b['live']) if b['live'] else {}

    # Load official video presence map via SongVideoCatalog (song-centric, public-safe keep/replace only)
    import video_catalog as VC
    import research_render as RES
    vc_cat = VC.load_catalog(A.id, {sg['id']: sg for sg in b['songs']}) if A.data('videos').exists() else None
    res_store = RES.ResearchStore(A.id)

    rows = []
    for idx, sg in enumerate(sorted(b['songs'], key=lambda x: (x.get('firstDate') or '9999', x['title'])), 1):
        h = sg.get('home') or {}
        home_href, home_label, slug_k = '', '', ''
        if h.get('type') == 'single' and h.get('single') in singles_by_id:
            s_obj = singles_by_id[h['single']]
            slug_k = h['single']
            home_href = '%s%s/singles/%s/index.html#%s' % (R, A.page_dir, h['single'], h.get('anchor', ''))
            home_label = '%s (Single)' % s_obj['title']
        elif h.get('type') == 'video' and h.get('video') in videos_by_slug:
            v_obj = videos_by_slug[h['video']]
            slug_k = h['video']
            home_href = '%s%s/videos/%s/index.html#%s' % (R, A.page_dir, h['video'], h.get('anchor', ''))
            home_label = '%s (Video)' % v_obj['title']
        elif h.get('release') in works_by_id:
            w_obj = works_by_id[h['release']]
            slug_k = h['release']
            home_href = '%s%s#%s' % (R, w_obj['page'], h.get('anchor', ''))
            home_label = w_obj['title']
        has_mv = bool(vc_cat and vc_cat.has_any_video(song_id=sg['id'], slug=slug_k, anchor=h.get('anchor', '')))
        has_live = sg['id'] in live_idx
        res_m = res_store.song_by_site_id.get(sg['id']) if res_store.enabled else None
        has_res = bool(res_m)
        song_detail_href = ('%s/index.html' % res_m['song_slug']) if res_m else ''
        app_n = len(sg.get('appearances', [])) + len(sg.get('singles', []))
        if app_n == 0 and h.get('type') == 'video':
            app_n = len(live_idx.get(sg['id'], []))
        badges = []
        if has_res:
            badges.append('<span class="badge">연구</span>')
        if has_mv:
            badges.append('<span class="badge">영상</span>')
        if has_live:
            badges.append('<span class="badge badge--line">Live</span>')
        yr = (sg.get('firstDate') or '')[:4]
        if res_store.enabled and not yr:
            if res_m:
                sg_res = res_store.get_song_by_slug(res_m['song_slug'])
                yr = ((sg_res or {}).get('first_release') or {}).get('date', '')[:4]
            if not yr:
                all_dts = [a.get('date') for a in sg.get('appearances', []) if a.get('date')] + [x.get('date') for x in sg.get('singles', []) if x.get('date')]
                yr = min(all_dts)[:4] if all_dts else ''
        search_txt = '%s %s %s' % (sg['title'], home_label, yr)
        title_href = song_detail_href or home_href
        title_cell = ('<a href="%s" lang="ja"><b>%s</b></a>' % (attr(title_href), esc(sg['title']))) if title_href else ('<b lang="ja">%s</b>' % esc(sg['title']))
        work_cell = ('<a href="%s" lang="ja">%s</a>' % (attr(home_href), esc(home_label))) if home_href else esc(home_label)
        res_attr = (' data-res="%d"' % (1 if has_res else 0)) if res_store.enabled else ''
        rows.append(
            '<tr data-search="%s" data-mv="%d" data-live="%d"%s>'
            '<td class="num muted" data-l="#">%d</td>'
            '<td data-l="곡명">%s</td>'
            '<td data-l="대표 수록">%s</td>'
            '<td class="num" data-l="최초 연도">%s</td>'
            '<td class="r num" data-l="수록">%d</td>'
            '<td class="r" data-l="기록">%s</td></tr>'
            % (attr(search_txt), 1 if has_mv else 0, 1 if has_live else 0, res_attr, idx, title_cell, work_cell, esc(yr or '—'), app_n, ' '.join(badges) or '—')
        )

    songs_lead = (
        f'고유 수록곡 {len(rows)}곡 색인. 곡명을 누르면 전용 곡 연구 페이지(해설·녹음·출처)로, 대표 수록을 누르면 음반·싱글의 해당 트랙 앵커로 바로 이동합니다.'
        if res_store.enabled else
        f'고유 수록곡 {len(rows)}곡 색인. 곡명을 누르면 대표 수록 위치(Home)의 해당 트랙 앵커로 바로 이동합니다.'
    )
    res_btn = '\n        <button type="button" data-song-filter="res" aria-pressed="false">연구 해설 있음</button>' if res_store.enabled else ''

    return M.mark_ja(f'''<!DOCTYPE html>
<html lang="ko" data-root="{R}" data-page-type="songs"{A.html_attr()}>
<head>
{head(R, artist=A)}
<title>{esc(A.name)} — Songs ({len(rows)}곡) | SPHILATZ MUSIC ARCHIVE</title>
<meta name="description" content="{attr(A.label_ko() + ' 전체 고유 수록곡 색인 — 곡명 검색 및 대표 수록 음반 트랙 앵커 바로가기.')}">
</head>
<body>
{M.header(R, A.id, 'songs')}
<main id="main" class="wrap archive-shell archive-shell--compact">
{_rail_html(R, A, b, 'songs', compact=True)}
<div class="archive-main">
  <header class="page-head--inline">
    <nav class="breadcrumb" aria-label="현재 위치"><a href="{R}index.html">홈</a><span class="sep">/</span><a href="../index.html"{A.lang_attr()}>{esc(A.name)}</a><span class="sep">/</span><span aria-current="page">Songs</span></nav>
    <h1>Songs</h1>
    <p class="lead-sm">{songs_lead}</p>
  </header>

  <div class="disco-bar--inline">
    <div class="disco-controls">
      <input class="field" id="songs-q" type="search" placeholder="곡명 · 수록 음반 · 연도 검색" aria-label="곡명, 수록 음반, 연도 검색" autocomplete="off">
      <div class="seg" role="group" aria-label="곡 필터">
        <button type="button" data-song-filter="all" aria-pressed="true">전체</button>{res_btn}
        <button type="button" data-song-filter="mv" aria-pressed="false">공식 영상 있음</button>
        {('<button type="button" data-song-filter="live" aria-pressed="false">라이브 수록</button>' if b['videos'] else '')}
      </div>
      <span class="count disco-count" id="songs-count" aria-live="polite">표시 {len(rows)} / {len(rows)}곡</span>
    </div>
  </div>

  <div class="table-wrap">
    <table class="data-table stack" id="songs-table">
      <thead><tr><th>#</th><th>곡명</th><th>대표 수록 (Home)</th><th>연도</th><th class="r">수록</th><th class="r">기록</th></tr></thead>
      <tbody>{''.join(rows)}</tbody>
    </table>
  </div>
</div>
</main>
{M.footer_html(R)}
</body>
</html>
''')


def members_index(artist='spitz', R='../../'):
    """Members 목록 (<artist>/members/index.html) — 밴드 전용."""
    A = AP.use(artist)
    b = _load_artist_bundle(A)
    persons = _load_persons()
    cred_idx = _member_credits_index(A, b, persons)

    cards = []
    for ms in sorted(b['memberships'], key=lambda x: x.get('order', 99)):
        p = persons.get(ms['personId'])
        if not p:
            continue
        pn = p['primaryName']
        roles = ' · '.join(ms.get('roles', []))
        period = ' / '.join('%s–%s' % (pr['start']['display'], pr['end']['display'] if pr.get('end') else '현재') for pr in ms.get('periods', []))
        ccount = len(cred_idx.get(p['id'], {}).get('tracks', {}))
        foot_r = ('크레딧 %d곡 →' % ccount) if ccount else '상세 보기 →'
        cards.append(
            '<a class="member-card" href="%s/index.html">'
            '<div class="member-monogram" lang="ja" aria-hidden="true">%s</div>'
            '<div class="m-role">%s</div>'
            '<div class="m-name" lang="%s">%s</div>'
            '<div class="m-sub">%s · %s</div>'
            '<p style="font-size:var(--fs-sm);color:var(--text-2);margin:0">%s</p>'
            '<div class="m-foot"><span class="num">%s</span><span>%s</span></div>'
            '</a>'
            % (p['id'], esc(p.get('monogram') or pn['native'][:1]), esc(roles), attr(pn.get('lang', 'ja')),
               esc(pn['native']), esc(pn.get('ko', '')), esc(pn.get('en', '')), esc(p.get('summary', '')), esc(period), esc(foot_r))
        )

    return M.mark_ja(f'''<!DOCTYPE html>
<html lang="ko" data-root="{R}" data-page-type="members"{A.html_attr()}>
<head>
{head(R, artist=A)}
<title>{esc(A.name)} — Members | SPHILATZ MUSIC ARCHIVE</title>
<meta name="description" content="{attr(A.label_ko() + ' 멤버 구성 및 크레딧 집계.')}">
</head>
<body>
{M.header(R, A.id, 'members')}
<main id="main" class="wrap archive-shell archive-shell--compact">
{_rail_html(R, A, b, 'members', compact=True)}
<div class="archive-main">
  <header class="page-head--inline">
    <nav class="breadcrumb" aria-label="현재 위치"><a href="{R}index.html">홈</a><span class="sep">/</span><a href="../index.html"{A.lang_attr()}>{esc(A.name)}</a><span class="sep">/</span><span aria-current="page">Members</span></nav>
    <h1>Members</h1>
    <p class="lead-sm">{esc(A.name)} 구성원 프로필 및 확인된 크레딧 기록입니다.</p>
  </header>
  <div class="member-grid">{''.join(cards)}</div>
</div>
</main>
{M.footer_html(R)}
</body>
</html>
''')


def member_detail(artist, person_id, R='../../../'):
    """Member 상세 (<artist>/members/<slug>/index.html) — 전체 폭 읽기 셸 + 크레딧 자동 집계."""
    A = AP.use(artist)
    b = _load_artist_bundle(A)
    persons = _load_persons()
    p = persons[person_id]
    ms = next(m for m in b['memberships'] if m['personId'] == person_id)
    pn = p['primaryName']
    cred = _member_credits_index(A, b, persons).get(person_id, {'lyrics': [], 'music': [], 'arrangement': [], 'tracks': {}})

    info_rows = [
        ('원어명', '<span lang="%s">%s</span>%s' % (attr(pn.get('lang', 'ja')), esc(pn['native']), (' (%s)' % esc(pn['reading'])) if pn.get('reading') else '')),
        ('한국어 / 영문', '%s · %s' % (esc(pn.get('ko', '')), esc(pn.get('en', '')))),
        ('담당 파트', esc(' · '.join(ms.get('roles', [])))),
        ('활동 기간', '<span class="num">%s</span>' % esc(' / '.join('%s–%s' % (pr['start']['display'], pr['end']['display'] if pr.get('end') else '현재') for pr in ms.get('periods', [])))),
    ]
    if p.get('nameVariants'):
        info_rows.append(('표기 변형', ', '.join('<span lang="%s">%s</span> (%s)' % (attr(v.get('lang', 'ja')), esc(v['name']), esc(v.get('note', v.get('kind', '')))) for v in p['nameVariants'])))
    info_html = ''.join('<tr><th scope="row">%s</th><td>%s</td></tr>' % (esc(k), v) for k, v in info_rows)

    credits_sec = ''
    tracks_list = sorted(cred['tracks'].values(), key=lambda x: (x['year'] or '9999', x['title']))
    if tracks_list:
        role_ko = {'lyrics': '작사', 'music': '작곡', 'arrangement': '편곡'}
        crows = ''.join(
            '<tr><td data-l="곡명"><a href="%s%s" lang="ja"><b>%s</b></a></td><td data-l="수록 음반" lang="ja">%s</td><td class="num" data-l="연도">%s</td><td data-l="참여">%s</td></tr>'
            % (R, attr(t['href']), esc(t['title']), esc(t['work']), esc(t['year'] or '—'), esc(' · '.join(role_ko.get(r, r) for r in t['roles'])))
            for t in tracks_list
        )
        credits_sec = (
            '<section class="section wrap" id="works-credits" aria-labelledby="h-credits">'
            '<div class="section-head"><h2 id="h-credits">Works &amp; Credits</h2>'
            '<span class="meta">확인된 참여 곡 %d곡 (작사 %d · 작곡 %d · 편곡 %d)</span></div>'
            '<div class="table-wrap"><table class="data-table stack"><thead><tr><th>곡명</th><th>대표 수록 음반</th><th>연도</th><th>참여 역할</th></tr></thead>'
            '<tbody>%s</tbody></table></div></section>'
            % (len(tracks_list), len(cred['lyrics']), len(cred['music']), len(cred['arrangement']), crows)
        )

    return M.mark_ja(f'''<!DOCTYPE html>
<html lang="ko" data-root="{R}" data-page-type="member-detail"{A.html_attr()}>
<head>
{head(R, artist=A)}
<title>{esc(pn['native'])} | {esc(A.name)} | SPHILATZ MUSIC ARCHIVE</title>
<meta name="description" content="{attr(pn['native'] + ' — ' + A.label_ko() + ' 멤버 프로필 및 참여 크레딧.')}">
</head>
<body>
{M.header(R, A.id, 'members')}
{M.artist_subnav(R, A, 'members')}
<main id="main">
<section class="page-head wrap">
  <nav class="breadcrumb" aria-label="현재 위치"><a href="{R}index.html">홈</a><span class="sep">/</span><a href="../../index.html"{A.lang_attr()}>{esc(A.name)}</a><span class="sep">/</span><a href="../index.html">Members</a><span class="sep">/</span><span aria-current="page" lang="{attr(pn.get('lang', 'ja'))}">{esc(pn['native'])}</span></nav>
  <h1 lang="{attr(pn.get('lang', 'ja'))}">{esc(pn['native'])}</h1>
  <p class="lead-sm">{esc(p.get('summary', ''))}</p>
</section>
<section class="section wrap" id="profile" aria-labelledby="h-profile">
  <div class="section-head"><h2 id="h-profile">Profile &amp; Membership</h2></div>
  <table class="info-table"><caption class="sr-only">멤버 기본 정보</caption>{info_html}</table>
</section>
{credits_sec}
</main>
{M.footer_html(R)}
</body>
</html>
''')


def live_index(artist='spitz', R='../../'):
    """Live & Tour 허브 (<artist>/live/index.html) — 라이브·영상 데이터가 존재하는 아티스트만 생성."""
    A = AP.use(artist)
    b = _load_artist_bundle(A)
    lv = b['live']
    sub_map = {s['id']: s['labelKo'] for s in lv.get('subtypes', [])}
    cards = []
    for v in sorted(b['videos'], key=lambda x: x.get('date') or x.get('sortDate') or '9999', reverse=True):
        cov = ('<img src="%s" alt="%s 영상물 표지" loading="lazy" decoding="async" width="480" height="480">' % (
            attr(A.cover_url(R, v['cover'])), attr(v['title']))) if v.get('cover') else ('<span lang="ja">%s</span>' % esc(v['title']))
        cls = 'cover is-contain' if v.get('cover') else 'cover is-empty'
        cards.append(
            '<a class="work-card" href="../videos/%s/index.html" data-album="%s">'
            '<div class="%s">%s</div>'
            '<div class="type">%s</div>'
            '<div class="title" lang="ja">%s</div>'
            '<div class="date">%s</div></a>'
            % (v['slug'], attr(A.theme_key(v['slug'])), cls, cov, esc(sub_map.get(v['subtype'], v['subtype'])), esc(v['title']), esc((v.get('date') or v.get('dateNote') or '').replace('-', '.')))
        )

    concerts = [c for c in lv.get('concerts', []) if c['id'] != 'c-unknown' and c.get('date')]
    con_rows = ''.join(
        '<tr><td class="num" data-l="공연일">%s</td><td data-l="투어 / 공연명" lang="ja">%s</td><td data-l="공연장" lang="ja">%s</td></tr>'
        % (esc(c['date'].replace('-', '.')), esc(c.get('event') or c.get('tour') or '—'), esc(c.get('venue') or '—'))
        for c in sorted(concerts, key=lambda x: x['date'], reverse=True)
    )
    con_sec = (
        '<section aria-labelledby="h-concerts"><div class="section-head"><h2 id="h-concerts">수록 공연 기록</h2><span class="meta">%d건</span></div>'
        '<div class="table-wrap"><table class="data-table stack"><thead><tr><th>공연일</th><th>공연 / 투어</th><th>공연장</th></tr></thead><tbody>%s</tbody></table></div></section>'
        % (len(concerts), con_rows)
    ) if concerts else ''

    return M.mark_ja(f'''<!DOCTYPE html>
<html lang="ko" data-root="{R}" data-page-type="live"{A.html_attr()}>
<head>
{head(R, artist=A)}
<title>{esc(A.name)} — Live &amp; Tour | SPHILATZ MUSIC ARCHIVE</title>
<meta name="description" content="{attr(A.label_ko() + ' 라이브 영상 작품, 공연 기록, LIVE CD 허브.')}">
</head>
<body>
{M.header(R, A.id, 'live')}
<main id="main" class="wrap archive-shell archive-shell--compact">
{_rail_html(R, A, b, 'live', compact=True)}
<div class="archive-main">
  <header class="page-head--inline">
    <nav class="breadcrumb" aria-label="현재 위치"><a href="{R}index.html">홈</a><span class="sep">/</span><a href="../index.html"{A.lang_attr()}>{esc(A.name)}</a><span class="sep">/</span><span aria-current="page">Live &amp; Tour</span></nav>
    <h1>Live &amp; Tour</h1>
    <p class="lead-sm">영상 작품 {len(b['videos'])}종과 확인된 공연 기록 {len(concerts)}건을 모아 탐색합니다.</p>
  </header>
  <section aria-labelledby="h-vid-works">
    <div class="section-head"><h2 id="h-vid-works">영상 작품 (DVD / Blu-ray / Film)</h2><span class="meta">{len(b['videos'])}종</span></div>
    <div class="work-grid">{''.join(cards)}</div>
  </section>
  {con_sec}
</div>
</main>
{M.footer_html(R)}
</body>
</html>
''')


def timeline_index(artist='spitz', R='../../'):
    """Timeline (<artist>/timeline/index.html) — 결성/데뷔 + 발매/싱글/영상 자동 병합 연대표."""
    A = AP.use(artist)
    b = _load_artist_bundle(A)
    events = []
    if A.formed:
        events.append((A.formed + '-00-00', A.formed, 'milestone', '이정표', '%s 결성' % A.name, '밴드 결성 연도 (연도 기준)', ''))
    if A.major_debut:
        events.append((A.major_debut, A.major_debut.replace('-', '.'), 'milestone', '이정표', '%s 메이저 데뷔' % A.name, '메이저 데뷔일', ''))
    for w in b['albums']:
        dt = w.get('date') or ''
        events.append((dt, dt.replace('-', '.'), 'album', w.get('type', 'Album'), w['title'], w.get('titleKo') if w.get('titleKoStatus') in ('legacy', 'confirmed') else '', R + w['page']))
    for s in b['singles']:
        dt = s.get('date') or ''
        events.append((dt, dt.replace('-', '.'), 'single', 'Single %02d' % s['no'], s['title'], s.get('format', ''), '%s%s/singles/%s/index.html' % (R, A.page_dir, s['id'])))
    for v in b['videos']:
        dt = v.get('date') or v.get('sortDate') or ''
        events.append((dt, (v.get('date') or v.get('dateNote') or '').replace('-', '.'), 'video', 'Live & Video', v['title'], '', '%s%s/videos/%s/index.html' % (R, A.page_dir, v['slug'])))

    events.sort(key=lambda x: x[0], reverse=True)
    items = []
    for sk, disp, cat, badge, title, note, href in events:
        t_html = ('<a href="%s" lang="ja">%s</a>' % (attr(href), esc(title))) if href else esc(title)
        items.append(
            '<li class="timeline-item" data-cat="%s">'
            '<div class="timeline-date"><span>%s</span><span class="tag-pill tag-pill--neutral">%s</span></div>'
            '<h3>%s</h3>%s</li>'
            % (cat, esc(disp or '날짜 미표기'), esc(badge), t_html, ('<p>%s</p>' % esc(note)) if note else '')
        )

    return M.mark_ja(f'''<!DOCTYPE html>
<html lang="ko" data-root="{R}" data-page-type="timeline"{A.html_attr()}>
<head>
{head(R, artist=A)}
<title>{esc(A.name)} — Timeline | SPHILATZ MUSIC ARCHIVE</title>
<meta name="description" content="{attr(A.label_ko() + ' 활동 및 발매 통합 연대표.')}">
</head>
<body>
{M.header(R, A.id, 'timeline')}
<main id="main" class="wrap archive-shell archive-shell--compact">
{_rail_html(R, A, b, 'timeline', compact=True)}
<div class="archive-main">
  <header class="page-head--inline">
    <nav class="breadcrumb" aria-label="현재 위치"><a href="{R}index.html">홈</a><span class="sep">/</span><a href="../index.html"{A.lang_attr()}>{esc(A.name)}</a><span class="sep">/</span><span aria-current="page">Timeline</span></nav>
    <h1>Timeline</h1>
    <p class="lead-sm">결성·데뷔 이정표와 등록된 음반·싱글·영상 발매 기록({len(events)}건)을 시간순으로 모았습니다.</p>
  </header>
  <div class="disco-bar--inline">
    <div class="disco-controls">
      <div class="seg" id="timeline-cats" role="group" aria-label="연대표 분류">
        <button type="button" data-tl-cat="all" aria-pressed="true">전체</button>
        <button type="button" data-tl-cat="milestone" aria-pressed="false">이정표</button>
        <button type="button" data-tl-cat="album" aria-pressed="false">음반</button>
        {('<button type="button" data-tl-cat="single" aria-pressed="false">싱글</button>' if b['singles'] else '')}
        {('<button type="button" data-tl-cat="video" aria-pressed="false">영상</button>' if b['videos'] else '')}
      </div>
      <span class="count disco-count" id="timeline-count" aria-live="polite">표시 {len(events)} / {len(events)}건</span>
    </div>
  </div>
  <ol class="timeline-list" id="timeline-list">{''.join(items)}</ol>
</div>
</main>
{M.footer_html(R)}
</body>
</html>
''')


def references_index(artist='spitz', R='../../'):
    """References (<artist>/references/index.html) — 공개 출처 통합 허브 (비공개 로컬 경로·미허용 전사 제외)."""
    A = AP.use(artist)
    b = _load_artist_bundle(A)
    seen, entries = set(), []

    def add_ref(title, pub='', date='', kind='', url='', note=''):
        title, pub, date, kind, url, note = (x or '' for x in (title, pub, date, kind, url, note))
        if not title:
            return
        # 안전 필터: 로컬 파일 경로나 비공개 내부 문구가 섞인 출처는 제외
        if any(bad in (title + ' ' + url + ' ' + note) for bad in ('_private', 'C:\\', 'lyrics_sources', 'MASTER')):
            return
        key = (url.strip() or title.strip())
        if key in seen:
            return
        seen.add(key)
        entries.append({'title': title, 'pub': pub, 'date': date, 'kind': kind, 'url': url, 'note': note})

    # 1) data/content refs (public-safe fields only)
    for f in sorted(A.content_dir.glob('*.json')):
        obj = json.loads(f.read_text(encoding='utf-8'))
        for k, d in (obj.get('refs') or {}).items():
            if isinstance(d, dict) and d.get('title'):
                add_ref(d['title'], d.get('pub', ''), d.get('date', ''), d.get('kind', ''), d.get('url', ''), d.get('note', ''))
    # 2) data/live sources
    if b['live']:
        for s in b['live'].get('sources', []):
            kdisp = LV.kind_label(s.get('kind', ''))
            if s.get('url') or kdisp in ('공식 자료', '음반점·판매처', '음악 매체', '1차 자료(정식 발매 실물 음반·공식 부클릿)'):
                add_ref(s.get('title', ''), s.get('pub', ''), s.get('date', ''), kdisp, s.get('url', ''))
    # 3) official channels from artists.json
    for ch in A.entry.get('officialChannels', []):
        add_ref('%s (YouTube %s)' % (ch['name'], ch.get('role', '공식 채널')), 'YouTube', ch.get('verifiedOn', ''), '공식 채널',
                'https://www.youtube.com/channel/%s' % ch['channelId'])

    lis = []
    for i, e in enumerate(entries, 1):
        t = ('<a href="%s" target="_blank" rel="noopener noreferrer">%s</a>' % (attr(e['url']), esc(e['title']))) if e['url'] else esc(e['title'])
        meta = ' · '.join(x for x in (e['pub'], e['date'], e['kind']) if x)
        lis.append('<li>%s%s</li>' % (t, ('<span class="use">%s</span>' % esc(meta)) if meta else ''))

    return M.mark_ja(f'''<!DOCTYPE html>
<html lang="ko" data-root="{R}" data-page-type="references"{A.html_attr()}>
<head>
{head(R, artist=A)}
<title>{esc(A.name)} — References | SPHILATZ MUSIC ARCHIVE</title>
<meta name="description" content="{attr(A.label_ko() + ' 아카이브 공개 참고문헌 및 공식 출처 목록.')}">
</head>
<body>
{M.header(R, A.id, 'references')}
<main id="main" class="wrap archive-shell archive-shell--compact">
{_rail_html(R, A, b, 'references', compact=True)}
<div class="archive-main">
  <header class="page-head--inline">
    <nav class="breadcrumb" aria-label="현재 위치"><a href="{R}index.html">홈</a><span class="sep">/</span><a href="../index.html"{A.lang_attr()}>{esc(A.name)}</a><span class="sep">/</span><span aria-current="page">References</span></nav>
    <h1>References</h1>
    <p class="lead-sm">{esc(A.name)} 아카이브에서 인용한 공개 참고문헌·공식 사이트·공식 채널 목록({len(entries)}건)입니다.</p>
  </header>
  <div class="disco-bar--inline">
    <div class="disco-controls">
      <input class="field" id="refs-q" type="search" placeholder="출처 제목 · 매체 검색" aria-label="출처 검색" autocomplete="off">
      <span class="count disco-count" id="refs-count" aria-live="polite">표시 {len(entries)} / {len(entries)}건</span>
    </div>
  </div>
  <ol class="refs" id="refs-list">{''.join(lis)}</ol>
</div>
</main>
{M.footer_html(R)}
</body>
</html>
''')


def notfound():
    """404.html — 게시 아티스트별 Overview + Discography 링크 제공."""
    links = ' '.join(
        '<a class="btn" href="/%s">%s 아카이브</a> <a class="btn" href="/%s">%s Discography</a>'
        % (a.href, a.name_html(), a.discography_href, a.name_html()) for a in AP.active()
    )
    return (
        '<!DOCTYPE html>\n<html lang="ko" data-root="/">\n<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n'
        "<script>(function(){var t;try{t=localStorage.getItem('sphilatz-theme')}catch(e){}if(t!=='light'&&t!=='dark')t=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';document.documentElement.setAttribute('data-theme',t)})()</script>\n"
        '<title>페이지를 찾을 수 없습니다 | SPHILATZ MUSIC ARCHIVE</title>\n'
        '<link rel="stylesheet" href="/assets/v5/tokens-base.css"><link rel="stylesheet" href="/assets/v5/themes.css"><link rel="stylesheet" href="/assets/v5/sphilatz.css"><meta name="robots" content="noindex"></head>\n'
        '<body><main id="main" class="wrap" style="padding-block:96px">\n'
        '<p class="eyebrow">404</p><h1 style="font-size:var(--fs-2xl);margin-bottom:12px">페이지를 찾을 수 없습니다</h1>\n'
        '<p class="muted" style="margin-bottom:24px">주소가 바뀌었거나 아직 준비 중인 페이지입니다.</p>\n'
        '<p style="display:flex;flex-wrap:wrap;gap:10px"><a class="btn btn--solid" href="/">메인으로</a> %s</p>\n'
        '</main></body></html>\n' % links
    )


DEMO_LYRICS = [
    [['{朝|あさ}の{光|ひかり}がカーテンを{揺|ゆ}らす', '아사노 히카리가 카아텐오 유라스', '아침 햇살이 커튼을 흔들어'],
     ['まだ名前のない歌を口ずさむ', '마다 나마에노 나이 우타오 쿠치즈사무', '아직 이름 없는 노래를 흥얼거려']],
    [['これは見本の文章で、実際の歌詞ではありません', '코레와 미혼노 분쇼오데 짓사이노 카시데와 아리마센', '이것은 견본 문장이며 실제 가사가 아닙니다'],
     ['長い一行が画面の幅を超えたときにどのように折り返されるかを確かめるための見本の文です',
      '나가이 이치교오가 가멘노 하바오 코에타 토키니 도노 요오니 오리카에사레루카오 타시카메루 타메노 미혼노 분데스',
      '긴 한 줄이 화면 폭을 넘을 때 어떻게 줄바꿈되는지 확인하기 위한 견본 문장입니다']],
]


def components(R='../'):
    data = json.loads((HERE / 'data/spitz-discography.json').read_text(encoding='utf-8'))
    sw = ''.join(f'<li data-album="{w["id"]}"><span class="sw" style="background:var(--al)"></span><span class="sw" style="background:var(--al-bg);outline:1px solid var(--al-line)"></span><span class="sw" style="background:var(--al-ink)"></span><span>{esc(w["title"])}</span><small>{ {"legacy":"","auto":" · 자동","manual":" · 수동 보정"}[w.get("themeSource","legacy")] }</small></li>'
                 for w in data['works'] if w['category'] != 'collection')
    return M.mark_ja(f'''<!DOCTYPE html>
<html lang="ko" data-root="{R}" data-album="kettle" data-artist-theme="spitz" data-demo="components">
<head>
{head(R)}
<title>컴포넌트 시트 | SPHILATZ Hybrid Refined Editorial</title>
<meta name="robots" content="noindex">
<style>.sheet h2{{font-size:var(--fs-xl);margin:var(--sp-7) 0 var(--sp-4)}}.row{{display:flex;flex-wrap:wrap;gap:12px;align-items:center}}
.sw{{display:inline-block;width:22px;height:22px;border-radius:5px;vertical-align:middle;margin-right:4px}}.swatches{{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:8px 16px;font-size:var(--fs-sm)}}
.swatches li{{display:flex;align-items:center;gap:2px;padding:6px 8px;border-radius:8px;background:var(--al-bg)}}.swatches li>span:not(.sw){{margin-left:8px}}.swatches small{{color:var(--muted);margin-left:4px}}
.fonttest td,.fonttest th{{padding:8px 10px;border-bottom:1px solid var(--al-line);text-align:left;vertical-align:top}}.fonttest th{{font-weight:400;color:var(--muted);white-space:nowrap}}</style>
</head>
<body class="is-album-page">
{M.header(R, '')}
<main id="main" class="wrap sheet">
<header class="page-head"><p class="eyebrow">Hybrid Refined Editorial</p><h1>컴포넌트 시트</h1><p class="lead-sm">공통 UI 컴포넌트 견본입니다. 이 페이지의 가사 카드 문장은 견본이며 실제 가사가 아닙니다.</p></header>

<h2>글꼴 체계 — 한국어 맑은 고딕 · 日本語 Meiryo · English &amp; 0123456789 Verdana</h2>
<table class="fonttest" id="fonttest"><tbody>
<tr><th>한국어</th><td data-font-sample="ko">음반 기본 정보와 곡별 해설을 정리했습니다.</td></tr>
<tr><th>일본어</th><td data-font-sample="ja" lang="ja">見知らぬ糸 · ちっちゃな無敵 · 草野正宗 · 桜井和寿</td></tr>
<tr><th>영문·숫자</th><td data-font-sample="en">Studio Album 18 · 2026.11.25 · 47:51 · UPCH-2302</td></tr>
</tbody></table>

<h2>음반 테마 토큰 <small class="muted">Adaptive Color System v2 (대비 4.6:1+ · 다크 배경 휘도 ≤ 0.018)</small></h2>
<ul class="swatches">{sw}</ul>

<h2>가사 카드 v2 <small class="muted">사이트 공통 컴포넌트 · 아래 문장은 견본이며 실제 가사가 아닙니다</small></h2>
<div class="song-body"><!--LYRICS:demo--></div>

<h2>음반 카드</h2>
<div class="grid" id="demo-cards"></div>
</main>
{M.footer_html(R)}
</body>
</html>
''').replace('<!--LYRICS:demo-->', LR.card('demo', '견본 곡', DEMO_LYRICS, ' · 견본 문장', title_lang='ko'))


def biography_index(artist='spitz', R='../../', bio_override=None, preview_mode=False):
    """Biography (<artist>/biography/index.html) — 승인된 원고 또는 격리 비공개 프리뷰 전용."""
    A = AP.use(artist)
    b = _load_artist_bundle(A)
    if bio_override is not None:
        bio = bio_override
    else:
        if not A.module_enabled('biography'):
            raise SystemExit('Biography 모듈이 비활성 또는 미승인 상태입니다: %s' % A.id)
        bio = json.loads(A.data('biography').read_text(encoding='utf-8'))
        ok_bio, reasons = BR.validate_biography_publishable(bio)
        if not ok_bio:
            raise SystemExit('Biography 공개 게이트 차단(%s): %s' % (A.id, ', '.join(reasons)))
    return BR.render_page(
        A, b, bio, R,
        rail_html=_rail_html(R, A, b, 'biography', compact=True),
        head_html=head(R, artist=A),
        header_html=M.header(R, A.id, 'biography'),
        footer_html=M.footer_html(R),
        mark_ja_fn=M.mark_ja,
        preview_mode=preview_mode,
    )


def render_artist_modules(A, out_root):
    """아티스트 1팀의 활성 모듈 페이지 전체를 생성한다 (선택적 모듈 4단계 활성화 규칙 준수)."""
    out = pathlib.Path(out_root)
    generated = []
    mods = A.active_modules()
    if 'overview' in mods:
        p = out / A.page_dir / 'index.html'
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(overview(A.id), encoding='utf-8', newline='\n')
        generated.append(p.relative_to(out).as_posix())
    if 'biography' in mods:
        p = out / A.page_dir / 'biography' / 'index.html'
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(biography_index(A.id), encoding='utf-8', newline='\n')
        generated.append(p.relative_to(out).as_posix())
    if 'discography' in mods:
        p = out / A.page_dir / 'discography' / 'index.html'
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(discography(artist=A.id), encoding='utf-8', newline='\n')
        generated.append(p.relative_to(out).as_posix())
    if 'songs' in mods:
        p = out / A.page_dir / 'songs' / 'index.html'
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(songs_index(A.id), encoding='utf-8', newline='\n')
        generated.append(p.relative_to(out).as_posix())
    if 'members' in mods:
        p = out / A.page_dir / 'members' / 'index.html'
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(members_index(A.id), encoding='utf-8', newline='\n')
        generated.append(p.relative_to(out).as_posix())
        mdata = json.loads(A.data('members').read_text(encoding='utf-8'))
        for ms in mdata.get('memberships', []):
            pid = ms['personId']
            mp = out / A.page_dir / 'members' / pid / 'index.html'
            mp.parent.mkdir(parents=True, exist_ok=True)
            mp.write_text(member_detail(A.id, pid), encoding='utf-8', newline='\n')
            generated.append(mp.relative_to(out).as_posix())
    if 'live' in mods:
        p = out / A.page_dir / 'live' / 'index.html'
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(live_index(A.id), encoding='utf-8', newline='\n')
        generated.append(p.relative_to(out).as_posix())
    if 'timeline' in mods:
        p = out / A.page_dir / 'timeline' / 'index.html'
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(timeline_index(A.id), encoding='utf-8', newline='\n')
        generated.append(p.relative_to(out).as_posix())
    if 'references' in mods:
        p = out / A.page_dir / 'references' / 'index.html'
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(references_index(A.id), encoding='utf-8', newline='\n')
        generated.append(p.relative_to(out).as_posix())
    return generated


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default=str(HERE)); a = ap.parse_args()
    out = pathlib.Path(a.out)
    for rel, fn in (('index.html', home), ('design/components.html', components), ('404.html', notfound)):
        f = out / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(fn(), encoding='utf-8', newline='\n')
        print('생성', rel)
    for A in AP.active():
        for rel in render_artist_modules(A, out):
            print('생성', rel)
