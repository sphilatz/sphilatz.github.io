#!/usr/bin/env python3
"""SPHILATZ 데이터·테마 빌드 (선택 도구, 표준 라이브러리만 사용)

data/<artist>-discography.json  →  assets/data/<artist>-discography.js
                                 →  assets/v5/themes.css (음반별 색 토큰, WCAG 대비 자동 보정)

사용:  python3 tools/build.py
출력 파일은 저장소에 커밋한다. GitHub Pages에는 빌드 과정이 필요 없다.
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LIGHT_TEXT, DARK_TEXT = '#1C1A1E', '#F1EDF3'
LIGHT_BASE, DARK_BASE, DARK_SURF = '#FFFFFF', '#0E0C10', '#18151B'
PAGE_BG_LIGHT, PAGE_BG_DARK = '#F6F4F7', '#111013'   # 디스코그래피 목록 바탕(--bg). 카드의 강조 글자는 이 바탕 위에 놓인다 (v5.6)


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
    """color를 toward 쪽으로 조금씩 옮겨 against(색 하나 또는 여러 개) 모두에 대비 target 이상이 되는 첫 색"""
    against = [against] if isinstance(against, str) else against
    for i in range(0, 101, 2):
        c = mix(color, toward, i / 100)
        if min(contrast(c, x) for x in against) >= target:
            return c
    return toward


def tokens(theme):
    a, s = theme['accent'], theme['soft']
    L = {'bg': mix(LIGHT_BASE, s, .42), 'surface': mix(LIGHT_BASE, s, .18)}
    L['ink'] = reach(a, '#000000', [L['bg'], L['surface'], PAGE_BG_LIGHT])   # v5.4: 가사 카드 바탕(surface)에서도 · v5.6: 목록 바탕에서도 대비 확보
    L['line'] = mix(L['bg'], a, .22)
    D = {'bg': mix(DARK_BASE, a, .24), 'surface': mix(DARK_SURF, a, .2)}
    D['ink'] = reach(a, '#FFFFFF', [D['bg'], D['surface'], PAGE_BG_DARK])
    D['line'] = mix(D['bg'], a, .45)
    on = max([theme.get('on', '#FFFFFF'), '#FFFFFF', '#1C1A1E'], key=lambda c: contrast(c, a))
    # 강조색을 면으로 쓸 때(재킷 없는 타일 등)의 색: on 글자 대비 4.6 미만이면 반대 방향으로 보정
    fill = a if contrast(on, a) >= 4.6 else reach(a, '#000000' if on == '#FFFFFF' else '#FFFFFF', on)
    return L, D, on, fill


def main():
    report = []
    for src in sorted((ROOT / 'data').glob('*-discography.json')):
        artist = src.stem.replace('-discography', '')
        data = json.loads(src.read_text(encoding='utf-8'))
        # v5.6: 싱글(data/singles/<artist>.json)을 Singles 카테고리 작품으로 합친다 — 원본은 싱글 데이터 한 곳
        sp = ROOT / 'data/singles' / (artist + '.json')
        if sp.exists():
            for s in json.loads(sp.read_text(encoding='utf-8'))['singles']:
                data['works'].append({'id': s['id'], 'category': 'singles', 'seq': s['no'], 'type': 'Single', 'title': s['title'], 'date': s['date'],
                                      'cover': s['cover'], 'coverLarge': s.get('coverLarge'), 'coverFit': 'contain', 'format': s['format'], 'digitalOnly': s['digitalOnly'],
                                      'catalog': s.get('catalog'), 'tracks': [t['title'] for t in s['tracks']], 'theme': s['theme'],
                                      'page': 'spitz/singles/%s/index.html' % s['id'], 'pageStatus': 'v5', 'officialList': True})
        # v6.0: 라이브·영상 작품(data/live/<artist>.json)을 Live & Video 카테고리 작품으로 합친다 — 원본은 라이브 데이터 한 곳
        if (ROOT / 'data/live' / (artist + '.json')).exists():
            sys.path.insert(0, str(ROOT / 'tools'))
            import live_render
            have = {w['id'] for w in data['works']}
            for w in live_render.works(live_render.load(artist)):
                if w['id'] in have:
                    raise SystemExit('작품 ID 충돌: ' + w['id'])
                data['works'].append(w)
        so = ROOT / 'data/songs' / (artist + '.json')
        if so.exists():
            cnt = json.loads(so.read_text(encoding='utf-8'))['counts']
            data['songCount'], data['trackItems'] = cnt['songs'], cnt['appearances'] + cnt['singleTracks']
        css = [f'/* 자동 생성: tools/build.py ← {src.name}. 직접 수정하지 말 것. */']
        for w in data['works']:
            L, D, on, fill = tokens(w['theme'])
            k = w['id']
            css.append(f'[data-album="{k}"]{{--al:{w["theme"]["accent"]};--al-soft:{w["theme"]["soft"]};--al-on:{on};--al-fill:{fill};'
                       f'--al-bg:{L["bg"]};--al-surface:{L["surface"]};--al-ink:{L["ink"]};--al-line:{L["line"]}}}')
            css.append(f':root[data-theme="dark"] [data-album="{k}"],:root[data-theme="dark"][data-album="{k}"]'
                       f'{{--al-bg:{D["bg"]};--al-surface:{D["surface"]};--al-ink:{D["ink"]};--al-line:{D["line"]}}}')
            report.append((k, round(contrast(L['ink'], L['bg']), 2), round(contrast(LIGHT_TEXT, L['bg']), 2),
                           round(contrast(D['ink'], D['bg']), 2), round(contrast(DARK_TEXT, D['bg']), 2),
                           round(contrast(on, fill), 2)))
        (ROOT / 'assets/v5/themes.css').write_text('\n'.join(css) + '\n', encoding='utf-8')
        js = ('/* 자동 생성: tools/build.py ← data/%s. 원본 JSON을 수정한 뒤 다시 생성한다. */\n'
              'window.SPHILATZ_DATA=window.SPHILATZ_DATA||{};\n'
              'window.SPHILATZ_DATA[%s]=%s;\n') % (src.name, json.dumps(artist), json.dumps(data, ensure_ascii=False, separators=(',', ':')))
        (ROOT / f'assets/data/{artist}-discography.js').write_text(js, encoding='utf-8')
    # 아티스트 공통 데이터(이름·공식 채널) → assets/data/artists.js  (v5.3)
    A = json.loads((ROOT / 'data/artists.json').read_text(encoding='utf-8'))
    pub = [dict({k: v for k, v in a.items() if k not in ('excludedChannels', 'nameKoStatus', 'officialChannels')},
                officialChannels=[{k: c[k] for k in ('channelId', 'handle', 'name', 'kind') if k in c} for c in a.get('officialChannels', [])]) for a in A['artists']]
    (ROOT / 'assets/data/artists.js').write_text(
        '/* 자동 생성: tools/build.py ← data/artists.json. visible:false 항목은 화면에 표시하지 않지만 데이터는 보존한다. */\n'
        'window.SPHILATZ_DATA = window.SPHILATZ_DATA || {};\nwindow.SPHILATZ_DATA.artists = %s;\nwindow.SPHILATZ_DATA.videoTypes = %s;\n'
        % (json.dumps(pub, ensure_ascii=False, indent=1), json.dumps(A['videoTypes'], ensure_ascii=False)), encoding='utf-8')
    print('id | 강조글자/배경(라이트) | 본문/배경(라이트) | 강조글자/배경(다크) | 본문/배경(다크) | on/강조면(fill)')
    for r in report:
        flag = '' if min(r[1:6]) >= 4.5 else '  ← 확인 필요'
        print(*r, flag)
    if any(min(r[1:6]) < 4.5 for r in report):
        sys.exit(1)


if __name__ == '__main__':
    main()
