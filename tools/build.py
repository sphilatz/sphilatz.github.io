#!/usr/bin/env python3
"""SPHILATZ 데이터·테마 빌드 (STEP AG-04 — Adaptive Color System v2 + 단일 사이트 통합 검색 인덱스)

data/<artist>-discography.json  →  assets/data/<artist>-discography.js
                                 →  assets/v5/themes.css (Tier 2 아티스트 + Tier 3 음반 3계층 색 토큰, WCAG 대비 자동 보정)
                                 →  assets/data/artists.js (게시 아티스트 공개 메타)
                                 →  assets/data/search-index.js (전역 검색 인덱스 — 공개 제목/곡명/실제 상세 URL+앵커만, 가사·전사 0바이트)

사용:  python3 tools/build.py
표준 라이브러리만 사용한다.
"""
import colorsys, json, pathlib, sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

ROOT = pathlib.Path(__file__).resolve().parent.parent
LIGHT_TEXT, DARK_TEXT = '#141417', '#F2F2F5'
LIGHT_BASE, LIGHT_SURF = '#FFFFFF', '#F6F6F8'
DARK_BASE, DARK_SURF = '#0B0B0E', '#141418'
PAGE_BG_LIGHT, PAGE_BG_DARK = '#F6F4F7', '#111013'


def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hexc(c):
    return '#%02X%02X%02X' % tuple(max(0, min(255, round(x))) for x in c)


def mix(a, b, t):
    """a → b 방향으로 t(0~1)만큼 섞기 (sRGB)"""
    a, b = rgb(a), rgb(b)
    return hexc(tuple(a[i] + (b[i] - a[i]) * t for i in range(3)))


def lum(h):
    def f(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb(h)
    return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)


def contrast(a, b):
    A, B = lum(a), lum(b)
    return (max(A, B) + .05) / (min(A, B) + .05)


def reach(color, toward, against, target=4.6):
    against = [against] if isinstance(against, str) else against
    for i in range(0, 101, 2):
        c = mix(color, toward, i / 100)
        if min(contrast(c, x) for x in against) >= target:
            return c
    return toward


def reach_hue_preserving(color, dark_mode, against, target=4.7):
    """AG-03 R2 색조 보존 대비 보정 — 원색의 색상(Hue)을 유지하면서 명도(L)를 조정해 목표 대비 확보."""
    r, g, b = [c / 255.0 for c in rgb(color)]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    if dark_mode and s > 0.70:
        s = 0.70
    cur_hex = hexc(tuple(x * 255 for x in colorsys.hls_to_rgb(h, l, s)))
    if min(contrast(cur_hex, bg) for bg in against) >= target:
        return cur_hex
    step = 0.015 if dark_mode else -0.015
    cur_l = l
    for _ in range(85):
        cur_l = max(0.04, min(0.94, cur_l + step))
        cur_s = s * (0.86 if (dark_mode and cur_l > 0.72) else 1.0)
        cand = hexc(tuple(x * 255 for x in colorsys.hls_to_rgb(h, cur_l, cur_s)))
        if min(contrast(cand, bg) for bg in against) >= target:
            return cand
    return reach(color, '#FFFFFF' if dark_mode else '#000000', against, target)


def artist_tokens(theme):
    """Tier 2 Artist Adaptive Tokens (AG-03 R2 Hybrid Refined Editorial)"""
    a, s = theme['accent'], theme['soft']
    l_tint = mix(LIGHT_BASE, s, 0.52)
    l_ink = reach_hue_preserving(a, False, [LIGHT_BASE, LIGHT_SURF, l_tint], target=5.0)
    l_line = mix('#E5E5EA', a, 0.22)
    l_on = max(['#FFFFFF', '#141417'], key=lambda c: contrast(c, a))
    l_fill = a if contrast(l_on, a) >= 4.7 else reach_hue_preserving(a, l_on == '#141417', [l_on], target=4.7)

    d_tint = mix(DARK_SURF, a, 0.14)
    d_ink = reach_hue_preserving(a, True, [DARK_BASE, DARK_SURF, d_tint], target=5.2)
    d_line = mix('#26262E', d_ink, 0.25)
    d_on = '#0B0B0E' if contrast('#0B0B0E', d_ink) >= 4.7 else '#FFFFFF'
    d_glow = mix(DARK_BASE, a, 0.26)
    return (
        {'accent': a, 'soft': s, 'tint': l_tint, 'ink': l_ink, 'line': l_line, 'on': l_on, 'fill': l_fill, 'glow': s},
        {'tint': d_tint, 'ink': d_ink, 'line': d_line, 'on': d_on, 'fill': d_ink, 'glow': d_glow},
    )


def tokens(theme):
    """Tier 3 Album Adaptive Tokens (AG-03 R2 v2 — Dark bg luminance <= 0.018, surface <= 0.028)"""
    a, s = theme['accent'], theme['soft']
    _, _, s_s = colorsys.rgb_to_hls(*(c / 255.0 for c in rgb(s)))
    l_bg = mix(LIGHT_BASE, s, 0.14 if s_s > 0.55 else 0.22)
    l_surface = LIGHT_BASE
    l_tint = mix(LIGHT_BASE, s, 0.44)
    l_ink = reach_hue_preserving(a, False, [LIGHT_BASE, l_bg, LIGHT_SURF, l_tint, PAGE_BG_LIGHT], target=4.7)
    l_line = mix(l_bg, a, 0.16)

    acc_lum = lum(a)
    dark_t_bg = min(0.16, 0.06 + 0.08 * (1.0 - min(acc_lum / 0.55, 1.0)))
    dark_t_surf = min(0.15, 0.06 + 0.07 * (1.0 - min(acc_lum / 0.55, 1.0)))
    d_bg = mix(DARK_BASE, a, dark_t_bg)
    while lum(d_bg) > 0.018 and dark_t_bg > 0.02:
        dark_t_bg -= 0.015
        d_bg = mix(DARK_BASE, a, dark_t_bg)
    d_surface = mix(DARK_SURF, a, dark_t_surf)
    while lum(d_surface) > 0.028 and dark_t_surf > 0.02:
        dark_t_surf -= 0.015
        d_surface = mix(DARK_SURF, a, dark_t_surf)
    d_tint = mix(DARK_SURF, a, min(0.22, dark_t_surf + 0.06))
    d_ink = reach_hue_preserving(a, True, [DARK_BASE, d_bg, d_surface, d_tint, PAGE_BG_DARK], target=4.7)
    d_line = mix(d_surface, d_ink, 0.24)
    d_glow = mix(DARK_BASE, a, 0.34)

    on = max([theme.get('on', '#FFFFFF'), '#FFFFFF', '#141417'], key=lambda c: contrast(c, a))
    fill = a if contrast(on, a) >= 4.6 else reach_hue_preserving(a, on == '#141417', [on], target=4.7)

    L = {'bg': l_bg, 'surface': l_surface, 'tint': l_tint, 'ink': l_ink, 'line': l_line, 'glow': s}
    D = {'bg': d_bg, 'surface': d_surface, 'tint': d_tint, 'ink': d_ink, 'line': d_line, 'glow': d_glow}
    return L, D, on, fill


def main():
    report = []
    sys.path.insert(0, str(ROOT / 'tools'))
    import artist_profile as AP
    css_t2, css_t3, srcs, keys = [], [], [], {}
    active_list = AP.active()
    active = {a.id: a for a in active_list}

    # Tier 2 Artist Adaptive CSS
    for A in active_list:
        L2, D2 = artist_tokens(A.theme)
        css_t2.append(
            f'[data-artist-theme="{A.id}"]{{--at-accent:{L2["accent"]};--at-soft:{L2["soft"]};--at-tint:{L2["tint"]};'
            f'--at-ink:{L2["ink"]};--at-line:{L2["line"]};--at-on:{L2["on"]};--at-fill:{L2["fill"]};--at-glow:{L2["glow"]};'
            f'--al-ink:{L2["ink"]};--al-line:{L2["line"]};--al-tint:{L2["tint"]};--al-on:{L2["on"]};--al-fill:{L2["fill"]}}}'
        )
        css_t2.append(
            f':root[data-theme="dark"] [data-artist-theme="{A.id}"],:root[data-theme="dark"][data-artist-theme="{A.id}"]'
            f'{{--at-tint:{D2["tint"]};--at-ink:{D2["ink"]};--at-line:{D2["line"]};--at-on:{D2["on"]};--at-fill:{D2["fill"]};'
            f'--at-glow:{D2["glow"]};--al-ink:{D2["ink"]};--al-line:{D2["line"]};--al-tint:{D2["tint"]};--al-on:{D2["on"]};--al-fill:{D2["fill"]}}}'
        )

    found = {p.stem.replace('-discography', ''): p for p in (ROOT / 'data').glob('*-discography.json')}
    for x in sorted(set(found) - set(active)):
        print('건너뜀(publishStatus가 published가 아님):', found[x].name)

    search_artists = []
    search_works = []
    search_songs = []
    search_biography = []
    artist_stats_map = {}

    for artist in [x for x in active if x in found]:
        src = found[artist]
        A = AP.use(active[artist])
        srcs.append(src.name)
        data = json.loads(src.read_text(encoding='utf-8'))
        sp = ROOT / 'data/singles' / (artist + '.json')
        singles_list = []
        if sp.exists():
            singles_list = json.loads(sp.read_text(encoding='utf-8'))['singles']
            for s in singles_list:
                w_item = {
                    'id': s['id'], 'category': 'singles', 'seq': s['no'], 'type': 'Single', 'title': s['title'], 'date': s['date'],
                    'cover': s['cover'], 'coverLarge': s.get('coverLarge'), 'coverFit': 'contain', 'format': s['format'], 'digitalOnly': s['digitalOnly'],
                    'catalog': s.get('catalog'), 'tracks': [t['title'] for t in s['tracks']], 'theme': s['theme'],
                    'page': '%s/singles/%s/index.html' % (A.page_dir, s['id']), 'pageStatus': 'v5', 'officialList': True
                }
                if s.get('seqLabel'):
                    w_item['seqLabel'] = s['seqLabel']
                data['works'].append(w_item)
        have = {w['id'] for w in data['works']}
        if len(have) != len(data['works']):
            raise SystemExit('작품 ID 중복(%s): 음반·싱글 ID가 겹친다' % artist)
        if (ROOT / 'data/live' / (artist + '.json')).exists():
            import live_render
            for w in live_render.works(live_render.load(artist)):
                if w['id'] in have:
                    raise SystemExit('작품 ID 충돌: ' + w['id'])
                data['works'].append(w)
        so = ROOT / 'data/songs' / (artist + '.json')
        songs_list = []
        if so.exists():
            so_data = json.loads(so.read_text(encoding='utf-8'))
            cnt = so_data['counts']
            data['songCount'], data['trackItems'] = cnt['songs'], cnt['appearances'] + cnt['singleTracks']
            songs_list = so_data.get('songs', [])

        enabled_cats = {c['id'] for c in data['categories'] if c.get('enabled')}
        works_by_id = {w['id']: w for w in data['works']}
        singles_by_id = {s['id']: s for s in singles_list}

        for w in data['works']:
            k = A.theme_key(w['id'])
            if k in keys:
                raise SystemExit('테마 키 충돌: %s (%s ↔ %s)' % (k, keys[k], artist))
            keys[k] = artist
            if not A.legacy:
                w['themeKey'] = k
            L, D, on, fill = tokens(w['theme'])
            css_t3.append(
                f'[data-album="{k}"]{{--al:{w["theme"]["accent"]};--al-soft:{w["theme"]["soft"]};--al-on:{on};--al-fill:{fill};'
                f'--al-bg:{L["bg"]};--al-surface:{L["surface"]};--al-tint:{L["tint"]};--al-ink:{L["ink"]};--al-line:{L["line"]};--al-glow:{L["glow"]}}}'
            )
            css_t3.append(
                f':root[data-theme="dark"] [data-album="{k}"],:root[data-theme="dark"][data-album="{k}"]'
                f'{{--al-bg:{D["bg"]};--al-surface:{D["surface"]};--al-tint:{D["tint"]};--al-ink:{D["ink"]};--al-line:{D["line"]};--al-glow:{D["glow"]}}}'
            )
            report.append((
                k,
                round(contrast(L['ink'], L['bg']), 2),
                round(contrast(LIGHT_TEXT, L['bg']), 2),
                round(contrast(D['ink'], D['bg']), 2),
                round(contrast(DARK_TEXT, D['bg']), 2),
                round(contrast(on, fill), 2),
                round(lum(D['bg']), 4),
            ))
            if w['category'] in enabled_cats and w.get('pageStatus') == 'v5' and w.get('page'):
                search_works.append({
                    'a': artist,
                    'an': A.name,
                    'id': w['id'],
                    't': w['title'],
                    'ko': w.get('titleKo') if w.get('titleKoStatus') in ('legacy', 'confirmed') else '',
                    'y': (w.get('date') or '')[:4],
                    'tp': w.get('type') or '',
                    'p': w['page'],
                })

        # Public songs search index (strictly metadata + direct home detail page URL + anchor, ZERO lyrics!)
        for sg in songs_list:
            h = sg.get('home') or {}
            home_page = ''
            home_work = ''
            if h.get('type') == 'single' and h.get('single') in singles_by_id:
                s_obj = singles_by_id[h['single']]
                home_page = '%s/singles/%s/index.html' % (A.page_dir, h['single'])
                home_work = s_obj['title']
            elif h.get('type') == 'video' and h.get('video') in works_by_id:
                w_obj = works_by_id[h['video']]
                if w_obj.get('pageStatus') == 'v5' and w_obj.get('page'):
                    home_page = w_obj['page']
                home_work = w_obj['title']
            elif h.get('release') in works_by_id:
                w_obj = works_by_id[h['release']]
                if w_obj.get('pageStatus') == 'v5' and w_obj.get('page'):
                    home_page = w_obj['page']
                home_work = w_obj['title']
            anchor = h.get('anchor') or ''
            href = (home_page + ('#' + anchor if anchor else '')) if home_page else (A.discography_href)
            search_songs.append({
                'a': artist,
                'an': A.name,
                't': sg['title'],
                'w': home_work,
                'y': (sg.get('firstDate') or '')[:4],
                'h': href,
                'anc': anchor,
            })

        vis_works = [w for w in data['works'] if w['category'] in enabled_cats]
        artist_stats_map[artist] = {
            'totalWorks': len(vis_works),
            'albums': sum(1 for w in vis_works if w['category'] not in ('singles', 'live-video')),
            'studioAlbums': sum(1 for w in vis_works if w['category'] == 'studio'),
            'singles': sum(1 for w in vis_works if w['category'] == 'singles'),
            'videos': sum(1 for w in vis_works if w['category'] == 'live-video'),
            'songs': data.get('songCount', 0),
        }
        search_artists.append({
            'id': A.id,
            'name': A.name,
            'nameKo': A.name_ko,
            'nameEn': A.name_en,
            'href': A.href,
            'disco': A.discography_href,
            'works': len(vis_works),
            'songs': data.get('songCount', 0),
        })

        # Biography search entries (ONLY if strictly approved & site_public; title + section titles + URLs only, ZERO body text)
        if A.module_enabled('biography') and A.data('biography').exists():
            try:
                bio_d = json.loads(A.data('biography').read_text(encoding='utf-8'))
                import biography_render as BR
                ok_bio, _ = BR.validate_biography_publishable(bio_d)
                if ok_bio:
                    b_base = '%s/biography/index.html' % A.page_dir
                    search_biography.append({
                        'a': artist,
                        'an': A.name,
                        't': bio_d.get('title') or 'Biography',
                        'p': b_base,
                    })
                    for ch in bio_d.get('chapters', []):
                        search_biography.append({
                            'a': artist,
                            'an': A.name,
                            't': ch.get('title', ''),
                            'part': ch.get('part', ''),
                            'p': '%s#%s' % (b_base, ch.get('id', '')),
                        })
            except Exception:
                pass

        js = (
            '/* 자동 생성: tools/build.py ← data/%s. 원본 JSON을 수정한 뒤 다시 생성한다. */\n'
            'window.SPHILATZ_DATA=window.SPHILATZ_DATA||{};\n'
            'window.SPHILATZ_DATA[%s]=%s;\n'
        ) % (src.name, json.dumps(artist), json.dumps(data, ensure_ascii=False, separators=(',', ':')))
        (ROOT / f'assets/data/{artist}-discography.js').write_text(js, encoding='utf-8', newline='\n')

    # Write themes.css (Tier 2 Artist + Tier 3 Album)
    themes_text = '\n'.join(
        [f'/* 자동 생성: tools/build.py (Adaptive Color System v2) ← {", ".join(srcs)}. 직접 수정하지 말 것. */',
         '/* === TIER 2: Artist Adaptive Themes === */'] + css_t2 +
        ['/* === TIER 3: Album Adaptive Themes === */'] + css_t3
    ) + '\n'
    (ROOT / 'assets/v5/themes.css').write_text(themes_text, encoding='utf-8', newline='\n')

    # Write artists.js (published artists public metadata only)
    A_reg = json.loads((ROOT / 'data/artists.json').read_text(encoding='utf-8'))
    pub = []
    for a in A_reg['artists']:
        obj = AP.Artist(a)
        if not obj.is_published:
            continue
        item = {k: v for k, v in a.items() if k not in ('excludedChannels', 'nameKoStatus', 'officialChannels', 'site', 'modules')}
        item['officialChannels'] = [{k: c[k] for k in ('channelId', 'handle', 'name', 'kind') if k in c} for c in a.get('officialChannels', [])]
        item['activeModules'] = obj.active_modules()
        item['discographyHref'] = obj.discography_href
        item['stats'] = artist_stats_map.get(obj.id, {})
        pub.append(item)
    (ROOT / 'assets/data/artists.js').write_text(
        '/* 자동 생성: tools/build.py ← data/artists.json. publishStatus=="published" 아티스트만 공개 출력한다. */\n'
        'window.SPHILATZ_DATA = window.SPHILATZ_DATA || {};\n'
        'window.SPHILATZ_DATA.artists = %s;\n'
        'window.SPHILATZ_DATA.videoTypes = %s;\n'
        % (json.dumps(pub, ensure_ascii=False, indent=1), json.dumps(A_reg['videoTypes'], ensure_ascii=False)),
        encoding='utf-8', newline='\n'
    )

    # Write global public search index (assets/data/search-index.js)
    search_payload = {'artists': search_artists, 'works': search_works, 'songs': search_songs}
    if search_biography:
        search_payload['biography'] = search_biography
    (ROOT / 'assets/data/search-index.js').write_text(
        '/* 자동 생성: tools/build.py — 전역 공개 검색 인덱스(아티스트·작품·곡명·상세 URL만 포함, 가사·전사 미포함) */\n'
        'window.SPHILATZ_SEARCH = %s;\n' % json.dumps(search_payload, ensure_ascii=False, separators=(',', ':')),
        encoding='utf-8', newline='\n'
    )

    max_dark_lum = max((r[6] for r in report), default=0.0)
    min_cr = min((min(r[1:6]) for r in report), default=99.0)
    print('id | L-ink/bg | L-text/bg | D-ink/bg | D-text/bg | on/fill | D-lum')
    for r in report[:10]:
        print(*r)
    print(f'... 총 {len(report)}개 테마 키 검증 · 최저 대비 {min_cr:.2f}:1 · 최대 다크 배경 휘도 {max_dark_lum:.4f} (상한 0.018)')
    if min_cr < 4.5 or max_dark_lum > 0.018:
        for r in report:
            if min(r[1:6]) < 4.5 or r[6] > 0.018:
                print('FAIL:', *r)
        sys.exit(1)


if __name__ == '__main__':
    main()
