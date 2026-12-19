#!/usr/bin/env python3
"""공통(플랫폼) 시험 — AG-04 단일 사이트 + 안 A(Overview/Discography) + Hybrid Refined Editorial

어느 아티스트에도 묶이지 않는 사이트 규칙을 등록부(data/artists.json)의 정식 게시(published/active) 아티스트 전체에 대해 검사한다.
숫자 기대값은 모두 데이터에서 계산한다(아티스트별 숫자는 tools/test_artist_<id>.py가 맡는다).

사용:  python3 tools/test_common.py [--chrome /path/to/chrome] [--static-only]
빌드된 패키지 폴더(dist/site) 안에서 실행한다. file:// 로 연다. 실패가 있으면 종료 코드 1.
"""
import asyncio, html as H, importlib.util, json, pathlib, re, sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
U = lambda p: (ROOT / p).as_uri()
results = []


def ok(name, cond, detail=''):
    results.append(('PASS' if cond else 'FAIL', name, detail if not cond or detail else ''))
    return cond


REG = json.loads((ROOT / 'data/artists.json').read_text(encoding='utf-8'))
ACTIVE = [a for a in REG['artists'] if a.get('publishStatus', 'published' if a.get('status') == 'active' else 'planned') == 'published' and a.get('status') == 'active']
LEGACY = {a['id'] for a in ACTIVE if (a.get('site') or {}).get('layout') == 'legacy-v6'}
HREF = {a['id']: a.get('href') or '%s/index.html' % a['id'] for a in ACTIVE}
DISCO_HREF = {a['id']: (a.get('routes') or {}).get('discography') or '%s/discography/index.html' % a['id'] for a in ACTIVE}


def disco_js(aid):
    t = (ROOT / 'assets/data' / (aid + '-discography.js')).read_text(encoding='utf-8')
    return json.loads(re.search(r'window\.SPHILATZ_DATA\[[^\]]+\]=(\{.*\});\s*$', t, re.S).group(1))


def lum(c):
    c = c.lstrip('#')
    def f(v):
        v /= 255
        return v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4
    r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    return .2126 * f(r) + .7152 * f(g) + .0722 * f(b)


def cr(a, b):
    x, y = lum(a), lum(b)
    return (max(x, y) + .05) / (min(x, y) + .05)


def static():
    # 1. 등록부 ↔ 파일 (안 A: Overview + Discography + 선택적 모듈)
    ok('등록부 스키마 v2.0', REG.get('schemaVersion') == '2.0.0', str(REG.get('schemaVersion')))
    D = {}
    for a in ACTIVE:
        aid = a['id']
        has = all((ROOT / p).exists() for p in ('data/%s-discography.json' % aid, 'assets/data/%s-discography.js' % aid, HREF[aid], DISCO_HREF[aid]))
        ok('등록부: %s 데이터·목록 스크립트·Overview·Discography 페이지 있음' % aid, has)
        if has:
            D[aid] = disco_js(aid)
    ok('등록부: published/active 아티스트 1팀 이상', len(ACTIVE) >= 1, str(len(ACTIVE)))
    # 2. 테마 키 — Tier 2(아티스트) + Tier 3(음반) 전체 검사
    css = (ROOT / 'assets/v5/themes.css').read_text(encoding='utf-8')
    t2_light = re.findall(r'^\[data-artist-theme="([^"]+)"\]\{([^}]*)\}', css, re.M)
    t2_dark = {k: v for k, v in re.findall(r'^:root\[data-theme="dark"\] \[data-artist-theme="([^"]+)"\],[^{]*\{([^}]*)\}', css, re.M)}
    ok('Tier 2 아티스트 테마: 모든 active 아티스트 라이트·다크 규칙 존재',
       all(a['id'] in dict(t2_light) and a['id'] in t2_dark for a in ACTIVE), str([k for k, _ in t2_light]))
    light = re.findall(r'^\[data-album="([^"]+)"\]\{([^}]*)\}', css, re.M)
    dark = {k: v for k, v in re.findall(r'^:root\[data-theme="dark"\] \[data-album="([^"]+)"\],[^{]*\{([^}]*)\}', css, re.M)}
    keys = [k for k, _ in light]
    dup = sorted({k for k in keys if keys.count(k) > 1})
    ok('테마 키 중복 없음(라이트 규칙 %d개)' % len(keys), not dup, ', '.join(dup[:10]))
    ok('다크 규칙 수 = 라이트 규칙 수', len(dark) == len(keys), '%d / %d' % (len(dark), len(keys)))
    want, wrong_ns = {}, []
    for aid, d in D.items():
        for w in d['works']:
            k = w.get('themeKey') or w['id']
            want[k] = aid
            if aid not in LEGACY and k != '%s--%s' % (aid, w['id']):
                wrong_ns.append(k)
    miss = sorted(set(want) - set(keys))
    ok('모든 작품에 테마 규칙 있음(작품 %d)' % len(want), not miss, ', '.join(miss[:10]))
    ok('새 아티스트 테마 키 이름공간(<artist>--<id>)', not wrong_ns, ', '.join(wrong_ns[:10]))
    ok('테마 규칙 수 = 작품 수(남는 규칙 없음)', len(set(keys)) == len(want), '%d / %d' % (len(set(keys)), len(want)))
    # 3. 대비 & 다크 배경 휘도 상한(<= 0.018) — themes.css 값을 독립 재계산
    var = lambda body, n: (re.search(r'--%s:(#[0-9A-Fa-f]{6})' % n, body) or [None, None])[1]
    worst = (99, '')
    max_dlum = (0.0, '')
    for k, body in light:
        db = dark.get(k, '')
        dbg = var(db, 'al-bg')
        if dbg and lum(dbg) > max_dlum[0]:
            max_dlum = (lum(dbg), k)
        pairs = [(var(body, 'al-ink'), var(body, 'al-bg')), ('#1C1A1E', var(body, 'al-bg')), (var(db, 'al-ink'), dbg), ('#F1EDF3', dbg),
                 (var(body, 'al-on'), var(body, 'al-fill'))]
        for x, y in pairs:
            if x and y and cr(x, y) < worst[0]:
                worst = (cr(x, y), k)
    ok('테마 대비 4.5:1 이상(라이트·다크·강조면, 내부 기준 4.6:1)', worst[0] >= 4.5, '최저 %.2f (%s)' % worst)
    ok('Adaptive Color v2 다크 배경 휘도 상한(<= 0.018)', max_dlum[0] <= 0.018, '최대 %.4f (%s)' % max_dlum)
    # 4. 페이지 — 존재·아티스트 속성·데이터 스크립트·재킷 경로
    for aid, d in D.items():
        pages = [w['page'] for w in d['works'] if w.get('pageStatus') == 'v5' and w.get('page')]
        missing = [p for p in pages if not (ROOT / p).exists()]
        ok('%s: 상세 페이지 %d개 모두 있음' % (aid, len(pages)), not missing, ', '.join(missing[:5]))
        bad_attr, bad_js, cross, bad_key = [], [], [], []
        for f in sorted((ROOT / aid).rglob('index.html')):
            t = f.read_text(encoding='utf-8')
            tag = re.search(r'<html[^>]*>', t).group(0)
            da = re.search(r'data-artist="([^"]*)"', tag)
            if (aid in LEGACY and da) or (aid not in LEGACY and (not da or da.group(1) != aid)):
                bad_attr.append(f.relative_to(ROOT).as_posix())
            if 'assets/data/%s-discography.js' % aid not in t:
                bad_js.append(f.relative_to(ROOT).as_posix())
            for src in re.findall(r'assets/covers/([^/"]+)/', t):
                if src != aid:
                    cross.append('%s → %s' % (f.relative_to(ROOT).as_posix(), src))
            al = re.search(r'data-album="([^"]+)"', tag)
            if al and al.group(1) not in keys:
                bad_key.append(f.relative_to(ROOT).as_posix())
        ok('%s: <html data-artist> 규칙(호환 모드는 없음, 새 아티스트는 ID)' % aid, not bad_attr, ', '.join(bad_attr[:5]))
        ok('%s: 페이지가 자기 디스코그래피 데이터를 싣음' % aid, not bad_js, ', '.join(bad_js[:5]))
        ok('%s: 다른 아티스트 재킷 경로를 쓰지 않음' % aid, not cross, ', '.join(cross[:5]))
        ok('%s: 페이지 테마 키가 themes.css에 있음' % aid, not bad_key, ', '.join(bad_key[:5]))
    # 5. 공통 헤더 — 모든 페이지의 메뉴 = 홈 + active 아티스트
    want_nav = ['index.html'] + [HREF[a['id']] for a in ACTIVE]
    bad_nav, n = [], 0
    for f in sorted(ROOT.rglob('*.html')):
        rel = f.relative_to(ROOT).as_posix()
        if rel.startswith(('tools/', 'docs/', '_private/')) or rel == '404.html':
            continue
        t = f.read_text(encoding='utf-8')
        m = re.search(r'<nav class="site-nav[^"]*"[^>]*>(.*?)</nav>', t, re.S)
        if not m:
            continue
        n += 1
        R = re.search(r'data-root="([^"]*)"', t).group(1)
        got = [h[len(R):] if h.startswith(R) else h for h in re.findall(r'<a[^>]+href="([^"]+)"', m.group(1))]
        if got != want_nav:
            bad_nav.append(rel)
    ok('공통 헤더 메뉴 = 홈 + active 아티스트(%d개 페이지)' % n, not bad_nav and n > 0, ', '.join(bad_nav[:5]))
    nf = (ROOT / '404.html').read_text(encoding='utf-8')
    ok('404: active 아티스트 Overview·Discography 링크',
       all(('href="/%s"' % HREF[a['id']] in nf and 'href="/%s"' % DISCO_HREF[a['id']] in nf) for a in ACTIVE))
    home = (ROOT / 'index.html').read_text(encoding='utf-8')
    nos = re.search(r'<noscript>(.*?)</noscript>', home, re.S)
    nos_hrefs = re.findall(r'href="([^"]+)"', nos.group(1)) if nos else []
    ok('메인: 스크립트 없는 아티스트 목록 = active 아티스트',
       bool(nos) and all(HREF[a['id']] in nos_hrefs for a in ACTIVE))
    # 6. 로컬 링크·이미지
    broken, total = [], 0
    for f in sorted(ROOT.rglob('*.html')):
        rel = f.relative_to(ROOT).as_posix()
        if rel.startswith(('tools/', 'docs/', '_private/')) or rel == '404.html':
            continue
        t = f.read_text(encoding='utf-8')
        for u in re.findall(r'(?:href|src)="([^"]+)"', t):
            u = H.unescape(u)
            if re.match(r'(https?:|mailto:|#|data:|javascript:)', u):
                continue
            total += 1
            p = (f.parent / u.split('#')[0].split('?')[0]).resolve()
            if not p.exists():
                broken.append('%s → %s' % (rel, u))
    ok('로컬 링크·이미지 %d개 모두 있음' % total, not broken, ', '.join(broken[:5]))
    return D, keys


async def browser(D):
    from playwright.async_api import async_playwright
    exe = sys.argv[sys.argv.index('--chrome') + 1] if '--chrome' in sys.argv else None
    async with async_playwright() as p:
        b = await p.chromium.launch(**({'executable_path': exe} if exe else {}))
        pg = await b.new_page(viewport={'width': 1280, 'height': 900})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        # 메인 아티스트 목록 (Modern Editorial 2열 카드)
        await pg.goto(U('index.html')); await pg.wait_for_timeout(200)
        vis = [a for a in REG['artists'] if a.get('visible')]
        cards_home = await pg.eval_on_selector_all('#artists .artist-plate', 'e=>e.map(x=>[x.dataset.artistTheme, [...x.querySelectorAll(".plate-actions a")].map(a=>a.getAttribute("href"))])')
        ok('메인: 아티스트 카드 = visible 아티스트(%d)' % len(vis), len(cards_home) == len(vis), str(len(cards_home)))
        ok('메인: 모든 공개 아티스트 카드에 Overview·Discography 진입 링크',
           len(cards_home) == len(vis) and all(len(c[1]) >= 2 for c in cards_home), str(cards_home))
        for a in ACTIVE:
            aid = a['id']
            d = D.get(aid)
            if not d:
                continue
            # Overview 페이지 확인
            await pg.goto(U(HREF[aid])); await pg.wait_for_timeout(200)
            ov_ok = await pg.evaluate("()=>!!document.querySelector('.archive-shell') && !!document.querySelector('.artist-rail')")
            ok('%s Overview: Refined Archive 2열 셸 렌더링' % aid, ov_ok)
            # Discography 페이지 확인
            cats = {c['id'] for c in d['categories'] if c['enabled']}
            visw = [w for w in d['works'] if w['category'] in cats]
            await pg.goto(U(DISCO_HREF[aid])); await pg.wait_for_timeout(300)
            st = await pg.evaluate('window.SPHILATZ_STATS && window.SPHILATZ_STATS()')
            ok('%s 디스코그래피: 집계 함수가 자기 데이터를 씀' % aid, bool(st) and st['works'] + st['singles'] + st['videos'] == len(visw),
               '%s / %d' % (st and st['works'] + st['singles'] + st['videos'], len(visw)))
            cards = await pg.eval_on_selector_all('#disco-out article.card', 'e=>e.map(x=>[x.dataset.album,(x.querySelector(".cover img")||{}).getAttribute?x.querySelector(".cover img").getAttribute("src"):null])')
            ok('%s 디스코그래피: 카드 %d장 = 표시 작품' % (aid, len(cards)), len(cards) == len(visw), '%d / %d' % (len(cards), len(visw)))
            ids = {x['id'] for x in d['works']}
            ns = [c[0] for c in cards if (c[0] not in ids) if aid in LEGACY] if aid in LEGACY else [c[0] for c in cards if not c[0].startswith(aid + '--')]
            ok('%s 디스코그래피: 카드 테마 키 이름공간' % aid, not ns, ', '.join(ns[:5]))
            badsrc = [c[1] for c in cards if c[1] and '/assets/covers/%s/' % aid not in ('/' + c[1].replace('../', ''))]
            ok('%s 디스코그래피: 카드 재킷 경로 = assets/covers/%s/' % (aid, aid), not badsrc, ', '.join(badsrc[:3]))
            cur = await pg.eval_on_selector_all('.site-nav a[aria-current="page"]', 'e=>e.map(x=>x.getAttribute("href"))')
            ok('%s 디스코그래피: 헤더 현재 위치' % aid, len(cur) == 1 and cur[0].endswith(HREF[aid]), str(cur))
            img = await pg.evaluate('''async()=>{const im=document.querySelector('#disco-out article.card .cover img');if(!im)return null;im.loading='eager';try{await im.decode()}catch(e){};return im.naturalWidth}''')
            ok('%s 디스코그래피: 첫 카드 재킷 이미지 로드' % aid, img is None or img > 0, str(img))
            # 음반 상세 1개: 테마·이전/다음·다크 모드
            w = next((x for x in sorted(d['works'], key=lambda x: (x['category'] != 'studio', x.get('seq') or 0)) if x.get('pageStatus') == 'v5' and x['category'] != 'live-video'), None)
            if w:
                await pg.goto(U(w['page'])); await pg.wait_for_timeout(200)
                accent = await pg.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--al').trim()")
                ok('%s 상세(%s): 음반 테마 적용(--al = 데이터)' % (aid, w['id']), accent.upper() == w['theme']['accent'].upper(), '%s / %s' % (accent, w['theme']['accent']))
                pager = await pg.eval_on_selector('[data-pager]', 'e=>e.querySelectorAll("a,.end").length')
                ok('%s 상세: 이전·다음 칸 2개' % aid, pager == 2, str(pager))
                bg1 = await pg.evaluate("getComputedStyle(document.body).backgroundColor")
                await pg.click('[data-theme-toggle]'); await pg.wait_for_timeout(150)
                bg2 = await pg.evaluate("getComputedStyle(document.body).backgroundColor")
                ok('%s 상세: 다크/라이트 전환' % aid, bg1 != bg2, '%s → %s' % (bg1, bg2))
                await pg.click('[data-theme-toggle]'); await pg.wait_for_timeout(100)
        ok('방문한 페이지 스크립트 오류 없음', not errs, ' | '.join(errs[:3]))
        await b.close()


def main():
    D, keys = static()
    if '--static-only' in sys.argv:
        results.append(('SKIP', '브라우저 시험(--static-only 지정)', '정적 검사만 실행'))
    elif importlib.util.find_spec('playwright') is None:
        results.append(('SKIP', '브라우저 시험(Playwright 없음)', "No module named 'playwright'"))
    else:
        try:
            asyncio.run(browser(D))
        except ImportError as e:
            results.append(('SKIP', '브라우저 시험(Playwright 없음)', str(e)))
    w = max(len(r[1]) for r in results)
    for r in results:
        print(f'{r[0]:4}  {r[1]:<{w}}  {r[2]}')
    f = sum(r[0] == 'FAIL' for r in results)
    print(f'\n총 {len(results)}건 · 통과 {sum(r[0]=="PASS" for r in results)} · 실패 {f} · 건너뜀 {sum(r[0]=="SKIP" for r in results)} · 기록 {sum(r[0]=="INFO" for r in results)}')
    sys.exit(1 if f else 0)


if __name__ == '__main__':
    main()
