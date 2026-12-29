#!/usr/bin/env python3
"""스핏츠 아티스트 시험 (v8.0에서 tools/test_site.py → 이 파일로 분리. 시험 내용은 v6.0.4와 같다)
브라우저 기능 테스트 (선택 도구 — Python Playwright + Chromium 필요)

사용:  python3 tools/test_artist_spitz.py [--chrome /path/to/chrome] [--lyrics-json 결과.json]
       (보통은 python3 tools/test_site.py — 공통 시험 test_common.py와 아티스트별 시험을 차례로 실행한다)
file:// 로 직접 열어 검사한다(별도 서버 불필요). 페이지 사이 저장값 유지 검사 2건만 내장 http 서버(127.0.0.1, 임의 포트)로 연다.
결과를 표 형태로 출력하고 실패 시 종료 코드 1.
"""
import asyncio, os, functools, http.server, importlib.util, json, pathlib, re, sys, threading

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

ROOT = pathlib.Path(__file__).resolve().parent.parent
U = lambda p: (ROOT / p).as_uri()
# 페이지 사이 저장값(localStorage) 유지 검사는 실제 배포(GitHub Pages)와 같은 http 출처에서 한다.
# file:// 에서는 Chromium이 파일마다 다른 렌더러 프로세스를 쓸 수 있어 저장값 전달이 가끔 늦는다(시험 환경 문제).
_srv = None


def _ensure_server():
    global _srv
    if _srv is None:
        _srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT)))
        _srv.RequestHandlerClass.log_message = lambda *a, **k: None
        threading.Thread(target=_srv.serve_forever, daemon=True).start()
    return _srv


H = lambda p: 'http://127.0.0.1:%d/%s' % (_ensure_server().server_address[1], p)
# 기대값은 데이터에서 계산한다 (화면·문서·테스트 숫자 일치)
DATA = json.loads((ROOT / 'data/spitz-discography.json').read_text(encoding='utf-8'))
# v5.6: 싱글은 data/singles/spitz.json 한 곳에 있고 build.py가 Singles 작품으로 합친다 — 시험도 같은 방식으로 합쳐 기대값을 계산
SINGLES = json.loads((ROOT / 'data/singles/spitz.json').read_text(encoding='utf-8'))['singles']
DATA['works'] += [{'id': s['id'], 'category': 'singles', 'seq': s['no'], 'type': 'Single', 'title': s['title'], 'date': s['date'], 'digitalOnly': s['digitalOnly'],
                   'tracks': [t['title'] for t in s['tracks']], 'pageStatus': 'v5', 'page': 'spitz/singles/%s/index.html' % s['id']} for s in SINGLES]
# v6.0: 라이브·영상 작품도 build.py와 같은 함수(live_render.works)로 합친다
sys.path.insert(0, str(ROOT / 'tools'))
import live_render as LVR
LIVE = LVR.load('spitz')
DATA['works'] += LVR.works(LIVE)
SONG_COUNTS = json.loads((ROOT / 'data/songs/spitz.json').read_text(encoding='utf-8'))['counts']
CATS = sorted([c for c in DATA['categories'] if c['enabled']], key=lambda c: c['order'])
VIS = [w for w in DATA['works'] if w['category'] in {c['id'] for c in CATS}]
VIS_W = [w for w in VIS if w['category'] not in ('singles', 'live-video')]
EXP = {'works': len(VIS_W), 'singles': sum(1 for w in VIS if w['category'] == 'singles'), 'videos': sum(1 for w in VIS if w['category'] == 'live-video'),
       'pages': sum(1 for w in VIS if w.get('pageStatus') == 'v5'),
       'songs': SONG_COUNTS['songs'], 'trackItems': SONG_COUNTS['appearances'] + SONG_COUNTS['singleTracks'],
       'editions': sum(len(w.get('editions', [])) for w in VIS_W),
       'tracks': sum(len(w.get('tracks', [])) for w in VIS_W), 'worksWithTracks': sum(1 for w in VIS_W if w.get('tracks')),
       'archived': len(DATA['works']) - len(VIS)}
EXP_CHIPS = ['All%d' % len(VIS)] + ['%s%d' % (c['label'], sum(w['category'] == c['id'] for w in VIS)) for c in CATS]
RELEASES = {f.stem: json.loads(f.read_text(encoding='utf-8')) for f in sorted((ROOT / 'data/releases/spitz').glob('*.json'))}
REL_PAGES = ['spitz/albums/%s/index.html' % r for r in RELEASES]
SINGLE_PAGES = ['spitz/singles/%s/index.html' % s['id'] for s in SINGLES]
SINGLE_SAMPLE = ['spitz/singles/%s/index.html' % i for i in ('single-01', 'single-19', 'single-39', 'single-44', 'single-48')]
FONT_REPORT = []
STUDIO = [w['id'] for w in sorted([w for w in DATA['works'] if w['category'] == 'studio'], key=lambda w: w['date'])]
ALBUM_PAGES = ['spitz/albums/%s/index.html' % sl for sl in STUDIO]
VIDEO_PAGES = ['spitz/videos/%s/index.html' % v['slug'] for v in LIVE['videos']]
VIDEO_SAMPLE = ['spitz/videos/%s/index.html' % i for i in ('hourou-hayabusa', 'yokohama-sunset-2013', 'thirty30fifty50', 'soratovideo-complete', 'go-go-scandinavia-8', 'festivarena-2014', 'samenai-2016')]
PAGES = ['index.html', 'spitz/index.html', 'spitz/discography/index.html'] + ALBUM_PAGES + REL_PAGES + SINGLE_SAMPLE + VIDEO_SAMPLE + ['design/components.html']
CFG = (ROOT / 'assets/data/site-config.js').read_text(encoding='utf-8')
RESEARCH = 'allowPrivate: true' in CFG          # 연구용 빌드인지(기대 결과가 다르다)
AUDIT = json.loads((ROOT / 'data/videos/spitz.json').read_text(encoding='utf-8'))['videos']
ARTISTS = json.loads((ROOT / 'data/artists.json').read_text(encoding='utf-8'))
VTYPES = ARTISTS['videoTypes']
SPZ = next(a for a in ARTISTS['artists'] if a['id'] == 'spitz')
ALLOWED_CH = {c['channelId'] for c in SPZ.get('officialChannels', []) if c.get('kind') in SPZ['channelPolicy']['allowedKinds']}
SHOWN = [v for v in AUDIT if v['action'] in ('keep', 'replace') and v.get('channelId') in ALLOWED_CH and v.get('type') in VTYPES]
KEEP = {v['id'] for v in SHOWN}
CONTENT = {f.stem: json.loads(f.read_text(encoding='utf-8')) for f in (ROOT / 'data/content').glob('*.json')}
# 가사 카드(v5.4): 연구용 빌드는 data/lyrics 의 가사가 있는 곡 전부, 공개용 빌드는 data/lyrics-public.json 에 오른 곡만
RUBY = re.compile(r'\{([^{}|]+)\|([^{}|]+)\}')
LYR = {f.stem: json.loads(f.read_text(encoding='utf-8')) for f in (ROOT / 'data/lyrics/spitz').glob('*.json')} if (ROOT / 'data/lyrics/spitz').exists() else {}
PUB_LYR = {(t['slug'], t['track']) for t in json.loads((ROOT / 'data/lyrics-public.json').read_text(encoding='utf-8')).get('tracks', []) if t.get('artist') == 'spitz'}
if (ROOT / 'data/publish-policy.json').exists():
    PUB_LYR |= {(r['slug'], r['itemId']) for r in json.loads((ROOT / 'data/publish-policy.json').read_text(encoding='utf-8')).get('rules', []) if r.get('contentKind') == 'lyrics' and r.get('artist') == 'spitz' and r.get('rightsBasis') and r.get('confirmedOn')}
CRED = {(a['slug'], t['track']): t for a in json.loads((ROOT / 'data/credits/spitz.json').read_text(encoding='utf-8'))['albums'] for t in a['tracks']} if (ROOT / 'data/credits/spitz.json').exists() else {}


def parse_credit_text(t):
    """표시된 크레딧 줄 → {역할: [이름]} (v5.5)"""
    lab = {'작사': 'lyrics', '작곡': 'music', '편곡': 'arrangement', '오케스트레이션': 'orchestration'}
    out = {}
    for part in re.split(r'\s+·\s+', t.strip()):
        m = re.match(r'(작사·작곡|작사|작곡|편곡|오케스트레이션)\s+(.*)$', part.strip())
        if m:
            names = [n.strip() for n in m.group(2).split(' & ') if n.strip()]
            if m.group(1) == '작사·작곡':
                out['lyrics'] = out['music'] = names
            else:
                out[lab[m.group(1)]] = names
    return out


LYR_REPORT = {}      # (slug, track) → 표시 시험 결과 — LYRICS_INTEGRATION_REPORT 용 (tools/test_site.py --lyrics-json 파일)


def expected_cards(slug):
    """이 빌드에서 카드가 있어야 하는 곡 → [[원문(후리가나 제거), 발음, 번역], ...] 연 목록"""
    d = LYR.get(slug)
    out = {}
    if not d:
        return out
    for t in d['tracks']:
        if t['status'] == 'lyrics' and (RESEARCH or (slug, t['track']) in PUB_LYR):
            out[t['track']] = [[[RUBY.sub(r'\1', l[0]), l[1], l[2]] for l in st] for st in t['stanzas']]
    return out


LYR_JS = """()=>[...document.querySelectorAll('section.lyrics[data-lyrics-card]')].filter(c=>c.id!=='lyrics-demo').map(c=>{
  const t=e=>{if(!e)return null;const x=e.cloneNode(true);x.querySelectorAll('rt,rp').forEach(r=>r.remove());return x.textContent};
  return [c.id.replace('lyrics-',''), +c.dataset.lines, [...c.querySelectorAll(':scope .lyrics-body > .stanza')].map(st=>[...st.children].map(l=>
    [l.tagName+'.'+l.className, [...l.children].map(x=>x.className).join(','), t(l.querySelector('.o')), t(l.querySelector('.r')), t(l.querySelector('.k'))]))]})"""
ORDER_JS = """()=>[...document.querySelectorAll('article.song')].map(a=>{const b=a.querySelector('.song-body');
  const kids=[...b.children].map(e=>e.classList.contains('mv-group')||e.classList.contains('mv-item')?'V':e.classList.contains('lyrics')?'L':e.classList.contains('song-story')?'S':(e.classList.contains('versions')||e.classList.contains('rel-row')||e.classList.contains('lyr-compare'))?'R':'C');
  const vt=[...b.querySelectorAll('.mv[data-yt]')].map(m=>m.dataset.type);
  const info=[...b.querySelectorAll('.mv-item')].map(i=>[i.dataset.type,i.querySelector('.mv')?.dataset.yt||'',[...i.querySelectorAll('.mv-info > span')].map(s=>s.textContent)]);
  const badges=[...document.querySelectorAll('.tracklist a[href="#'+a.id+'"] .badge')].map(x=>x.textContent);
  return [a.id,kids.join(''),vt,info,badges,a.querySelector('.song-head .tag')?.textContent||'',b.querySelectorAll('.mv-item:not(:has(.mv[data-yt]))').length,
          b.querySelectorAll('.mv-group').length?b.querySelector('.mv-group').children.length:0, a.querySelector('.song-head .song-credit')?.textContent||'']})"""

results = []


def ok(name, cond, detail=''):
    results.append((('PASS' if cond else 'FAIL'), name, detail))


def eyebrow_exp(w):
    return 'Special Album %d' % w['seq'] if w['category'] == 'special' else w['type']


def page_ids(rel):
    f = ROOT / rel
    return set(re.findall(r'\sid="([^"]+)"', f.read_text(encoding='utf-8'))) if f.exists() else None


async def v56(b, pg):
    """v5.6 — 비정규 음반 13종·싱글 48장·공통 곡 데이터·고해상도 재킷"""
    import hashlib
    INTERNAL = re.compile(r'첨부|사용자 제공|사용자 첨부|보완할 예정|공개 권한 확인 후 게시|개인 열람용|\.txt|sources-v52|v5\.\d|_work56|tools56')
    for rid, r in RELEASES.items():
        w = next(x for x in DATA['works'] if x['id'] == rid)
        page = f'spitz/albums/{rid}/index.html'
        await pg.goto(U(page)); await pg.wait_for_timeout(150)
        html_ = await pg.content()
        hero = await pg.inner_text('.album-hero')
        ok(f'{rid} 표기 {eyebrow_exp(w)} (Studio Album 아님)', eyebrow_exp(w) in hero and 'Studio Album' not in hero, hero.split(chr(10))[0][:60])
        for sid in ('tracks', 'sources'):
            ok(f'{rid} 섹션 #{sid}', await pg.query_selector('#' + sid) is not None)
        n_base = sum(len(d['tracks']) for d in r['discs'])
        n_bonus = sum(len(e.get('bonus', [])) for e in r.get('editions', []))
        got_base = await pg.eval_on_selector_all('#tracks ol.tracklist:not(.tracklist--bonus) > li', 'e=>e.length')
        got_bonus = await pg.eval_on_selector_all('#tracks ol.tracklist--bonus > li', 'e=>e.length')
        ok(f'{rid} 수록곡 {n_base}곡 + 보너스 {n_bonus}곡(보너스는 별도 목록)', got_base == n_base and got_bonus == n_bonus, f'{got_base}+{got_bonus}')
        titles = await pg.eval_on_selector_all('#tracks ol.tracklist:not(.tracklist--bonus) > li .t > span[lang="ja"]', 'e=>e.map(x=>x.textContent)')
        ok(f'{rid} 수록 순서 = 공식 곡순 데이터', titles == [t['title'] for d in r['discs'] for t in d['tracks']], str(titles[:3]))
        hrefs = await pg.eval_on_selector_all('#tracks ol.tracklist a', 'e=>e.map(x=>x.getAttribute("href"))')
        bad = []
        for h in hrefs:
            if h.startswith('#'):
                if not await pg.query_selector(h):
                    bad.append(h)
            else:
                ids = page_ids((pathlib.Path(page).parent / h.split('#')[0]).as_posix())
                if ids is None or (('#' in h) and h.split('#')[1] not in ids):
                    bad.append(h)
        ok(f'{rid} 곡 링크(이 페이지 곡 항목 또는 가사·해설이 있는 원래 수록 위치) 모두 유효', not bad, str(bad[:3]))
        exp_l = 0
        if RESEARCH:
            for t in LYR.get(rid, {}).get('tracks', []):
                if t.get('status') == 'lyrics':
                    exp_l += 1
                elif t.get('status') == 'ref':
                    tgt = next((x for x in LYR.get(t['ref']['file'], {}).get('tracks', []) if x['track'] == t['ref']['track']), None)
                    exp_l += 1 if tgt and tgt.get('status') == 'lyrics' else 0
        got_l = await pg.eval_on_selector_all('section.lyrics', 'e=>e.length')
        ok(f'{rid} 가사 카드 {exp_l}개' + (' [연구본]' if RESEARCH else ' [공개본: 권한 확인 곡만]'), got_l == exp_l, str(got_l))
        if RESEARCH:
            src_cards = await pg.eval_on_selector_all('section.lyrics[data-edition="source"]', 'e=>e.map(x=>[x.id,!!x.querySelector(".lyr-miss"),x.querySelectorAll(".ln .r").length,x.querySelectorAll(".ln").length])')
            ok(f'{rid} 원문 전용 카드: 발음·번역 없는 줄 표시, 빈 칸 없음', all(m and nr < nl for _, m, nr, nl in src_cards), str(src_cards))
        nv = sum(1 for v in SHOWN if v['slug'] == rid)
        ok(f'{rid} 공식 영상 {nv}편(검수 통과분)', await pg.eval_on_selector_all('.mv[data-yt]', 'e=>e.length') == nv)
        badref = await pg.evaluate("""()=>[...document.querySelectorAll('a.fn[href^="#ref-"]')].filter(a=>!document.getElementById(a.getAttribute('href').slice(1))).map(a=>a.getAttribute('href'))""")
        ok(f'{rid} 참조 번호 → 참고문헌', not badref and await pg.eval_on_selector_all('#sources ol.refs li', 'e=>e.length') >= 1, str(badref[:3]))
        drafts = await pg.eval_on_selector_all('[data-status="draft"],.hold-box', 'e=>e.length')
        if RESEARCH:
            if (CONTENT.get(rid) or {}).get('holds'):
                ok(f'{rid} [연구본] 보류 목록', await pg.query_selector('#holds') is not None)
        else:
            ok(f'{rid} 공개본 보류 항목 없음', drafts == 0, str(drafts))
            hit = INTERNAL.findall(re.sub(r'<script.*?</script>', '', html_, flags=re.S))
            ok(f'{rid} 내부 작업 문구 없음', not hit, str(hit[:3]))
        ok(f'{rid} 아티스트 한국어 표기(스핏츠)', not re.search(r'스피츠|스피쯔|스핏쯔', html_))
        pager = await pg.eval_on_selector_all('.pager a', 'e=>e.map(x=>x.dataset.album||"")')
        same = [x['id'] for x in DATA['works'] if x['category'] == w['category'] and x.get('pageStatus') == 'v5']
        ok(f'{rid} 이전·다음 = 같은 분류', all(a in same for a in pager) and (len(same) == 1 or pager), str(pager))
    # 개별 확인: BOX·플레이리스트·초회반 보너스·RECYCLE
    await pg.goto(U('spitz/albums/cyclehit-box-1991-2017/index.html')); await pg.wait_for_timeout(150)
    dl = await pg.eval_on_selector_all('.disc-title .disc-link', 'e=>e.map(x=>x.getAttribute("href"))')
    ok('BOX 3장 구분·각 디스크 음반 페이지 연결', len(dl) == 3 and all('cyclehit-' in h for h in dl), str(dl))
    await pg.goto(U('spitz/albums/cyclehit-1991-1997/index.html')); await pg.wait_for_timeout(150)
    ok('초회반 보너스 「めざめ」: 별도 곡 항목·발매 사양 표에 판 구분', await pg.query_selector('#bonus-01') is not None
       and await pg.eval_on_selector_all('#editions tbody tr', 'e=>e.length') == 3)
    await pg.goto(U('spitz/albums/cyclehit-playlist-2025-1991/index.html')); await pg.wait_for_timeout(150)
    ok('플레이리스트 51곡(이후 싱글 미추가)', await pg.eval_on_selector_all('#tracks ol.tracklist > li', 'e=>e.length') == 51)
    # 싱글 48장 상세
    bad_t, bad_c, bad_p = [], [], []
    for s in SINGLES:
        await pg.goto(U('spitz/singles/%s/index.html' % s['id'])); await pg.wait_for_timeout(60)
        if await pg.inner_text('h1') != s['title'] or await pg.eval_on_selector_all('#tracks ol.tracklist > li', 'e=>e.length') != len(s['tracks']):
            bad_t.append(s['id'])
        nat = await pg.eval_on_selector('.album-hero img', 'e=>[e.naturalWidth,e.getAttribute("src")]')
        if not nat[0] or 'hd/' not in nat[1]:
            bad_c.append(s['id'])
        pgr = await pg.eval_on_selector_all('.pager a', 'e=>e.map(x=>x.dataset.album||"")')
        if not pgr or not all(a.startswith('single-') for a in pgr):
            bad_p.append(s['id'])
    ok('싱글 48장: 제목·수록곡 수 = 데이터', not bad_t, str(bad_t[:4]))
    ok('싱글 48장: 고해상도 재킷 표시(이미지 로드)', not bad_c, str(bad_c[:4]))
    ok('싱글 48장: 이전·다음 = 싱글 순서', not bad_p, str(bad_p[:4]))
    # 관련 싱글 ↔ 수록 음반 양방향 링크 (정적 확인)
    SG = json.loads((ROOT / 'data/songs/spitz.json').read_text(encoding='utf-8'))['songs']
    miss = []
    for sg in SG:
        for x in sg['singles']:
            sp = (ROOT / 'spitz/singles' / x['single'] / 'index.html').read_text(encoding='utf-8')
            for a in sg['appearances']:
                w = next((y for y in DATA['works'] if y['id'] == a['release']), None)
                if not w or w['category'] != 'studio':
                    continue
                ap = (ROOT / w['page']).read_text(encoding='utf-8')
                if ('singles/%s/index.html#track-%02d' % (x['single'], x['track'])) not in ap:
                    miss.append('%s→%s' % (a['release'], x['single']))
                if ('albums/%s/index.html#%s' % (a['release'], a['anchor'])) not in sp:
                    miss.append('%s→%s' % (x['single'], a['release']))
    ok('관련 싱글 미니 카드 양방향 링크(정규 앨범 곡 ↔ 싱글)', not miss, '%d건 %s' % (len(miss), miss[:4]))
    await pg.goto(U('spitz/albums/sora-no-tobikata/index.html')); await pg.wait_for_timeout(150)
    sz = await pg.eval_on_selector_all('#track-03 .rel-cover img', 'e=>e.map(x=>x.getBoundingClientRect().width)')
    ok('미니 카드 재킷 64~72px', sz and all(64 <= v <= 72 for v in sz), str(sz))
    ok('발매 버전 비교(확인된 차이만)', await pg.query_selector('#track-03 details.versions') is not None)
    for theme in ('light', 'dark'):
        await pg.evaluate(f"document.documentElement.dataset.theme='{theme}'"); await pg.wait_for_timeout(60)
        v = await pg.evaluate("""()=>{const L=c=>{const m=c.match(/[\\d.]+/g).map(Number);const f=v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4};return .2126*f(m[0])+.7152*f(m[1])+.0722*f(m[2])};
          const cr=(a,b)=>{const x=L(a),y=L(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};const bg=getComputedStyle(document.body).backgroundColor;
          return Math.min(...[...document.querySelectorAll('.rel-text small,.rel-text b,.rel-block>.label,.versions>summary')].slice(0,40).map(e=>cr(getComputedStyle(e).color,bg)))}""")
        ok(f'미니 카드·버전 비교 글자 대비 {theme}', v >= 4.5, '%.2f' % v)
    # v5.6.1 가사 버전 비교(초기판 ↔ 정식판): 6개 위치, 양방향 링크, 공개본은 원문 구절 없음
    LC = [('spitz/albums/cyclehit-1991-1997/index.html', 'bonus-01'), ('spitz/albums/sora-no-tobikata/index.html', 'track-03'), ('spitz/singles/single-08/index.html', 'track-01'),
          ('spitz/albums/cyclehit-1997-2005/index.html', 'bonus-01'), ('spitz/albums/iroirogoromo/index.html', 'track-13'), ('spitz/singles/single-24/index.html', 'track-01')]
    bad_lc = []
    for page, aid in LC:
        await pg.goto(U(page)); await pg.wait_for_timeout(80)
        info = await pg.evaluate(f"""()=>{{const b=document.querySelector('#{aid} .lyr-compare');if(!b)return null;
          const kana=[...b.querySelectorAll(':scope > .table-wrap td')].some(td=>/[\\u3040-\\u30ff\\u4e00-\\u9fff]/.test(td.textContent));
          return {{links:[...b.querySelectorAll('.lc-links a')].map(a=>a.getAttribute('href')),kana,research:!!b.querySelector('.lc-research'),rows:b.querySelectorAll(':scope > .table-wrap tbody tr').length}}}}""")
        if not info or info['kana'] or info['research'] != RESEARCH or info['rows'] < 2:
            bad_lc.append((page, aid, info)); continue
        for h in info['links']:
            tgt = (pathlib.Path(page).parent / h.split('#')[0]).as_posix() if not h.startswith('#') else page
            ids = page_ids(tgt)
            if ids is None or h.split('#')[1] not in ids:
                bad_lc.append((page, h))
        if len(info['links']) < 1:
            bad_lc.append((page, 'no links'))
    ok('가사 버전 비교 6곳(초기판 ↔ 정식판 양방향 링크, 요약표%s)' % (' + 연구본 원문 대조' if RESEARCH else ' — 공개본 원문 구절 없음'), not bad_lc, str(bad_lc[:3]))
    if RESEARCH:
        for page in ('spitz/albums/cyclehit-1991-1997/index.html', 'spitz/albums/cyclehit-1997-2005/index.html'):
            await pg.goto(U(page)); await pg.wait_for_timeout(80)
            c = await pg.evaluate("()=>{const c=document.querySelector('#lyrics-bonus-01');return c?[c.dataset.edition,!!c.querySelector('.lyr-miss'),c.querySelectorAll('.ln .r').length,c.querySelectorAll('.ln .k').length,c.querySelectorAll('.ln').length]:null}")
            ok(f'{page.split("/")[2]} 초기판 가사 카드 완성(원문·발음·번역 전 줄)', c and c[0] == 'final' and not c[1] and c[2] == c[3] == c[4], str(c))
    # 재킷 61장: 원본 바이트 그대로(해시 일치)
    COV = json.loads((ROOT / 'data/covers/spitz-covers.json').read_text(encoding='utf-8'))
    badh = [a['key'] for a in COV['assets'] if hashlib.sha256((ROOT / 'assets/covers/spitz' / a['display']['hd']).read_bytes()).hexdigest() != a['sha256']]
    ok('고해상도 재킷 %d장 = 원본 바이트(SHA-256 일치, 재압축 없음)' % len(COV['assets']), len(COV['assets']) == COV['total'] == 86 and not badh, str(badh[:4]))


async def v60(b, pg):
    """v6.0 — 라이브·영상 작품 21종: 상세 페이지·수록 항목·공연 정보·세트리스트 형식·곡 ↔ 영상 양방향 연결·필터·재킷"""
    import hashlib
    C = {c['id']: c for c in LIVE['concerts']}
    INTERNAL = re.compile(r'첨부|사용자 제공|사용자 첨부|사용자 목록|보완할 예정|개인 열람용|_work60|tools60|sources60')
    ok('v6.0 영상 작품 %d종 = 공식 목록 20종(放浪隼 2판 1종) + 극장 공개 1종' % len(LIVE['videos']),
       len(LIVE['videos']) == 21 and sorted(n for v in LIVE['videos'] for n in v['officialNo']) == list(range(1, 22)) and sum(1 for v in LIVE['videos'] if not v['officialNo']) == 1)
    ids = [w['id'] for w in DATA['works']]
    ok('작품 ID 중복 없음(음반·싱글·영상)', len(ids) == len(set(ids)))
    bad_items, bad_fmt, bad_int, bad_hold = [], [], [], []
    for v in LIVE['videos']:
        page = 'spitz/videos/%s/index.html' % v['slug']
        await pg.goto(U(page)); await pg.wait_for_timeout(60)
        html_ = await pg.content()
        for d in v['discs']:
            its = d.get('items', [])
            got = await pg.eval_on_selector_all('#disc-%s ~ ol.vlist > li' % d['id'], 'e=>e.length') if its else 0
            if got != len(its):
                bad_items.append((v['slug'], d['id'], got, len(its)))
        txt = await pg.evaluate("()=>{const p=document.getElementById('setlist-text');return p?p.textContent:''}")
        cons = [c for c in LVR.concerts_of(LIVE, v) if c['id'] != 'c-unknown']
        if cons:
            heads = re.findall(r'^(\d{4}／\d{2}(?:／\d{2})?|날짜 미표기|녹음일 미확인)｜.+$', txt, re.M)
            lines = re.findall(r'^\d{2} .+?(?: \[Live at .+, (?:\d{4}／\d{2}(?:／\d{2})?|날짜 미표기)\]|（.+）「Live at .+」$)', txt, re.M)
            # v6.0.2: 전체 형식 = 영상 디스크 곡 + LIVE CD 트랙(번호가 확정된 CD만 `NN 곡명` 줄 — 미확정 CD는 `(n)` 곡순 줄)
            nsong = sum(1 for d in v['discs'] for it in d.get('items', []) if it['kind'] == 'song' and it.get('concert') not in (None, 'c-unknown')) + \
                sum(1 for cd in v.get('cds', []) for t in cd['tracks'] if t['kind'] == 'song' and t.get('discTrack'))
            mc_bad = re.findall(r'^MC-\d+ .*Live at', txt, re.M)
            if len(heads) != len(cons) or len(lines) != nsong or mc_bad or '/' in ''.join(re.findall(r'\d{4}.\d{2}.\d{2}', txt)).replace('／', ''):
                bad_fmt.append((v['slug'], len(heads), len(cons), len(lines), nsong))
        body = await pg.inner_text('main')
        if INTERNAL.search(body):
            bad_int.append((v['slug'], INTERNAL.search(body).group(0)))
        has_hold = await pg.query_selector('#holds') is not None
        if has_hold != (RESEARCH and bool(v.get('holds'))):
            bad_hold.append(v['slug'])
    ok('영상 페이지 21종 수록 항목 수 = 데이터(디스크별, CD 중복 녹음은 참조로만)', not bad_items, str(bad_items[:4]))
    ok('세트리스트 전체 형식: 공연 머리 YYYY／MM／DD｜공연명(일 미확인은 YYYY／MM) · 곡 줄 [Live at 회장, 날짜] · MC는 Live at 없음', not bad_fmt, str(bad_fmt[:4]))
    ok('영상 페이지 본문에 내부 작업 문구 없음', not bad_int, str(bad_int[:3]))
    ok('확인 필요(보류) 항목: %s' % ('연구본에만 표시' if RESEARCH else '공개본에 없음'), not bad_hold, str(bad_hold[:4]))
    # 같은 녹음을 다시 싣는 CD는 새 공연 녹음을 만들지 않는다(v6.0.2: via = 같은 녹음이 실린 영상 디스크, viaNo = 그 항목 번호)
    dup = []
    for p in LIVE['performances']:
        own = [(a['video'], a['disc'], a['no']) for a in p['appearsIn'] if not a.get('via')]
        if len(own) != len(set(own)) or any((a['video'], a['via'], a['viaNo']) not in own for a in p['appearsIn'] if a.get('via')):
            dup.append(p['id'])
    ok('공연 녹음 %d건 — CD 재수록은 같은 녹음 참조(중복 생성 없음)' % len(LIVE['performances']), not dup and len({p['id'] for p in LIVE['performances']}) == len(LIVE['performances']), str(dup[:3]))
    # 2000.09.23 赤坂BLITZ: 두 작품이 같은 공연 기록을 쓴다
    shared = {a['video'] for p in LIVE['performances'] if p['concert'] == 'c2000-09-23-akasaka-blitz' for a in p['appearsIn']}
    ok('공연 재사용: 2000.09.23 赤坂BLITZ → 『ジャンボリー・デラックス』·『放浪隼純情双六』', shared == {'jamboree-deluxe', 'hourou-hayabusa'}, str(shared))
    # 横浜サンセット: 공연일 ≠ 극장 공개일 ≠ YouTube 공개일, 패키지 없음
    yk = next(v for v in LIVE['videos'] if v['slug'] == 'yokohama-sunset-2013')
    ok('横浜サンセット2013: 공연 2013.09.14 · 극장 2015.03.21 · YouTube 2020.05.15 · 패키지 없음 · 23곡',
       [s['date'] for s in yk['screenings']] == ['2015-03-21', '2020-05-15'] and not yk['editions'] and C['c2013-09-14-yokohama-akarenga']['date'] == '2013-09-14' and len(yk['discs'][0]['items']) == 23)
    # 곡 ↔ 영상 양방향: 영상 항목의 곡 링크가 곡 home으로, 곡 home의 「라이브·영상 수록」이 영상 항목 앵커로
    idx = LVR.song_index(LIVE)
    SONGS = {s['id']: s for s in json.loads((ROOT / 'data/songs/spitz.json').read_text(encoding='utf-8'))['songs']}
    bad_bi, checked = [], 0
    for sid, rows in sorted(idx.items()):
        h = SONGS[sid].get('home') or {}
        home = ('spitz/singles/%s/index.html' % h['single']) if h.get('single') else ('spitz/albums/%s/index.html' % h.get('release'))
        await pg.goto(U(home)); await pg.wait_for_timeout(40)
        hrefs = await pg.evaluate("(a)=>{const s=document.getElementById(a);return s?[...s.querySelectorAll('.rel-live a')].map(x=>x.getAttribute('href')):null}", h.get('anchor'))
        ncard = await pg.evaluate("(a)=>{const s=document.getElementById(a);return s?s.querySelectorAll('.rel-live li.rel-item').length:-1}", h.get('anchor'))
        # v6.0.2: 공연 녹음 1건 = 카드 1장(영상·CD 함께) — 카드 주 링크 + CD 위치 보조 링크
        want = {'spitz/videos/%s/index.html#%s' % (e['v']['slug'], LVR.card_href(e)) for e in rows} | \
               {'spitz/videos/%s/index.html#%s' % (e['v']['slug'], t['id']) for e in rows for cd, t in e['cds']}
        got = {os.path.normpath(str(pathlib.Path(home).parent / x)).replace(os.sep, '/') for x in (hrefs or [])}
        if hrefs is None or not want <= got or ncard != len(rows):
            bad_bi.append((sid, home, len(want), len(got), ncard, len(rows)))
        checked += 1
    for v in LIVE['videos']:
        await pg.goto(U('spitz/videos/%s/index.html' % v['slug'])); await pg.wait_for_timeout(40)
        for d in v['discs']:
            for it in d.get('items', []):
                if not it.get('song'):
                    continue
                a = await pg.evaluate("(i)=>{const e=document.getElementById(i);const a=e&&e.querySelector('.t a');return a?a.getAttribute('href'):null}", LVR.anchor(d, it))
                if not a:
                    bad_bi.append((v['slug'], it['title'], 'no song link')); continue
                tgt, anc = a.split('#')
                tp = (pathlib.Path('spitz/videos/%s' % v['slug']) / tgt).as_posix()
                ids_ = page_ids(os.path.normpath(tp).replace(os.sep, '/'))
                if ids_ is None or anc not in ids_:
                    bad_bi.append((v['slug'], it['title'], a))
    ok('곡 ↔ 영상 양방향 연결(곡 %d개 전부 · 영상 21종 곡 항목 전부)' % checked, not bad_bi, str(bad_bi[:3]))
    # 디스코그래피: Live & Video 칩·세부 분류 필터·발매순 통합 제외
    await pg.goto(U('spitz/discography/index.html')); await pg.wait_for_timeout(150)
    await pg.evaluate("location.hash='live-video'"); await pg.wait_for_timeout(250)
    n_all = await pg.eval_on_selector_all('#disco-out article.card', 'e=>e.length')
    await pg.click('[data-sub="mv"]'); await pg.wait_for_timeout(120)
    n_mv = await pg.eval_on_selector_all('#disco-out article.card', 'e=>e.length')
    await pg.click('[data-sub="film"]'); await pg.wait_for_timeout(120)
    n_film = await pg.eval_on_selector_all('#disco-out article.card', 'e=>e.length')
    ok('Live & Video 탭 21종 · MV 모음 6 · 공연 영화 2 (세부 분류 필터)', (n_all, n_mv, n_film) == (21, 6, 2), str((n_all, n_mv, n_film)))
    await pg.fill('#disco-q', '赤レンガ'); await pg.wait_for_timeout(300)
    hit = await pg.eval_on_selector_all('#disco-out article.card', 'e=>e.map(x=>x.dataset.album)')
    ok('검색: 공연장 이름으로 영상 작품 찾기(赤レンガ → 横浜サンセット2013)', 'yokohama-sunset-2013' in hit, str(hit))
    # 세트리스트 TXT 저장(다운로드)
    await pg.goto(U('spitz/videos/jamboree-3/index.html')); await pg.wait_for_timeout(100)
    async with pg.expect_download() as dl:
        await pg.click('[data-setlist-txt]')
    d = await dl.value
    path = await d.path()
    t = pathlib.Path(path).read_text(encoding='utf-8')
    ok('세트리스트 TXT 저장: 22곡 줄 · 공연 머리 2014／02／18｜…', d.suggested_filename == 'SPHILATZ_jamboree-3_setlist.txt' and len(re.findall(r'^\d{2} .+\[Live at ', t, re.M)) == 22 and '2014／02／18｜' in t, d.suggested_filename)
    # 재킷 21장: 원본 바이트·비율 유지·목록용 축소본
    COV = json.loads((ROOT / 'data/covers/spitz-covers.json').read_text(encoding='utf-8'))
    va = [a for a in COV['assets'] if a['target']['type'] == 'video']
    from PIL import Image
    badc = [a['key'] for a in va if abs(Image.open(ROOT / 'assets/covers/spitz' / a['display']['list']).size[0] / Image.open(ROOT / 'assets/covers/spitz' / a['display']['list']).size[1] - a['size'][0] / a['size'][1]) > .02]
    ok('영상 재킷 21장: 원본 바이트 그대로·목록용 축소본 비율 유지(잘라 내지 않음)', len(va) == 21 and not badc and all(v.get('cover') for v in LIVE['videos']), str(badc))


async def v601(b, pg):
    """v6.0.1 — 운영자 검증 공연 정보·특전 음원 CD 트랙 번호·ゲネプロ 표기·곡 별칭"""
    C = {c['id']: c for c in LIVE['concerts']}
    V = {v['slug']: v for v in LIVE['videos']}
    want = {'c2013-09-14-yokohama-akarenga': ('2013-09-14', '横浜赤レンガ倉庫 赤レンガパーク 野外特設ステージ'), 'c2014-02-18-omiya-sonic-city': ('2014-02-18', '大宮ソニックシティ 大ホール'),
            'c2014-07-10-budokan': ('2014-07-10', '日本武道館'), 'c2014-07-09-budokan': ('2014-07-09', '日本武道館'), 'c2016-09-13-chiba-bunka': ('2016-09-13', '千葉県文化会館'),
            'c2017-08-24-yokohama-arena': ('2017-08-24', '横浜アリーナ'), 'c2017-08-23-yokohama-arena': ('2017-08-23', '横浜アリーナ'), 'c2021-06-19-pia-arena-mm': ('2021-06-19', 'ぴあアリーナMM'),
            'c2020-11-26-tokyo-garden-theater': ('2020-11-26', '東京ガーデンシアター'), 'c2022-11-13-pia-arena-mm': ('2022-11-13', 'ぴあアリーナMM'), 'c2021-10-26-obihiro': ('2021-10-26', '旧双葉幼稚園園舎')}
    bad = [k for k, (d, ven) in want.items() if not C.get(k) or C[k]['date'] != d or C[k]['venue'] != ven or 'operator' not in C[k].get('evidence', [])]
    ok('운영자 검증 공연일·공연장 11건 반영(근거에 운영자 검증 포함)', not bad, str(bad))
    old = [k for k in ('c-festivarena-bonus', 'c-gogo8', 'c2021-10-obihiro') if k in C or k in json.dumps(LIVE['performances'])]
    ok('바뀐 공연 ID의 옛 참조 없음(공연·녹음·수록 항목·LIVE CD 트랙)', not old and not any(it.get('concert') in ('c-festivarena-bonus', 'c-gogo8', 'c2021-10-obihiro')
                                                     for v in LIVE['videos'] for it in [x for d in v['discs'] for x in d.get('items', [])] + [t for cd in v.get('cds', []) for t in cd['tracks']]), str(old))
    rel = {k: V[k]['date'] for k in ('jamboree-3', 'festivarena-2014', 'samenai-2016', 'thirty30fifty50', 'new-mikke-2021', 'nekochigura-2020', 'go-go-scandinavia-8', 'yasashii-spitz-obihiro')}
    ok('발매일(패키지) — 공연일·녹화일과 구분', rel == {'jamboree-3': '2015-07-01', 'festivarena-2014': '2016-01-01', 'samenai-2016': '2017-05-03', 'thirty30fifty50': '2017-12-27', 'new-mikke-2021': '2022-10-19',
                                                  'nekochigura-2020': '2022-10-19', 'go-go-scandinavia-8': '2023-02-22', 'yasashii-spitz-obihiro': '2024-06-19'} and all(e['date'] == '2023-02-22' for e in V['go-go-scandinavia-8']['editions']), str(rel))
    ob = V['yasashii-spitz-obihiro']
    ok('優しいスピッツ: 녹화 2021.10.26 · 방송 2022.01.29 · 극장 2023.06.02 · 패키지 2024.06.19(네 날짜 분리)', C['c2021-10-26-obihiro']['kind'] == 'session' and [s['date'] for s in ob['screenings']] == ['2022-01-29', '2023-06-02'] and ob['date'] == '2024-06-19')
    gp = C['c-mikke-genepro-kodaira']
    ok('ゲネプロ 음원: 관객 공연 아님·녹음일 없음·장소 小平市民文化会館', gp['kind'] == 'rehearsal' and gp['date'] is None and gp['venue'] == '小平市民文化会館' and gp.get('recordingType') == 'ホール公演ゲネプロ音源')
    exp = {'festivarena-2014': ['09 不思議 [Live at 日本武道館, 2014／07／09]', '10 青い車 [Live at 日本武道館, 2014／07／09]'],
           'thirty30fifty50': ['10 ハチの針 [Live at 横浜アリーナ, 2017／08／23]', '11 恋のうた [Live at 横浜アリーナ, 2017／08／23]'],
           'new-mikke-2021': ['11 花と虫（ホール公演ゲネプロ音源）「Live at 小平市民文化会館, SPITZ JAMBOREE TOUR 2019-2020 “MIKKE”」', '12 ブービー（ホール公演ゲネプロ音源）「Live at 小平市民文化会館, SPITZ JAMBOREE TOUR 2019-2020 “MIKKE”」'],
           'go-go-scandinavia-8': ['01 君と暮らせたら [Live at ぴあアリーナMM, 2022／11／13]'], 'yasashii-spitz-obihiro': ['01 つぐみ [Live at 旧双葉幼稚園園舎, 2021／10／26]'],
           'yokohama-sunset-2013': ['01 恋のうた [Live at 横浜赤レンガ倉庫 赤レンガパーク 野外特設ステージ, 2013／09／14]'], 'jamboree-3': ['01 小さな生き物 [Live at 大宮ソニックシティ 大ホール, 2014／02／18]']}
    miss = []
    for slug, lines in exp.items():
        await pg.goto(U('spitz/videos/%s/index.html' % slug)); await pg.wait_for_timeout(50)
        txt = await pg.evaluate("()=>document.getElementById('setlist-text').textContent")
        miss += [(slug, l) for l in lines if l not in txt.splitlines()]
    ok('세트리스트 복사·TXT: 특전 음원 CD 트랙 번호·ゲネプロ 특수 표기·운영자 검증 날짜', not miss, str(miss[:3]))
    # 화면: 특전 음원 번호 = CD 트랙 번호(전체 연속 번호는 보조 표기), 앵커는 기존 그대로
    await pg.goto(U('spitz/videos/festivarena-2014/index.html')); await pg.wait_for_timeout(50)
    r = await pg.evaluate("()=>[...document.querySelectorAll('#cd-26,#cd-27')].map(e=>{const l=e.closest('li');return [l.id,l.querySelector('.no').textContent,l.querySelector('small').textContent]})")
    ok('특전 음원 표시: LIVE CD 2 트랙 09·10(옛 앵커 cd-26·cd-27은 새 트랙 앵커 안에 유지, 전체 연속 번호는 보조)',
       len(r) == 2 and r[0][:2] == ['cd2-09', '09'] and r[1][:2] == ['cd2-10', '10'] and '전체 연속 26' in r[0][2] and '2014.07.09' in r[0][2], str(r))
    # 디스코그래피: GO!GO! 발매순 위치·미표기 문구 없음
    await pg.goto(U('spitz/discography/index.html')); await pg.wait_for_timeout(150)
    await pg.evaluate("location.hash='live-video'"); await pg.wait_for_timeout(250)
    await pg.click('[data-arrange="grouped"]'); await pg.click('[data-sort="new"]'); await pg.click('[data-view="grid"]'); await pg.wait_for_timeout(200)
    order = await pg.eval_on_selector_all('#disco-out article.card', 'e=>e.map(x=>x.dataset.album)')
    txt = await pg.inner_text('#disco-out')
    ok('GO!GO! vol.8 발매순 정렬(2024 帯広 다음, 2022 NEW MIKKE 앞) · 「발매일 미표기」 없음', order[:3] == ['yasashii-spitz-obihiro', 'go-go-scandinavia-8', 'new-mikke-2021'] and '발매일 미표기' not in txt, str(order[:4]))
    # 고친 항목의 페이지에 옛 미확인 문구가 남지 않음
    stale = []
    for slug, pats in (('go-go-scandinavia-8', ['발매일 표기 없음', '공식 페이지에 발매일 표기 없음', '운영자 관리 표기', '공연일 표기 없음']), ('yasashii-spitz-obihiro', ['2021.10 ', '날짜(일)는 확인하지 못함', '운영자 관리 표기']),
                       ('festivarena-2014', ['날짜·회장 표기 없음', '추정 불가']), ('jamboree-deluxe', ['외부 대조 전', '운영자 소장 목록']), ('yokohama-sunset-2013', ['외부 대조 전', '운영자 소장 목록'])):
        await pg.goto(U('spitz/videos/%s/index.html' % slug)); await pg.wait_for_timeout(40)
        body = await pg.inner_text('main')
        stale += [(slug, p_) for p_ in pats if p_ in body]
    ok('수정한 정보와 옛 미확인 문구 충돌 없음', not stale, str(stale))
    # ドルフィン・ラブ ↔ Crispy! ドルフィン・ラヴ
    it = V['soratovideo']['discs'][0]['items'][6]
    await pg.goto(U('spitz/videos/soratovideo/index.html')); await pg.wait_for_timeout(40)
    href = await pg.evaluate("()=>{const a=document.querySelector('#v1-07 .t a');return a?a.getAttribute('href'):null}")
    await pg.goto(U('spitz/albums/crispy/index.html')); await pg.wait_for_timeout(60)
    back = await pg.evaluate("()=>[...document.querySelectorAll('#track-05 .rel-live a')].map(a=>a.getAttribute('href'))")
    ok('「ドルフィン・ラブ」(영상 표기) = 『Crispy!』 「ドルフィン・ラヴ」 같은 곡 ID·양방향 링크', it['song'] == 'ドルフィンラヴ' and it['title'] == 'ドルフィン・ラブ' and href and href.endswith('spitz/albums/crispy/index.html#track-05')
       and any(h.endswith('spitz/videos/soratovideo/index.html#v1-07') for h in back), '%s / %s' % (href, back))
    ok('곡 레지스트리 278곡 유지(별칭으로 새 곡을 만들지 않음)', SONG_COUNTS['songs'] == 278)


async def v602(b, pg):
    """v6.0.2 — LIVE CD 실물 디스크 단위: 디스크별 트랙·번호·SE·보너스·판별 디스크 구성·탭·옛 앵커·내보내기·곡 카드"""
    V = {v['slug']: v for v in LIVE['videos']}
    C = {c['id']: c for c in LIVE['concerts']}
    want = {'jamboree-2009': [14, 9], 'togemaru-20102011': [9, 10], 'festivarena-2014': [17, 10], 'samenai-2016': [12, 12], 'thirty30fifty50': [16, 11],
            'nekochigura-2020': [11, 9], 'new-mikke-2021': [16, 12], 'yasashii-spitz-obihiro': [15]}
    got = {k: [cd['songCount'] for cd in v['cds']] for k, v in V.items() if v.get('cds')}
    ok('LIVE CD 동봉 작품 8종 · 고유 CD 15장 · 디스크별 곡 수', got == want and sum(len(x) for x in got.values()) == 15, str(got))
    tracks = [(v, cd, t) for v in LIVE['videos'] for cd in v.get('cds', []) for t in cd['tracks']]
    songs = [x for x in tracks if x[2]['kind'] == 'song']
    ok('CD 트랙 %d곡(보너스 %d · 입장 SE %d는 곡에서 제외)' % (len(songs), sum(1 for x in songs if x[2].get('bonus')), sum(1 for x in tracks if x[2]['kind'] == 'se')),
       len(songs) == 183 and sum(1 for x in songs if x[2].get('bonus')) == 6 and sum(1 for x in tracks if x[2]['kind'] == 'se') == 2)
    # 번호: 15장 모두 디스크마다 01부터 빈틈없이(v6.0.3 — 醒めない·THIRTY CD 1의 입장 SE = 실물 CD 독립 트랙 01)
    badn = []
    for v in LIVE['videos']:
        for cd in v.get('cds', []):
            if cd['numbering'] != 'confirmed' or [t['discTrack'] for t in cd['tracks']] != list(range(1, len(cd['tracks']) + 1)) \
                    or any(t['label'] != '%02d' % t['discTrack'] for t in cd['tracks']) or cd['trackCount'] != len(cd['tracks']) \
                    or any(t['kind'] == 'se' and t['discTrack'] != 1 for t in cd['tracks']):
                badn.append((v['slug'], cd['id']))
    ok('트랙 번호: 15장 모두 01부터 빈틈없음 · 醒めない·THIRTY CD 1은 입장 SE가 01(실물 CD 독립 트랙)',
       not badn and [(v['slug'], cd['id'], cd['trackCount']) for v in LIVE['videos'] for cd in v.get('cds', []) if cd['seCount']] == [('samenai-2016', 'cd1', 13), ('thirty30fifty50', 'cd1', 17)], str(badn))
    # 공연 녹음: 영상과 같은 녹음은 같은 perf, 보너스만 CD 전용, SE는 녹음 기록 없음
    P = {p['id']: p for p in LIVE['performances']}
    badp = []
    for v, cd, t in tracks:
        if t['kind'] == 'se':
            if t.get('perf') or t.get('song') != 'suginamimelody':
                badp.append((v['slug'], t['id']))
            continue
        if not t.get('perf') or t['perf'] not in P:
            badp.append((v['slug'], t['id'], 'perf'))
            continue
        if t.get('ref'):
            d_id, no = t['ref'].rsplit('-', 1)
            it = next(x for d in v['discs'] if d['id'] == d_id for x in d['items'] if '%02d' % x['no'] == no)
            if it.get('perf') != t['perf'] or it['title'] != t['title']:
                badp.append((v['slug'], t['id'], 'ref'))
        elif not t.get('bonus'):
            badp.append((v['slug'], t['id'], 'orphan'))
    ok('공연 녹음 %d건 유지 — CD 177곡은 영상 항목과 같은 녹음, 보너스 6곡만 CD 전용, SE는 녹음 기록 없음' % len(P),
       not badp and len(P) == 325 and len({t['perf'] for _, _, t in songs}) == 183 and sum(1 for _, _, t in songs if t.get('ref')) == 177, str(badp[:4]))
    ok('SE는 공연 곡 수에 넣지 않음(醒めない 24곡 · THIRTY 27곡 = 공식 곡 수)',
       V['samenai-2016']['cdSet']['songTotal'] == V['samenai-2016']['cdSet']['officialCount']['songs'] == 24 and V['thirty30fifty50']['cdSet']['songTotal'] == V['thirty30fifty50']['cdSet']['officialCount']['songs'] == 27
       and not any(p['song'] == 'suginamimelody' for p in LIVE['performances']))
    tg = V['togemaru-20102011']['cds']
    ok('とげまる: CD 곡순 ≠ 영상 곡순(CD 1 = 初恋クレイジー부터 2010 공연 9곡 · CD 2 = 聞かせてよ부터 2011 공연 10곡)',
       tg[0]['tracks'][0]['title'] == '初恋クレイジー' and tg[0]['tracks'][2]['title'] == 'つぐみ' and tg[1]['tracks'][1]['title'] == '幻のドラゴン' and tg[1]['tracks'][2]['title'] == 'TRABANT'
       and {t['concert'] for t in tg[0]['tracks']} == {'c2010-06-23-kanagawa-kenmin'} and {t['concert'] for t in tg[1]['tracks']} == {'c2011-07-03-saitama-super-arena'})
    # 판별 물리 디스크 구성
    E = {(v['slug'], e['id']): e for v in LIVE['videos'] for e in v['editions']}
    pk = lambda k: [(d['printed'], d['media'], d['mediaNo']) for d in E[k].get('discs', [])]
    ok('판별 디스크 구성: 2009 초회 DISC 1 DVD 1 ~ DISC 4 CD 2 · 통상 DVD 1장 · FESTIVARENA DX BD 3장/DX DVD 4장/통상 DVD 2장',
       pk(('jamboree-2009', 'first')) == [('DISC 1', 'DVD', 1), ('DISC 2', 'DVD', 2), ('DISC 3', 'CD', 1), ('DISC 4', 'CD', 2)] and pk(('jamboree-2009', 'normal')) == [(None, 'DVD', 1)]
       and [m for _, m, _ in pk(('festivarena-2014', 'dx-bd'))] == ['Blu-ray', 'CD', 'CD'] and [m for _, m, _ in pk(('festivarena-2014', 'dx-dvd'))] == ['DVD', 'DVD', 'CD', 'CD']
       and E[('festivarena-2014', 'normal-dvd')]['discs'][1]['content'] == ['v1:14-25'] and E[('festivarena-2014', 'dx-bd')]['discBasis'] == 'logical')
    # 화면: 디스크별 트랙 수·탭·옛 앵커·영상 디스크 분할
    bad, badtab = [], []
    for slug, v in V.items():
        if not v.get('cds'):
            continue
        await pg.goto(U('spitz/videos/%s/index.html' % slug)); await pg.wait_for_timeout(80)
        for cd in v['cds']:
            n = await pg.eval_on_selector_all('#disc-%s ol.cdlist > li' % cd['id'], 'e=>e.length')
            if n != len(cd['tracks']):
                bad.append((slug, cd['id'], n, len(cd['tracks'])))
        r = await pg.evaluate("()=>{const t=[...document.querySelectorAll('.cd-tabs [role=tab]')];return [t.length,t.filter(x=>x.getAttribute('aria-selected')==='true').length,"
                              "[...document.querySelectorAll('.cd-panel')].filter(p=>!p.hidden).length,!!document.getElementById('disc-cd')||!!document.getElementById('disc-cd1')]}")
        if (len(v['cds']) > 1 and r[:3] != [len(v['cds']), 1, 1]) or (len(v['cds']) == 1 and r[:3] != [0, 0, 1]) or not r[3]:
            badtab.append((slug, r))
    ok('LIVE CD 화면: 디스크별 트랙 수 = 데이터(SE 포함) · CD가 2장이면 탭 1개만 열림', not bad and not badtab, str(bad[:3] + badtab[:3]))
    leg = []
    for slug, ids in (('festivarena-2014', ['cd-26', 'cd-27', 'disc-cd']), ('thirty30fifty50', ['cd-26', 'cd-27', 'disc-cd', 'disc-dx2']), ('new-mikke-2021', ['cd-27', 'cd-28', 'disc-cd']),
                      ('jamboree-2009', ['disc-cd']), ('togemaru-20102011', ['disc-cd1', 'disc-cd2']), ('samenai-2016', ['disc-cd', 'disc-boot', 'cd1-se', 'cd1-o01', 'cd1-o12']), ('nekochigura-2020', ['disc-cd']), ('yasashii-spitz-obihiro', ['disc-cd'])):
        ids_ = page_ids('spitz/videos/%s/index.html' % slug) or set()
        leg += [(slug, i) for i in ids if i not in ids_]
    ok('옛 앵커 호환(cd-26·cd-27·cd-28 → 새 트랙 앵커 안, disc-cd → LIVE CD 절, disc-cd1·cd2 = CD 패널)', not leg, str(leg))
    # 주소의 #앵커가 숨은 CD 패널 안을 가리키면 그 CD 탭을 연다(옛 앵커 포함)
    hs = []
    for slug, h, panel in (('festivarena-2014', 'cd-26', 'disc-cd2'), ('new-mikke-2021', 'cd2-11', 'disc-cd2'), ('togemaru-20102011', 'disc-cd2', 'disc-cd2'), ('samenai-2016', 'cd1-o03', 'disc-cd1')):
        await pg.goto(U('spitz/videos/%s/index.html' % slug)); await pg.wait_for_timeout(60)
        await pg.evaluate("(h)=>{location.hash=h}", h); await pg.wait_for_timeout(120)
        st = await pg.evaluate("(p)=>[document.getElementById(p).hidden,[...document.querySelectorAll('.cd-panel')].filter(x=>!x.hidden).map(x=>x.id)]", panel)
        if st != [False, [panel]]:
            hs.append((slug, h, st))
    await pg.goto(U('spitz/videos/thirty30fifty50/index.html')); await pg.wait_for_timeout(60)
    await pg.click('#tab-cd2'); await pg.wait_for_timeout(50)
    await pg.focus('#tab-cd2'); await pg.keyboard.press('ArrowLeft'); await pg.wait_for_timeout(50)
    kb = await pg.evaluate("()=>[document.activeElement.id,document.getElementById('disc-cd1').hidden,document.getElementById('disc-cd2').hidden]")
    ok('LIVE CD 탭: #앵커(옛 앵커 포함)로 해당 CD 열기 · 클릭 · 방향키 이동', not hs and kb == ['tab-cd1', False, True], str(hs[:2] + [kb]))
    await pg.goto(U('spitz/videos/festivarena-2014/index.html')); await pg.wait_for_timeout(60)
    sp = await pg.evaluate("()=>{const p=document.querySelector('#disc-v1 ~ .vsplit');const n=p&&p.nextElementSibling;return p?[p.textContent.slice(0,5),n.querySelector('li').id]:null}")
    ok('영상 디스크 분할 표시: FESTIVARENA DVD 2 = 14 スワン부터(통상반 DVD · 번호는 그대로)', sp and sp[0].startswith('DVD 2') and sp[1] == 'v1-14', str(sp))
    # 내보내기: CD별·전체 LIVE CD·영상 목록 — 디스크 안 번호(01부터), 전체 연속 번호를 쓰지 않음
    exp = {'festivarena-2014': {'cd2': ['01 ハニーハニー [Live at 日本武道館, 2014／07／10]', '09 不思議 [Live at 日本武道館, 2014／07／09]', '10 青い車 [Live at 日本武道館, 2014／07／09]']},
           'new-mikke-2021': {'cd2': ['01 ロビンソン [Live at ぴあアリーナMM, 2021／06／19]', '11 花と虫（ホール公演ゲネプロ音源）「Live at 小平市民文化会館, SPITZ JAMBOREE TOUR 2019-2020 “MIKKE”」',
                                      '12 ブービー（ホール公演ゲネプロ音源）「Live at 小平市民文化会館, SPITZ JAMBOREE TOUR 2019-2020 “MIKKE”」']},
           'thirty30fifty50': {'cd2': ['01 夢追い虫 [Live at 横浜アリーナ, 2017／08／24]', '10 ハチの針 [Live at 横浜アリーナ, 2017／08／23]', '11 恋のうた [Live at 横浜アリーナ, 2017／08／23]'],
                               'cd1': ['01 SUGINAMI MELODY（入場SE）', '02 醒めない [Live at 横浜アリーナ, 2017／08／24]', '17 夜を駆ける [Live at 横浜アリーナ, 2017／08／24]']},
           'samenai-2016': {'cd1': ['01 SUGINAMI MELODY（入場SE）', '02 みなと [Live at 千葉県文化会館, 2016／09／13]', '13 ヒビスクス [Live at 千葉県文化会館, 2016／09／13]'], 'cd2': ['01 モニャモニャ [Live at 千葉県文化会館, 2016／09／13]', '12 野生のポルカ [Live at 千葉県文化会館, 2016／09／13]']},
           'togemaru-20102011': {'cd1': ['01 初恋クレイジー [Live at 神奈川県民ホール, 2010／06／23]', '09 チェリー [Live at 神奈川県民ホール, 2010／06／23]'], 'cd2': ['01 聞かせてよ [Live at さいたまスーパーアリーナ, 2011／07／03]', '10 君は太陽 [Live at さいたまスーパーアリーナ, 2011／07／03]']},
           'jamboree-2009': {'cd1': ['14 楓 [Live at さいたまスーパーアリーナ, 2009／01／18]'], 'cd2': ['01 ロビンソン [Live at さいたまスーパーアリーナ, 2009／01／18]', '09 漣 [Live at さいたまスーパーアリーナ, 2009／01／18]']},
           'nekochigura-2020': {'cd2': ['01 猫ちぐら [Live at 東京ガーデンシアター, 2020／11／26]', '09 ハネモノ [Live at 東京ガーデンシアター, 2020／11／26]']},
           'yasashii-spitz-obihiro': {'cd1': ['01 つぐみ [Live at 旧双葉幼稚園園舎, 2021／10／26]', '15 運命の人 [Live at 旧双葉幼稚園園舎, 2021／10／26]']}}
    miss, seqbad = [], []
    for slug, per in exp.items():
        await pg.goto(U('spitz/videos/%s/index.html' % slug)); await pg.wait_for_timeout(50)
        for cid, lines in per.items():
            t = await pg.evaluate("(i)=>document.getElementById('cd-text-'+i).textContent", cid)
            miss += [(slug, cid, l) for l in lines if l not in t.splitlines()]
        v = V[slug]
        if len(v['cds']) > 1:
            allt = await pg.evaluate("()=>document.getElementById('cd-text-all').textContent")
            heads = re.findall(r'^\[(LIVE CD \d)\]', allt, re.M)
            nums = [int(x) for x in re.findall(r'^(\d{2}) ', allt, re.M)]
            if heads != ['LIVE CD %d' % c['mediaNo'] for c in v['cds']] or max(nums) > max(c['trackCount'] for c in v['cds']) or '\t' in allt:
                seqbad.append((slug, heads, max(nums)))
        sl = await pg.evaluate("()=>document.getElementById('setlist-text').textContent")
        if ('（入場SE）' in sl) != (slug in ('samenai-2016', 'thirty30fifty50')) or 'Live at' in ''.join(l for l in sl.splitlines() if '入場SE' in l):
            seqbad.append((slug, 'se'))
    ok('LIVE CD 복사·TXT 형식: `NN 曲名 [Live at 会場, YYYY／MM／DD]`(디스크 안 번호) · 입장 SE는 `01 曲名（入場SE）`(Live at 없음) · ゲネプロ 특수 표기', not miss, str(miss[:3]))
    ok('전체 LIVE CD 내보내기: CD 1·CD 2 머리로 구분, 번호는 디스크마다 01부터(전체 연속 번호 없음)', not seqbad, str(seqbad[:3]))
    await pg.goto(U('spitz/videos/festivarena-2014/index.html')); await pg.wait_for_timeout(60)
    dls = []
    for sel in ('#disc-cd1 [data-txt-target]', '[data-txt-target="cd-text-all"]', '[data-txt-target="video-text"]'):
        if sel.startswith('#disc-cd1'):
            await pg.click('#tab-cd1')
        async with pg.expect_download() as dl:
            await pg.click(sel)
        d = await dl.value
        dls.append((d.suggested_filename, pathlib.Path(await d.path()).read_text(encoding='utf-8')))
    ok('TXT 저장: CD별(SPHILATZ_<slug>_live-cd1.txt) · LIVE CD 전체 · 영상 목록 — 따로 내보내기',
       [x[0] for x in dls] == ['SPHILATZ_festivarena-2014_live-cd1.txt', 'SPHILATZ_festivarena-2014_live-cd.txt', 'SPHILATZ_festivarena-2014_video.txt']
       and '[LIVE CD 1] 17 Tracks · 74:14' in dls[0][1] and '[LIVE CD 2]' not in dls[0][1] and '[LIVE CD 2] 10 Tracks · 46:50' in dls[1][1]
       and '[본편]' in dls[2][1] and 'LIVE CD' not in dls[2][1] and '2014／07／09' not in dls[2][1], str([x[0] for x in dls]))
    # 곡 카드: 공연 녹음 1건 = 카드 1장, CD 위치는 보조 링크(같은 녹음) · CD에만 있는 보너스는 CD 트랙으로 바로
    await pg.goto(U('spitz/albums/sora-no-tobikata/index.html')); await pg.wait_for_timeout(80)
    cards = await pg.evaluate("()=>[...document.querySelectorAll('#track-10 .rel-live li.rel-item')].map(l=>[l.querySelector('a').getAttribute('href').split('/').slice(-2).join('/'),l.querySelector('small').textContent,[...l.querySelectorAll('.rel-sub')].map(a=>a.getAttribute('href').split('/').slice(-2).join('/')+' '+a.textContent)])")
    fest = [c for c in cards if c[0].startswith('festivarena-2014')]
    nm = [c for c in cards if c[0].startswith('new-mikke-2021')]
    ok('곡 카드(青い車): FESTIVARENA 보너스 = CD 트랙 직접 링크 「デラックスエディション · LIVE CD 2 · Track 10 · Bonus Track」 · NEW MIKKE = 영상 카드 + CD 1 Track 15 보조 링크(카드 중복 없음)',
       len(fest) == 1 and fest[0][0].endswith('#cd2-10') and 'デラックスエディション · LIVE CD 2 · Track 10 · Bonus Track' in fest[0][1] and len(nm) == 1 and nm[0][0].endswith('#v1-15')
       and len(nm[0][2]) == 1 and nm[0][2][0].startswith('new-mikke-2021/index.html#cd1-15') and 'LIVE CD 1 · Track 15' in nm[0][2][0], str(fest + nm))
    await pg.goto(U('spitz/albums/iroirogoromo/index.html')); await pg.wait_for_timeout(60)
    se = await pg.evaluate("()=>{const s=document.getElementById('track-08');return s?s.querySelectorAll('.rel-live li').length:-1}")
    ok('입장 SE(SUGINAMI MELODY)는 곡의 「라이브·영상 수록」 카드로 만들지 않음(연주 녹음이 아님)', se == 0, str(se))
    # 내부 작업 문구·옛 미확인 문구
    stale = []
    for slug, pats in (('festivarena-2014', ['디스크 번호 미확인', '비밀 고정 카메라']), ('thirty30fifty50', ['수록 내용은 공식 페이지 요약에서 확인하지 못함', '디스크 번호 미확인', '트랙 번호 미확정', '독립 트랙인지 미확인']),
                       ('new-mikke-2021', ['디스크 번호 미확인']), ('samenai-2016', ['2CD 수록 내용은 공식 페이지 요약에 없음', 'UPXH-1431', '트랙 번호 미확정', '독립 트랙인지 미확인', '12 또는 13'])):
        await pg.goto(U('spitz/videos/%s/index.html' % slug)); await pg.wait_for_timeout(40)
        body = await pg.evaluate("()=>document.querySelector('main').textContent")
        stale += [(slug, p_) for p_ in pats if p_ in body]
    ok('LIVE CD로 바뀐 옛 미확인 문구 없음(디스크 번호 미확인·2CD 내용 미확인 등)', not stale, str(stale))


async def v603(b, pg):
    """v6.0.3 — 운영자 직접 검증 1차 자료(정식 발매 CD 원본 추출·공식 부클릿): 트랙별 재생 시간·디스크 합계·SE 번호·옛 앵커·재생 시간 내보내기·곡 카드"""
    V = {v['slug']: v for v in LIVE['videos']}
    C = {c['id']: c for c in LIVE['concerts']}
    CDS = [(v, cd) for v in LIVE['videos'] for cd in v.get('cds', [])]
    TR = [(v, cd, t) for v, cd in CDS for t in cd['tracks']]
    want = {('jamboree-2009', 'cd1'): '60:39', ('jamboree-2009', 'cd2'): '40:41', ('togemaru-20102011', 'cd1'): '40:31', ('togemaru-20102011', 'cd2'): '44:17',
            ('festivarena-2014', 'cd1'): '74:14', ('festivarena-2014', 'cd2'): '46:50', ('samenai-2016', 'cd1'): '51:57', ('samenai-2016', 'cd2'): '51:46',
            ('thirty30fifty50', 'cd1'): '73:13', ('thirty30fifty50', 'cd2'): '50:17', ('nekochigura-2020', 'cd1'): '50:19', ('nekochigura-2020', 'cd2'): '40:25',
            ('new-mikke-2021', 'cd1'): '66:53', ('new-mikke-2021', 'cd2'): '53:18', ('yasashii-spitz-obihiro', 'cd1'): '60:50'}
    got = {(v['slug'], cd['id']): cd['runtime'] for v, cd in CDS}
    badsum = [(v['slug'], cd['id']) for v, cd in CDS if cd['durationTotal'] != sum(t['duration'] for t in cd['tracks']) or cd['runtime'] != '%d:%02d' % divmod(cd['durationTotal'], 60)]
    ok('디스크별 재생 시간 15건 = 트랙별 시간 합계(MM:SS)', got == want and not badsum, str([k for k in want if got.get(k) != want[k]] + badsum))
    nodur = [t['trackId'] for v, cd, t in TR if not isinstance(t.get('duration'), int) or t['duration'] <= 0 or t.get('durationText') != '%d:%02d' % divmod(t['duration'], 60)]
    ok('트랙 %d개 전부 재생 시간(초 정수 · MM:SS 표시) · 전체 %d초' % (len(TR), sum(t['duration'] for _, _, t in TR)), len(TR) == 185 and not nodur and sum(t['duration'] for _, _, t in TR) == 48370, str(nodur[:4]))
    # 운영자 입력 JSON과 대조 — 스크린샷 대조로 정정한 1건만 다름
    OP = ROOT / '_private/research_inputs/v603/operator_live_cd_data.json'
    if OP.exists():
        op = {(t['videoSlug'], t['discId'], t['trackNo']): t['durationSeconds'] for d in json.loads(OP.read_text(encoding='utf-8'))['discs'] for t in d['tracks']}
        diff = sorted(k for v, cd, t in TR for k in [(v['slug'], cd['id'], t['discTrack'])] if op.get(k) != t['duration'])
        ok('운영자 입력 데이터와 재생 시간 대조: 184건 일치 · 1건(NEW MIKKE CD 2-12 ブービー) 스크린샷 값 2:52로 정정',
           diff == [('new-mikke-2021', 'cd2', 12)] and V['new-mikke-2021']['cds'][1]['tracks'][11]['duration'] == 172 and V['new-mikke-2021']['cds'][1]['tracks'][11]['durationFix']['input'] == 292, str(diff))
    else:
        ok('운영자 입력 데이터(연구본 전용)는 공개본에 없음', not (ROOT / '_private').exists())
    st = [V[k]['cdSet'] for k in V if V[k].get('cds')]
    ok('작품별 재생 시간 분리(본편 공연곡 + 보너스 + 입장 SE = 합계) · 보너스 6곡 · SE 2개',
       all(x['durationMain'] + x['durationBonus'] + x['durationSE'] == x['durationTotal'] for x in st) and sum(x['bonusTotal'] for x in st) == 6 and sum(x['seTotal'] for x in st) == 2
       and sum(x['durationSE'] for x in st) == 98 + 87 and sum(x['trackTotal'] for x in st) == 185 and sum(x['songTotal'] for x in st) == 183)
    se = [t for v, cd, t in TR if t['kind'] == 'se']
    ok('입장 SE: 醒めない CD 1-01(1:38, 파일 태그 イントロ) · THIRTY CD 1-01(1:27, Opening SE) — 독립 트랙, 공연 녹음 아님',
       [(t['trackId'], t['duration'], t.get('fileTitle'), t['independentTrack'], t.get('perf')) for t in se] == [('samenai-2016/cd1/01', 98, 'イントロ', True, None), ('thirty30fifty50/cd1/01', 87, 'Opening SE', True, None)])
    tg = V['togemaru-20102011']['cds']
    ok('외부 재생 시간 따로 보존(とげまる 40:39·44:26 / 猫ちぐら 50:21·40:30 / NEW MIKKE 66:59·53:21) — 소장 합계를 바꾸지 않음',
       [(c['runtime'], c['runtimeExternal'], c['runtimeDiff']) for c in tg] == [('40:31', '40:39', -8), ('44:17', '44:26', -9)]
       and [c['runtimeExternal'] for c in V['nekochigura-2020']['cds'] + V['new-mikke-2021']['cds']] == ['50:21', '40:30', '66:59', '53:21'])
    bk = sorted({t['concert'] for v, cd, t in TR if t.get('concert')})
    ok('LIVE CD 공연 %d건: 근거에 공식 부클릿 확인 추가 · 날짜·공연장 그대로(ゲネプロ 녹음일은 여전히 없음)' % len(bk),
       len(bk) == 12 and all('booklet' in C[c]['evidence'] for c in bk) and C['c-mikke-genepro-kodaira']['date'] is None and C['c2016-09-13-chiba-bunka']['date'] == '2016-09-13')
    # 화면: CD 머리 「13 Tracks · 51:57」, 트랙별 시간 = 데이터, 시간 열 오른쪽 정렬
    bad, align = [], []
    for slug in ('samenai-2016', 'thirty30fifty50', 'new-mikke-2021', 'yasashii-spitz-obihiro', 'jamboree-2009', 'togemaru-20102011', 'festivarena-2014', 'nekochigura-2020'):
        await pg.goto(U('spitz/videos/%s/index.html' % slug)); await pg.wait_for_timeout(60)
        for cd in V[slug]['cds']:
            r = await pg.evaluate("(i)=>{const p=document.getElementById('disc-'+i);return [p.querySelector('.subhead small').textContent.trim(),[...p.querySelectorAll('ol.cdlist>li .dur')].map(x=>x.textContent)]}", cd['id'])
            if r[0] != '%d Tracks · %s' % (cd['trackCount'], cd['runtime']) or r[1] != [t['durationText'] for t in cd['tracks']]:
                bad.append((slug, cd['id'], r[0]))
        tab = await pg.evaluate("()=>{const t=document.getElementById('tab-cd1');if(t)t.click();const p=document.getElementById('disc-cd1');const d=[...p.querySelectorAll('.dur')].map(x=>{const r=x.getBoundingClientRect();return [Math.round(r.right),Math.round(r.left)]});"
                                "const tt=[...p.querySelectorAll('ol.cdlist>li .t')].map(x=>Math.round(x.getBoundingClientRect().right));return [new Set(d.map(x=>x[0])).size,Math.min(...d.map(x=>x[1]))>=Math.max(...tt)-1]}")
        if tab != [1, True]:
            align.append((slug, tab))
    ok('LIVE CD 화면: CD 머리 「NN Tracks · MM:SS」 · 트랙별 재생 시간 185개 = 데이터', not bad, str(bad[:3]))
    ok('재생 시간 열: 오른쪽 끝 정렬(곡명 칸과 겹치지 않음)', not align, str(align[:3]))
    for w in (320, 390):
        await pg.set_viewport_size({'width': w, 'height': 900})
        await pg.goto(U('spitz/videos/thirty30fifty50/index.html')); await pg.wait_for_timeout(80)
        ov = await pg.evaluate("()=>[document.documentElement.scrollWidth-document.documentElement.clientWidth,[...document.querySelectorAll('#disc-cd1 .dur')].every(x=>x.getBoundingClientRect().right<=document.documentElement.clientWidth+1)]")
        ok('모바일 %dpx: LIVE CD 재생 시간 열 화면 안 · 가로 넘침 없음' % w, ov == [0, True], str(ov))
    await pg.set_viewport_size({'width': 1280, 'height': 900})
    # 옛 앵커: v6.0.2 곡순 앵커(cd1-o01 …)·SE 앵커(cd1-se)는 새 번호 트랙 안에
    await pg.goto(U('spitz/videos/samenai-2016/index.html')); await pg.wait_for_timeout(60)
    la = await pg.evaluate("()=>['cd1-se','cd1-o01','cd1-o12'].map(i=>{const e=document.getElementById(i);return e?e.closest('li').id:null})")
    await pg.goto(U('spitz/videos/thirty30fifty50/index.html')); await pg.wait_for_timeout(60)
    lb = await pg.evaluate("()=>['cd1-se','cd1-o01','cd1-o16','cd-26','cd-27'].map(i=>{const e=document.getElementById(i);return e?e.closest('li').id:null})")
    ok('옛 앵커 호환: 醒めない cd1-se → cd1-01 · cd1-o01 → cd1-02 · cd1-o12 → cd1-13 / THIRTY cd1-o16 → cd1-17 · cd-26 → cd2-10',
       la == ['cd1-01', 'cd1-02', 'cd1-13'] and lb == ['cd1-01', 'cd1-02', 'cd1-17', 'cd2-10', 'cd2-11'], str(la + lb))
    # 재생 시간 포함 내보내기(파일 이름용 목록과 분리)
    await pg.goto(U('spitz/videos/samenai-2016/index.html')); await pg.wait_for_timeout(60)
    async with pg.expect_download() as dl:
        await pg.click('[data-txt-target="cd-text-dur"]')
    d = await dl.value
    t = pathlib.Path(await d.path()).read_text(encoding='utf-8')
    plain = await pg.evaluate("()=>document.getElementById('cd-text-cd1').textContent")
    ok('재생 시간 포함 TXT(SPHILATZ_<slug>_live-cd_duration.txt): 곡 줄 + 탭 + MM:SS · 합계 줄 / 기본 목록에는 시간 없음',
       d.suggested_filename == 'SPHILATZ_samenai-2016_live-cd_duration.txt' and '01 SUGINAMI MELODY（入場SE）\t1:38' in t.splitlines()
       and '02 みなと [Live at 千葉県文化会館, 2016／09／13]\t4:36' in t.splitlines() and '[LIVE CD 1] 13 Tracks · 51:57' in t and t.strip().splitlines()[-1].startswith('합계 1:43:43')
       and '\t' not in plain and '02 みなと [Live at 千葉県文化会館, 2016／09／13]' in plain.splitlines(), d.suggested_filename)
    await pg.goto(U('spitz/videos/new-mikke-2021/index.html')); await pg.wait_for_timeout(60)
    bb = await pg.evaluate("()=>{const l=document.getElementById('cd2-12');return [l.querySelector('.dur').textContent,document.querySelector('#disc-cd2 .subhead small').textContent.trim()]}")
    ok('NEW MIKKE CD 2-12 ブービー 2:52 · CD 2 = 12 Tracks · 53:18', bb == ['2:52', '12 Tracks · 53:18'], str(bb))
    # 곡 카드: 번호가 바뀐 CD 1 트랙(SE 다음 02부터) 연결과 재생 시간 — 카드 수는 늘지 않음
    SONGS = {x['id']: x for x in json.loads((ROOT / 'data/songs/spitz.json').read_text(encoding='utf-8'))['songs']}
    idx = LVR.song_index(LIVE)
    chk = []
    for slug in ('samenai-2016', 'thirty30fifty50'):
        for t in V[slug]['cds'][0]['tracks']:
            if t['kind'] != 'song' or not t.get('song'):
                continue
            h = SONGS[t['song']].get('home') or {}
            home = ('spitz/singles/%s/index.html' % h['single']) if h.get('single') else ('spitz/albums/%s/index.html' % h.get('release'))
            await pg.goto(U(home)); await pg.wait_for_timeout(30)
            subs = await pg.evaluate("([a,s])=>{const e=document.getElementById(a);return e?[...e.querySelectorAll('.rel-live a.rel-sub')].filter(x=>x.getAttribute('href').includes('/videos/'+s+'/')).map(x=>[x.getAttribute('href').split('#')[1],x.textContent]):null}", [h.get('anchor'), slug])
            if not subs or not any(a_ == t['id'] and ('Track %s' % t['label']) in tx and t['durationText'] in tx for a_, tx in subs):
                chk.append((slug, t['title'], subs))
    ok('곡 카드: 醒めない·THIRTY CD 1 곡 28개가 새 트랙 번호(02~)·재생 시간으로 연결 · 카드 %d장 그대로' % sum(len(r) for r in idx.values()),
       not chk and sum(len(r) for r in idx.values()) == 441, str(chk[:2]))
    await pg.goto(U('spitz/videos/festivarena-2014/index.html')); await pg.wait_for_timeout(50)
    body = await pg.evaluate("()=>document.getElementById('live-cd').textContent")
    ok('LIVE CD 근거 표기: 정식 발매 실물 음반 확인 · 공식 부클릿 확인 · 내부 운영자 문구 미노출 (AG-04 R1 편집 정책)',
       '정식 발매 실물 음반 확인' in body and '공식 부클릿 확인' in body and '운영자' not in body and '운영자 소장 목록' not in body)


async def v604(b, pg):
    """v6.0.4 — 재킷 신규 2장(인디 ヒバリのこころ · RECYCLE) · 교체 4장(CYCLE HIT 2작품 × 2006 초회판·2017 리마스터)"""
    import hashlib
    from PIL import Image
    COV = json.loads((ROOT / 'data/covers/spitz-covers.json').read_text(encoding='utf-8'))
    A = {a['key']: a for a in COV['assets']}
    W = {w['id']: w for w in DATA['works']}
    keys = ['hibari-no-kokoro-indies', 'recycle-greatest-hits', 'cyclehit-1991-1997', 'cyclehit-1997-2005', 'cyclehit-1991-1997-2017', 'cyclehit-1997-2005-2017']
    want = {'hibari-no-kokoro-indies': ('5f2054884f80', [298, 300]), 'recycle-greatest-hits': ('8c235644833e', [979, 1000]), 'cyclehit-1991-1997': ('834145c9326b', [600, 592]),
            'cyclehit-1997-2005': ('8f6358f8c306', [600, 591]), 'cyclehit-1991-1997-2017': ('606a9d2be8a7', [800, 810]), 'cyclehit-1997-2005-2017': ('01fa6cda1ebe', [800, 810])}
    bad = [k for k in keys if k not in A or A[k]['sha256'][:12] != want[k][0] or A[k]['size'] != want[k][1]
           or hashlib.sha256((ROOT / 'assets/covers/spitz' / A[k]['display']['hd']).read_bytes()).hexdigest() != A[k]['sha256']]
    ok('재킷 6장: 첨부 원본 해시·크기 = 자산 목록 = hd 파일(원본 바이트 그대로)', not bad, str(bad))
    lst = {k: Image.open(ROOT / 'assets/covers/spitz' / A[k]['display']['list']).size for k in keys}
    badl = [k for k in keys if max(lst[k]) > 480 or (max(A[k]['size']) > 480 and max(lst[k]) != 480) or (max(A[k]['size']) <= 480 and list(lst[k]) != A[k]['size'])
            or abs(lst[k][0] / lst[k][1] - A[k]['size'][0] / A[k]['size'][1]) > .01 or A[k]['display'].get('listFrom') != A[k]['sha256']]
    ok('목록용 파생 이미지: 새 원본에서 다시 생성(listFrom = 원본 해시) · 비율 유지 · 확대 없음(ヒバリのこころ 298×300 그대로)', not badl, str({k: lst[k] for k in badl}))
    ok('교체 이력: CYCLE HIT 2006판 2장은 같은 키로 원본만 교체(이전 v5.6 원본 기록 보존) · 자산 86장',
       all(A[k].get('replaced') and A[k]['replaced'][0]['original'].startswith('v56/') for k in ('cyclehit-1991-1997', 'cyclehit-1997-2005')) and COV['total'] == len(COV['assets']) == 86)
    ed = {k: next(e for e in W[k]['editions'] if e['id'] == k + '-2017') for k in ('cyclehit-1991-1997', 'cyclehit-1997-2005')}
    ok('판본 연결: 오리지널 2006 = 작품 재킷 · 2017 리마스터 = 에디션 재킷(서로 다른 이미지, 둘 다 고해상도)',
       all(W[k]['coverLarge'] == 'hd/%s.jpg' % k and ed[k]['coverLarge'] == 'hd/%s-2017.jpg' % k and ed[k]['cover'] == 'list/%s-2017.webp' % k and ed[k]['coverQuality'] == 'high'
           and A[k]['sha256'] != A[k + '-2017']['sha256'] for k in ed))
    old = [f for f in ('cyclehit-1991-1997.jpg', 'cyclehit-1991-1997-2017.jpg', 'cyclehit-1997-2005.jpg', 'cyclehit-1997-2005-2017.jpg', 'hd/cyclehit-1991-1997.webp', 'hd/cyclehit-1997-2005.webp')
           if (ROOT / 'assets/covers/spitz' / f).exists()]
    js = (ROOT / 'assets/data/spitz-discography.js').read_text(encoding='utf-8')
    ok('예전 저화질·이전 형식 재킷 파일이 남지 않음(데이터·스크립트 데이터도 새 경로)', not old and '"cyclehit-1991-1997-2017.jpg"' not in js and '"cyclehit-1997-2005-2017.jpg"' not in js and 'hd/cyclehit-1991-1997.webp' not in js, str(old))
    # 인디 미니 앨범 ↔ 동명 싱글 재킷 혼동 없음
    s1 = next(x for x in SINGLES if x['id'] == 'single-01')
    def px(p):
        return list(Image.open(ROOT / 'assets/covers/spitz' / p).convert('L').resize((64, 64)).getdata())
    a_, b_ = px(W['hibari-no-kokoro-indies']['coverLarge']), px(s1['coverLarge'])
    mse = sum((x - y) ** 2 for x, y in zip(a_, b_)) / len(a_)
    ok('인디 미니 앨범 「ヒバリのこころ」 재킷 ≠ 1991 싱글 재킷(평균제곱오차 %.0f) · 저해상도 표시(coverQuality low)' % mse,
       mse > 500 and W['hibari-no-kokoro-indies']['coverQuality'] == 'low' and A['hibari-no-kokoro-indies']['quality'] == 'low' and s1['coverAsset'] == 'single-01')
    ok('테마: 회색 자리표시 색 대신 재킷 색감(인디 ヒバリ 청색 · RECYCLE 적색)', W['hibari-no-kokoro-indies']['theme']['accent'] == '#3B5A96' and W['recycle-greatest-hits']['theme']['accent'] == '#C23B2A')
    # 화면: 상세 상단·재킷 전환·카드·관련 카드·검색·라이트/다크·모바일
    issues = []
    for w_, theme in ((1280, 'light'), (390, 'dark'), (320, 'light')):
        p2 = await b.new_page(viewport={'width': w_, 'height': 900}, color_scheme=theme)
        for rid in ('hibari-no-kokoro-indies', 'recycle-greatest-hits', 'cyclehit-1991-1997', 'cyclehit-1997-2005'):
            await p2.goto(U('spitz/albums/%s/index.html' % rid)); await p2.wait_for_timeout(120)
            r = await p2.evaluate("()=>{const i=document.querySelector('.cover--hero img');return i?[i.getAttribute('src').split('/').slice(-2).join('/'),i.complete&&i.naturalWidth>0,document.documentElement.scrollWidth-document.documentElement.clientWidth]:null}")
            if not r or r[0] != W[rid]['coverLarge'] or not r[1] or r[2] != 0:
                issues.append((w_, theme, rid, r))
            if W[rid].get('editions'):
                await p2.click('[data-cover-src*="-2017"]'); await p2.wait_for_timeout(150)
                r2 = await p2.evaluate("()=>{const i=document.querySelector('.cover--hero img');return [i.getAttribute('src').split('/').slice(-2).join('/'),i.naturalWidth,document.querySelector('[data-cover-switch] figcaption').textContent]}")
                await p2.click('[data-cover-src]:not([data-cover-src*="-2017"])'); await p2.wait_for_timeout(150)
                r3 = await p2.evaluate("()=>{const i=document.querySelector('.cover--hero img');return [i.getAttribute('src').split('/').slice(-2).join('/'),i.naturalWidth]}")
                if r2[0] != 'hd/%s-2017.jpg' % rid or r2[1] != 800 or '2017' not in r2[2] or r3 != ['hd/%s.jpg' % rid, 600]:
                    issues.append((w_, theme, rid, 'switch', r2, r3))
        await p2.goto(U('spitz/discography/index.html')); await p2.wait_for_timeout(250)
        cards = await p2.evaluate("(ids)=>ids.map(i=>{const im=document.querySelector('article[data-album=\"'+i+'\"] .cover img');return im?[im.getAttribute('src').split('/').slice(-2).join('/'),im.naturalWidth>0]:null})", ['hibari-no-kokoro-indies', 'recycle-greatest-hits', 'cyclehit-1991-1997', 'cyclehit-1997-2005'])
        cards = await p2.evaluate("async(ids)=>{const out=[];for(const i of ids){const im=document.querySelector('article[data-album=\"'+i+'\"] .cover img');if(!im){out.push(null);continue}"
                                  "im.loading='eager';let ok=true;try{await im.decode()}catch(e){ok=false}out.push([im.getAttribute('src').split('/').slice(-2).join('/'),ok&&im.naturalWidth>0])}return out}",
                                  ['hibari-no-kokoro-indies', 'recycle-greatest-hits', 'cyclehit-1991-1997', 'cyclehit-1997-2005'])
        if cards != [[W[k]['cover'], True] for k in ('hibari-no-kokoro-indies', 'recycle-greatest-hits', 'cyclehit-1991-1997', 'cyclehit-1997-2005')]:
            issues.append((w_, theme, 'cards', cards))
        await p2.close()
    ok('상세 상단·재킷 전환(오리지널 2006 ↔ 2017 리마스터)·카드 목록: 새 재킷 표시 — 1280 라이트 · 390 다크 · 320 라이트, 가로 넘침 없음', not issues, str(issues[:3]))
    await pg.goto(U('spitz/discography/index.html')); await pg.wait_for_timeout(200)
    await pg.fill('#disco-q', 'RECYCLE'); await pg.wait_for_timeout(300)
    sr = await pg.evaluate("()=>[...document.querySelectorAll('#disco-out article.card')].filter(a=>a.dataset.album==='recycle-greatest-hits').map(a=>{const i=a.querySelector('.cover img');return i?i.getAttribute('src').split('/').slice(-2).join('/'):null})")
    ok('검색 결과 카드에도 새 재킷(RECYCLE)', sr == [W['recycle-greatest-hits']['cover']], str(sr))
    rel = []
    for page, wid in (('spitz/singles/single-01/index.html', 'hibari-no-kokoro-indies'), ('spitz/albums/hoshi-no-kakera/index.html', 'cyclehit-1991-1997'), ('spitz/albums/fake-fur/index.html', 'recycle-greatest-hits')):
        await pg.goto(U(page)); await pg.wait_for_timeout(80)
        srcs = await pg.evaluate("(id)=>[...document.querySelectorAll('a[href*=\"/'+id+'/\"] img')].map(i=>i.getAttribute('src').split('/').slice(-2).join('/'))", wid)
        rel.append((page.split('/')[2], wid, srcs))
    ok('관련 작품 카드: 새 재킷 경로(싱글 ヒバリのこころ → 인디 미니 앨범 · 星のかけら → CYCLE HIT 1991-1997 · フェイクファー → RECYCLE)', all(s_ and all(x in (W[w2]['cover'], W[w2]['coverLarge']) for x in s_) for _, w2, s_ in rel), str(rel))
    await pg.goto(U('spitz/albums/recycle-greatest-hits/index.html')); await pg.wait_for_timeout(80)
    t = await pg.inner_text('main')
    ok('RECYCLE 재킷 거울 문자 해설(기본 정보·제작 이야기)', '거울 문자' in t and 'ZTIPS' in t and t.count('좌우로 뒤집은') >= 2)


async def main():
    from playwright.async_api import async_playwright
    _ensure_server()
    exe = sys.argv[sys.argv.index('--chrome') + 1] if '--chrome' in sys.argv else None
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=exe, args=['--no-sandbox']) if exe else await p.chromium.launch()
        # 1. 모든 페이지 × 폭 × 테마: 스크립트 오류, 가로 넘침 (동일 뷰포트·테마 컨텍스트 재사용으로 전수 검사 유지 + 실행 효율화)
        for w in (320, 360, 390, 768, 1024, 1280, 1600):
            for theme in ('light', 'dark'):
                pg = await b.new_page(viewport={'width': w, 'height': 900}, color_scheme=theme)
                errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)))
                for page in PAGES:
                    errs.clear()
                    await pg.goto(U(page), wait_until='domcontentloaded'); await pg.wait_for_timeout(120)
                    sw = await pg.evaluate('document.documentElement.scrollWidth')
                    th = await pg.evaluate('document.documentElement.dataset.theme')
                    ok(f'{page} {w}px {theme}', not errs and sw <= w and th == theme, f'scrollWidth={sw} theme={th} {errs[:1]}')
                await pg.close()
        # 1-b. 글꼴: 외부 웹폰트 요청 0건, 세리프 계열 지정 0건
        pg = await b.new_page(viewport={'width': 1280, 'height': 900})
        reqs = []
        pg.on('request', lambda r: reqs.append(r.url))
        for page in PAGES:
            reqs.clear()
            await pg.goto(U(page), wait_until='domcontentloaded'); await pg.wait_for_timeout(150)
            ext = [u for u in reqs if re.search(r'fonts\.(googleapis|gstatic)|\.(woff2?|ttf|otf)(\?|$)', u)]
            serif = await pg.evaluate('''()=>{const bad=new Set();document.querySelectorAll('body *').forEach(e=>{const f=getComputedStyle(e).fontFamily.replace(/sans-serif/gi,'');if(/serif|mincho|明朝|myeongjo|batang|바탕/i.test(f))bad.add(e.tagName+'.'+e.className)});return [...bad].slice(0,5)}''')
            ok(f'{page} 웹폰트 요청 없음·세리프 없음', not ext and not serif, f'{ext[:1]} {serif}')
            bold = await pg.evaluate('''()=>{let t=0,b=0;document.querySelectorAll('main *').forEach(e=>{if(!e.childNodes.length||(e.checkVisibility&&!e.checkVisibility()))return;const own=[...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent.trim()).join('');if(!own)return;t+=own.length;if(+getComputedStyle(e).fontWeight>=600)b+=own.length});return [t,b]}''')
            ok(f'{page} 굵은 글씨 비율', bold[0] == 0 or bold[1] / bold[0] <= .30, f'{bold[1]}/{bold[0]}자 = {bold[1]/max(bold[0],1):.0%}')
            unmarked = await pg.evaluate('''()=>{const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n,c=[];while(n=w.nextNode()){const t=n.textContent;if(!/[\u4e00-\u9fff]/.test(t))continue;const el=n.parentElement;if(el.closest('script,style,noscript'))continue;const l=(el.closest('[lang]')||{}).lang;if(l!=='ja')c.push(t.trim().slice(0,12))}return c}''')
            wrongfam = await pg.evaluate('''()=>{const r=[];document.querySelectorAll('body *').forEach(e=>{const own=[...e.childNodes].some(n=>n.nodeType===3&&/[\u3040-\u30ff\u4e00-\u9fff]/.test(n.textContent));if(!own||e.closest('script,style,noscript'))return;const l=(e.closest('[lang]')||{}).lang;const f=getComputedStyle(e).fontFamily;if(l==='ja'&&!/Meiryo/.test(f))r.push(e.tagName+'.'+e.className);if(l==='ko'&&!/Malgun/.test(f))r.push('ko:'+e.tagName+'.'+e.className)});return [...new Set(r)].slice(0,6)}''')
            ok(f'{page} 언어별 글꼴 지정(ja→Meiryo, ko→Malgun 우선)', not wrongfam, str(wrongfam))
            results.append(('INFO' if unmarked else 'PASS', f'{page} 한자 lang="ja" 표시', f'미표시 {len(unmarked)}건 {unmarked[:4]}'))
        await pg.close()
        # 1-c. Verdana 폭 여유 시험: 실제 Verdana가 없어 글자 간격을 +0.06em 늘려 가장 좁은 폭에서 넘침 확인
        for w in (320, 360):
            pg = await b.new_page(viewport={'width': w, 'height': 800})
            for page in PAGES:
                await pg.goto(U(page), wait_until='domcontentloaded'); await pg.wait_for_timeout(120)
                await pg.add_style_tag(content=':lang(en),:lang(en) *,.chip,.btn,.seg button,.eyebrow,.type,.date{letter-spacing:.06em!important}')
                await pg.wait_for_timeout(60)
                sw = await pg.evaluate('document.documentElement.scrollWidth')
                wrapped = await pg.evaluate('''()=>[...document.querySelectorAll('.brand b,.site-nav a,.chip,.seg button,.btn')].filter(e=>{if(!e.offsetParent)return false;const r=document.createRange();r.selectNodeContents(e);const rs=[...r.getClientRects()].filter(x=>x.width>1&&x.height>1);if(!rs.length)return false;const fs=parseFloat(getComputedStyle(e).fontSize);const t0=Math.min(...rs.map(x=>x.top));return rs.some(x=>x.top-t0>fs*.9)}).map(e=>e.textContent.trim().slice(0,12))''')
                ok(f'{page} {w}px 헤더·버튼 줄바꿈 없음', not wrapped, str(wrapped))
                clipped = await pg.evaluate('''()=>[...document.querySelectorAll('.chip,.btn,.seg button,.card .title,.album-hero h1')].filter(e=>e.offsetParent&&e.scrollWidth>e.clientWidth+1).map(e=>e.textContent.trim().slice(0,20)).slice(0,4)''')
                ok(f'{page} {w}px 넓은 글꼴 가정', sw <= w and not clipped, f'scrollWidth={sw} 잘림={clipped}')
            await pg.close()
        # 1-d. 이 환경에서 실제로 쓰인 글꼴 (CDP) — 기록용
        pg = await b.new_page(viewport={'width': 1280, 'height': 900})
        await pg.goto(U('design/components.html')); await pg.wait_for_timeout(300)
        cdp = await pg.context.new_cdp_session(pg)
        await cdp.send('DOM.enable'); await cdp.send('CSS.enable')
        doc = await cdp.send('DOM.getDocument', {'depth': -1})
        for sel in ('[data-font-sample="ko"]', '[data-font-sample="ja"]', '[data-font-sample="en"]', '#fonttest tbody tr:last-child td:last-child', '.brand'):
            q = await cdp.send('DOM.querySelector', {'nodeId': doc['root']['nodeId'], 'selector': sel})
            if q.get('nodeId'):
                f = await cdp.send('CSS.getPlatformFontsForNode', {'nodeId': q['nodeId']})
                FONT_REPORT.append((sel, ', '.join('%s(%d)' % (x['familyName'], x['glyphCount']) for x in f['fonts'])))
        await pg.close()
        ctx = await b.new_context(viewport={'width': 1280, 'height': 900})
        pg = await ctx.new_page()
        # 2. 테마 전환 및 페이지 간 유지 (FOUC 방지: 첫 페인트 전에 data-theme 존재)
        await pg.goto(H('index.html'), wait_until='load')
        await pg.click('[data-theme-toggle]'); await pg.wait_for_timeout(100)
        t1 = await pg.evaluate('document.documentElement.dataset.theme')
        await pg.goto(H('spitz/index.html'), wait_until='load')
        t2 = await pg.evaluate('document.documentElement.dataset.theme')
        ok('테마 전환·유지(http)', t1 == t2 and t1 in ('light', 'dark'), f'{t1}→{t2}')
        # 3. 메인: 표시 아티스트(visible) — Modern Editorial 2열 대문
        await pg.goto(U('index.html')); await pg.wait_for_timeout(200)
        names = await pg.eval_on_selector_all('#artists .plate-name', 'els=>els.map(e=>e.textContent.trim())')
        exp_names = [a['name'] for a in ARTISTS['artists'] if a.get('visible')]
        ok('메인 아티스트 %d팀(등록부 visible)' % len(exp_names), names == exp_names and names[0] == 'スピッツ', str(names))
        body = await pg.inner_text('body')
        ok('조용필·The Beatles 비노출', '조용필' not in body and 'Beatles' not in body)
        ok('개인 열람용 문구 없음', '개인 열람용' not in (await pg.content()))
        # 4. 디스코그래피 (안 A: spitz/discography/index.html)
        await pg.goto(U('spitz/discography/index.html')); await pg.wait_for_timeout(250)
        ok('디스코그래피 정규 18장 카드 존재', await pg.eval_on_selector_all('#disco-out article.card[data-album]', 'e=>e.filter(x=>x.querySelector(".type")&&x.querySelector(".type").textContent.includes("Studio Album")).length') == 18)
        counts = await pg.eval_on_selector_all('#disco-cats .chip', 'els=>els.map(e=>e.textContent)')
        ok('카테고리 칩/개수 = 데이터', counts == EXP_CHIPS, f'{counts} / 기대 {EXP_CHIPS}')
        st = await pg.evaluate('window.SPHILATZ_STATS()')
        ok('집계 함수 = 데이터 계산', st == EXP, f'{st}')
        stxt = await pg.inner_text('#disco-stats')
        shown_stats = await pg.evaluate("Object.fromEntries([...document.querySelectorAll('#disco-stats [data-stat]')].map(b=>[b.dataset.stat,+b.textContent]))")
        ok('수록 현황 표시 숫자(음반·싱글·영상·에디션·고유 곡·수록곡 항목·상세 페이지)', shown_stats == {'works': EXP['works'], 'singles': EXP['singles'], 'videos': EXP['videos'], 'editions': EXP['editions'],
           'songs': EXP['songs'], 'items': EXP['trackItems'], 'pages': EXP['pages']}, stxt.replace('\n', ' '))
        ok('표시 개수 문구', ('%d / %d' % (len(VIS), len(VIS))) in await pg.inner_text('#disco-count'), await pg.inner_text('#disco-count'))
        hidden = [c['id'] for c in DATA['categories'] if not c['enabled']]
        shown_cats = await pg.eval_on_selector_all('#disco-cats [data-cat]', 'e=>e.map(x=>x.dataset.cat)')
        ok('미사용 카테고리 숨김', not set(hidden) & set(shown_cats), f'숨김 {hidden} / 표시 {shown_cats}')
        for cat, n in [(c['id'], sum(w['category'] == c['id'] for w in VIS)) for c in CATS]:
            await pg.click(f'#disco-cats [data-cat="{cat}"]'); await pg.wait_for_timeout(80)
            c = await pg.eval_on_selector_all('#disco-out article.card', 'e=>e.length')
            ok(f'필터 {cat}', c == n, f'{c}개')
            if cat == 'cyclehit':
                ids = await pg.eval_on_selector_all('#disco-out article.card', 'e=>e.map(x=>x.dataset.album)')
                ok('RECYCLE은 CYCLE HIT에 없음', 'recycle-greatest-hits' not in ids, str(ids))
            if cat == 'other':
                ids = await pg.eval_on_selector_all('#disco-out article.card', 'e=>e.map(x=>x.dataset.album)')
                ok('Other Releases = RECYCLE', ids == ['recycle-greatest-hits'], str(ids))
        await pg.goto(U('spitz/index.html') + '#cyclehit'); await pg.wait_for_timeout(350)
        ok('해시로 카테고리 진입(Overview #cyclehit → Discography 호환 리다이렉트)', 'discography/index.html' in pg.url and await pg.eval_on_selector_all('#disco-out article.card', 'e=>e.length') == 5, pg.url)
        await pg.click('#disco-cats [data-cat="all"]'); await pg.wait_for_timeout(100)
        # v6.0.4: 재킷이 없던 2작품(RECYCLE·인디 ヒバリのこころ)도 실제 재킷 — 전체 목록에 대체 타일 없음
        ok('재킷 누락 없음(대체 타일 0 · RECYCLE·인디 ヒバリのこころ 실제 재킷)', await pg.eval_on_selector_all('#disco-out article.card .cover.is-empty', 'e=>e.length') == 0
           and await pg.eval_on_selector_all('article[data-album="recycle-greatest-hits"] .cover img, article[data-album="hibari-no-kokoro-indies"] .cover img', 'e=>e.length') == 2)
        body = await pg.inner_text('#disco-out')
        cands = [w['titleKoCandidate'] for w in DATA['works'] if w.get('titleKoCandidate')]
        ok('검토 전 한국어 제목 비표시', not any(c in body for c in cands), str([c for c in cands if c in body]))
        # 배열: 발매순 통합
        await pg.click('[data-arrange="chrono"]'); await pg.click('[data-sort="new"]'); await pg.wait_for_timeout(150)
        secs = await pg.eval_on_selector_all('#disco-out > section', 'e=>e.length')
        eras = await pg.eval_on_selector_all('#disco-out .era', 'e=>e.map(x=>x.textContent.trim())')
        order = await pg.eval_on_selector_all('#disco-out article.card', 'e=>e.map(x=>x.dataset.album)')
        exp_order = [w['id'] for w in sorted(VIS_W, key=lambda w: (w['date'], w.get('seq', 0)), reverse=True)]   # 싱글은 통합 목록에 섞지 않음
        ok('발매순 통합: 한 목록·연대 구분', secs <= 1 and len(eras) >= 4 and len(order) == EXP['works'], f'섹션 {secs}, 연대 {eras}, {len(order)}개')
        ok('발매순 통합: 날짜 내림차순', order[:3] == exp_order[:3] and order[-1] == exp_order[-1], f'{order[:3]}…{order[-1]}')
        await pg.click('[data-view="list"]'); await pg.wait_for_timeout(100)
        ok('발매순 통합 목록 행 수', await pg.eval_on_selector_all('#disco-out table.list tbody tr:not(.era-row)', 'e=>e.length') == EXP['works'])
        await pg.click('[data-view="grid"]')
        ph = await ctx.new_page(); await ph.goto(H('spitz/discography/index.html'), wait_until='load')
        await ph.wait_for_selector('#disco-out article.card', timeout=10000)
        await ph.click('[data-arrange="chrono"]'); await ph.wait_for_timeout(150)
        saved = await ph.evaluate("localStorage.getItem('sphilatz-disco-arrange')")
        pgx = await ctx.new_page(); await pgx.goto(H('spitz/discography/index.html'), wait_until='load')
        try:
            await pgx.wait_for_selector('#disco-out article.card', timeout=10000)
            await pgx.wait_for_function('document.querySelector(\'[data-arrange="chrono"]\').getAttribute("aria-pressed")==="true"', timeout=8000); kept = True
        except Exception:
            kept = False
        ok('배열 방식 기억(localStorage, http)', saved == 'chrono' and kept, f'저장값={saved} 새 페이지 반영={kept}'); await pgx.close(); await ph.close()
        await pg.click('[data-arrange="grouped"]'); await pg.wait_for_timeout(100)
        await pg.click('#disco-cats [data-cat="all"]')
        await pg.fill('#disco-q', '見知らぬ糸'); await pg.wait_for_timeout(250)
        m = await pg.eval_on_selector_all('#disco-out .match', 'e=>e.map(x=>x.textContent)')
        ok('수록곡 검색', len(m) == 1 and '見知らぬ糸' in m[0], str(m))
        await pg.fill('#disco-q', 'cycle hit 2017'); await pg.wait_for_timeout(250)
        ok('앨범명 검색(공백·대소문자 무시)', await pg.eval_on_selector_all('#disco-out article.card', 'e=>e.length') >= 2)
        await pg.fill('#disco-q', '없는앨범xyz'); await pg.wait_for_timeout(250)
        ok('검색 결과 없음 안내', await pg.is_visible('.empty'))
        await pg.fill('#disco-q', ''); await pg.wait_for_timeout(200)
        first_new = await pg.eval_on_selector('#disco-out article.card', 'e=>e.dataset.album')
        await pg.click('[data-sort="old"]'); await pg.wait_for_timeout(100)
        first_old = await pg.eval_on_selector('#disco-out article.card', 'e=>e.dataset.album')
        ok('정렬 전환', first_new == 'kettle' and first_old == 'spitz', f'{first_new}/{first_old}')
        await pg.click('[data-view="list"]'); await pg.wait_for_timeout(100)
        ok('목록 보기(카테고리별, 싱글 포함)', await pg.eval_on_selector_all('#disco-out table.list tbody tr:not(.era-row)', 'e=>e.length') == len(VIS))
        await pg.click('[data-view="grid"]')
        src0 = await pg.eval_on_selector('article[data-album="hachimitsu"] [data-card-cover] img', 'e=>e.getAttribute("src")')
        await pg.click('article[data-album="hachimitsu"] .ed button:nth-child(2)'); await pg.wait_for_timeout(100)
        src1 = await pg.eval_on_selector('article[data-album="hachimitsu"] [data-card-cover] img', 'e=>e.getAttribute("src")')
        ok('카드 기념반 재킷 전환', src0 != src1 and '30th' in src1, src1)
        cards_ = await pg.eval_on_selector_all('#disco-out article.card[data-album]', 'e=>e.map(x=>[x.dataset.album,(x.querySelector("a")||{}).href||""])')
        exp_pages = {w['id']: w['page'] for w in VIS}
        badc = [a for a, h in cards_ if not (h.startswith('file:') and h.endswith(exp_pages.get(a, '#')))]
        ok('v5.6 표시 작품 전부(음반 %d·싱글 %d) → 로컬 상세 페이지' % (EXP['works'], EXP['singles']), len(cards_) == len(VIS) and not badc, str(badc[:4]))
        await pg.click('#disco-cats [data-cat="singles"]'); await pg.wait_for_timeout(120)
        fmt_n = {}
        for f_ in ('digital', 'cd', 'all'):
            await pg.click(f'[data-fmt="{f_}"]'); await pg.wait_for_timeout(100)
            fmt_n[f_] = await pg.eval_on_selector_all('#disco-out article.card', 'e=>e.length')
        nd = sum(1 for x in SINGLES if x['digitalOnly'])
        ok('싱글 형태 필터(디지털 %d · CD %d · 전체 %d)' % (nd, len(SINGLES) - nd, len(SINGLES)), fmt_n == {'digital': nd, 'cd': len(SINGLES) - nd, 'all': len(SINGLES)}, str(fmt_n))
        await pg.click('#disco-cats [data-cat="all"]'); await pg.wait_for_timeout(100)
        ok('kettle 카드 → 로컬 v5 페이지', 'spitz/albums/kettle/index.html' in (await pg.eval_on_selector('article[data-album="kettle"] a', 'e=>e.href')))
        # 5. kettle 상세
        await pg.goto(U('spitz/albums/kettle/index.html')); await pg.wait_for_timeout(250)
        ids = await pg.eval_on_selector_all('article[id^="track-"]', 'e=>e.map(x=>x.id)')
        ok('곡 앵커 track-01~13', ids == [f'track-{i:02d}' for i in range(1, 14)])
        for sid in ('overview', 'tracks', 'songs', 'editions', 'live', 'sources'):
            ok(f'기존 섹션 ID #{sid}', await pg.query_selector('#' + sid) is not None)
        ok('정보 표 정렬(항목 가운데·값 왼쪽)', await pg.evaluate("getComputedStyle(document.querySelector('.info-table th')).textAlign==='center'&&getComputedStyle(document.querySelector('.info-table td')).textAlign==='left'"))
        ok('Studio Album 표기', 'Studio Album 18' in await pg.inner_text('.album-hero') and not re.search(r'ORIGINAL ALBUM|Original Album', await pg.content(), re.I))
        nk = sum(1 for v in SHOWN if v['slug'] == 'kettle')
        ok(f'kettle 공식 영상 {nk}편', await pg.eval_on_selector_all('.mv[data-yt]', 'e=>e.length') == nk)
        ok('영상: 클릭 전 iframe 0개(지연 로딩)', await pg.eval_on_selector_all('iframe', 'e=>e.length') == 0)
        await pg.click('#track-03 .mv button'); await pg.wait_for_timeout(150)
        ok('MV 클릭 시 iframe 로드', 'sBAv1wx4ghE' in (await pg.eval_on_selector('#track-03 .mv iframe', 'e=>e.src')))
        nexp = len(expected_cards('kettle'))
        ok(('[연구본] kettle 가사 카드 %d개' % nexp) if RESEARCH else '공개본 kettle 가사 카드 0개(공개 권한 미확인)',
           await pg.eval_on_selector_all('section.lyrics', 'e=>e.length') == nexp)
        await pg.click('.toc a[href="#editions"]')
        try:  # 해설이 길어져 부드러운 스크롤 시간이 늘었다 — 최대 4초 대기
            await pg.wait_for_function('document.querySelector(\'.toc a[aria-current="location"]\')?.getAttribute("href")==="#editions"', timeout=4000)
        except Exception:
            pass
        cur = await pg.eval_on_selector('.toc a[aria-current="location"]', 'e=>e.getAttribute("href")')
        ok('목차 현재 위치 표시', cur == '#editions', str(cur))
        pg2 = await ctx.new_page(); await pg2.goto(U('spitz/albums/kettle/index.html') + '#track-07'); await pg2.wait_for_timeout(400)
        top = await pg2.evaluate("document.getElementById('track-07').getBoundingClientRect().top"); await pg2.close()
        ok('외부 앵커 진입 위치(고정 헤더 아래)', 90 <= top <= 160, f'top={top:.0f}')
        prev = await pg.eval_on_selector('.pager a.prev', 'e=>e.href')
        ok('이전 음반 링크', 'himitsu-studio/index.html' in prev, prev)
        ok('다음 음반 없음 표시', await pg.is_visible('.pager .end'))
        # 5-b. 정규 앨범 18장 공통 (v5.3)
        await pg.goto(U('spitz/discography/index.html')); await pg.wait_for_timeout(250)
        hrefs = await pg.eval_on_selector_all('article.card[data-album]', 'e=>e.map(x=>[x.dataset.album,(x.querySelector("a")||{}).href||""])')
        studio_links = {a: h for a, h in hrefs if a in STUDIO}
        ok('디스코그래피 정규 18장 → 로컬 상세 페이지', len(studio_links) == 18 and all(f'spitz/albums/{a}/index.html' in h and h.startswith('file:') for a, h in studio_links.items()),
           str([a for a, h in studio_links.items() if not h.startswith('file:')]))
        INTERNAL = re.compile(r'첨부|사용자 제공|사용자 첨부|보완할 예정|공개 권한 확인 후 게시|개인 열람용|\.txt|sources-v52|v5\.\d')
        for k, sl in enumerate(STUDIO):
            page = f'spitz/albums/{sl}/index.html'
            await pg.goto(U(page)); await pg.wait_for_timeout(200)
            html_ = await pg.content()
            ok(f'{sl} Studio Album {k+1} 표기', f'Studio Album {k+1}' in await pg.inner_text('.album-hero') and not re.search(r'Original Album', html_, re.I))
            for sid in ('overview', 'tracks', 'songs', 'sources'):
                ok(f'{sl} 섹션 #{sid}', await pg.query_selector('#' + sid) is not None)
            ids = await pg.eval_on_selector_all('article[id^="track-"]', 'e=>e.map(x=>x.id)')
            ok(f'{sl} 곡 앵커 연속', ids == [f'track-{i:02d}' for i in range(1, len(ids) + 1)] and len(ids) >= 10, f'{len(ids)}곡')
            # 영상: 공식 채널 검수 통과 영상만, 유형별 표기
            vids = await pg.eval_on_selector_all('.mv[data-yt]', 'e=>e.map(x=>[x.dataset.yt,x.dataset.type,x.querySelector("button span")?.textContent||"",x.dataset.play])')
            bad = [v for v in vids if v[0] not in KEEP]
            ok(f'{sl} 영상 = 공식 채널 검수 통과분만', not bad, str(bad[:2]))
            ok(f'{sl} 영상 버튼 표기 = 유형', all(v[2] == v[3] and v[3].startswith('공식 ') for v in vids), str(vids[:1]))
            nkeep = sum(1 for v in AUDIT if v['slug'] == sl and v['id'] in KEEP)
            embeds = set(re.findall(r'(?:data-yt="|/embed/)([\w-]{11})', html_))
            ok(f'{sl} 영상 수 = 검수 유지 수, 임베드는 유지 영상만', len(vids) == nkeep and embeds <= KEEP, f'{len(vids)}/{nkeep} {sorted(embeds - KEEP)[:2]}')
            # v5.4 곡 구성: 곡 정보 → 공식 영상(MV → Live → 음원 → 기타) → 가사 카드 → 해설 → 제작 비화
            songs_ = await pg.evaluate(ORDER_JS)
            exp_c = expected_cards(sl)
            lrec = {t['track']: t for t in LYR.get(sl, {}).get('tracks', [])}
            bad_order, bad_vt, bad_badge, bad_live, bad_empty, bad_tag, bad_cr = [], [], [], [], [], [], []
            for aid, kids, vt, info, badges_, tag, empty_items, ngroup, _cr in songs_:
                crec = CRED.get((sl, aid))
                if crec and parse_credit_text(_cr) != {k: v for k, v in crec['roles'].items() if v}:
                    bad_cr.append(aid)
                if not re.fullmatch(r'V*L?C*S*R*', kids) or ('L' in kids) != (aid in exp_c):   # v5.6: R = 버전 비교·관련 싱글(맨 끝)
                    bad_order.append(aid + ':' + kids)
                expv = sorted([v for v in SHOWN if v['slug'] == sl and v['track'] == aid], key=lambda v: (VTYPES[v['type']]['order'], v.get('order', 1)))
                if vt != [v['type'] for v in expv]:
                    bad_vt.append(aid)
                if badges_ != [VTYPES[t]['badge'] for t in dict.fromkeys(v['type'] for v in expv)]:
                    bad_badge.append(aid)
                if empty_items or (ngroup and ngroup < 2) or (len(expv) > 1 and ngroup != len(expv)):
                    bad_empty.append(aid)
                for (typ, yt, spans), v in zip(info, expv):
                    lv = v.get('live') or {}
                    want = [VTYPES[typ]['label']] + [x for x in (lv.get('event'), (lv.get('date') or '').replace('-', '.'), lv.get('venue'), v.get('versionNote')) if x]
                    if yt != v['id'] or spans[:-1] != want or not spans[-1].startswith('출처: '):
                        bad_live.append(aid)
                st = (lrec.get(aid) or {}).get('status')
                if st in ('instrumental', 'no-lyrics') and not tag:
                    bad_tag.append(aid)
            ok(f'{sl} 곡 구성 순서(영상 → 가사 카드 → 해설·비화 → 버전 비교·관련 싱글)', not bad_order, str(bad_order[:3]))
            if CRED:
                ok(f'{sl} 곡별 크레딧(작사·작곡·편곡) 전 곡 표시·데이터 일치', not bad_cr and all(x[8] for x in songs_), str(bad_cr[:3]))
            ok(f'{sl} 영상 유형 순서(MV → Live → 음원 → 기타)·데이터 일치', not bad_vt, str(bad_vt[:3]))
            ok(f'{sl} 수록곡 목록 배지 = 곡별 영상 유형', not bad_badge, str(bad_badge[:3]))
            ok(f'{sl} 영상 정보 줄(공연명·공연일·공연장·출처) = 데이터, 미확인 값 없음', not bad_live, str(bad_live[:3]))
            ok(f'{sl} 빈 영상 영역 없음·복수 영상 묶음', not bad_empty, str(bad_empty[:3]))
            if any(t.get('status') in ('instrumental', 'no-lyrics') for t in lrec.values()):
                ok(f'{sl} 연주곡·스캣 곡: 카드 없이 곡 정보 표기', not bad_tag, str(bad_tag))
            # 가사 카드: 연·줄·세 항목(원문·발음·번역) 대응과 글자 그대로 일치
            cards = await pg.evaluate(LYR_JS)
            got = {cid: (n, sts) for cid, n, sts in cards}
            ok(f'{sl} 가사 카드 수 {len(exp_c)}개' + (' [연구본]' if RESEARCH else ' [공개본: 권한 확인 곡만]'), set(got) == set(exp_c), f'{len(got)}/{len(exp_c)}')
            bad_text, bad_struct = [], []
            for aid, exp in exp_c.items():
                n, sts = got.get(aid, (0, []))
                struct_ok = (len(sts) == len(exp) and all(len(a) == len(b) for a, b in zip(sts, exp)) and n == sum(len(x) for x in exp)
                             and all(l[0] == 'P.ln' and l[1] == 'o,r,k' for st in sts for l in st))
                text_ok = struct_ok and all(l[2:] == e for st, est in zip(sts, exp) for l, e in zip(st, est))
                if not struct_ok:
                    bad_struct.append(aid)
                if not text_ok:
                    bad_text.append(aid)
                LYR_REPORT[f'{sl}/{aid}'] = 'PASS' if (struct_ok and text_ok) else 'FAIL'
            if exp_c:
                ok(f'{sl} 가사 카드 연·줄 수·세 항목 대응', not bad_struct, str(bad_struct[:3]))
                ok(f'{sl} 가사 원문·발음·번역 글자 일치(데이터 대비)', not bad_text, str(bad_text[:3]))
            ok(f'{sl} 영상 클릭 전 iframe 0개', await pg.eval_on_selector_all('iframe', 'e=>e.length') == 0)
            # 내부 작업 문구·연구 ID 비노출(공개본)
            if not RESEARCH:
                hit = INTERNAL.findall(re.sub(r'<script.*?</script>', '', html_, flags=re.S))
                ok(f'{sl} 내부 작업 문구 없음', not hit, str(hit[:3]))
            ok(f'{sl} 아티스트 한국어 표기(스핏츠)', not re.search(r'스피츠|스피쯔|스핏쯔', html_))
            # 출처 번호 연결
            badref = await pg.evaluate("""()=>[...document.querySelectorAll('a.fn[href^="#ref-"], .voice .src a')].filter(a=>!document.getElementById(a.getAttribute('href').slice(1))).map(a=>a.getAttribute('href'))""")
            ok(f'{sl} 참조 번호 → 참고문헌', not badref, str(badref[:3]))
            # 이전·다음: 로컬
            pager = await pg.eval_on_selector_all('.pager a', 'e=>e.map(x=>x.href)')
            ok(f'{sl} 이전·다음 로컬', all(h.startswith('file:') for h in pager) and len(pager) == (1 if k in (0, 17) else 2), str(pager))
            # 이어지는 이야기: 프로듀서 시리즈는 18장 모두
            ser = await pg.evaluate("""()=>[...document.querySelectorAll('#connections .series')].map(s=>[s.id,[...s.querySelectorAll('.series-step')].map(x=>[x.getAttribute('aria-current'),x.querySelector('a').getAttribute('href')])])""")
            ok(f'{sl} 프로듀서 시리즈·현재 단계 1개', any(sid == 'series-producers' and sum(1 for c, h in st if c == 'true') == 1 for sid, st in ser), str([x[0] for x in ser]))
            for sid, st in ser:
                for cur, href in st:
                    if cur == 'true':
                        ok(f'{sl} {sid} 현재 단계 앵커', await pg.query_selector(href) is not None, href)
                    else:
                        f = (ROOT / f'spitz/albums/{sl}' / href.split('#')[0]).resolve()
                        okf = f.exists() and ('id="%s"' % href.split('#')[1]) in f.read_text(encoding='utf-8')
                        if not okf:
                            ok(f'{sl} {sid} 링크', False, href)
            c = CONTENT.get(sl)
            if c:
                ok(f'{sl} 제작 이야기·차례', await pg.evaluate("""()=>{const s=document.getElementById('story');if(!s)return false;const a=[...s.querySelectorAll('.chapter-index a')];return a.length>=2&&a.every(x=>document.getElementById(x.getAttribute('href').slice(1)))}"""))
                n = await pg.eval_on_selector_all('.song-story', 'e=>e.length')
                ok(f'{sl} 곡별 제작 비화 {len(c.get("songs", {}))}곡', n == len(c.get('songs', {})), f'{n}')
                new_refs = [k2 for k2, v in c['refs'].items() if not v.get('legacy')]
                if new_refs:
                    ok(f'{sl} 음반 해설 참고 자료 목록', await pg.query_selector('#sources-more') is not None)
                holds = await pg.eval_on_selector_all('.hold-box,[data-status="draft"],#holds', 'e=>e.length')
                if RESEARCH:
                    if c.get('holds'):
                        ok(f'{sl} [연구본] 보류 목록 표시', await pg.query_selector('#holds') is not None)
                else:
                    ok(f'{sl} 공개본 보류 상자 없음', holds == 0, str(holds))
        await pg.goto(U('spitz/albums/kettle/index.html')); await pg.wait_for_timeout(250)
        fl = await pg.eval_on_selector('.story-figure--portrait', 'e=>getComputedStyle(e).float')
        ok('세로 재킷 그림 1280px 오른쪽 배치', fl == 'right', fl)
        pgm = await b.new_page(viewport={'width': 390, 'height': 800}); await pgm.goto(U('spitz/albums/kettle/index.html')); await pgm.wait_for_timeout(250)
        fl = await pgm.eval_on_selector('.story-figure--portrait', 'e=>getComputedStyle(e).float')
        ok('세로 재킷 그림 390px 본문 위 배치', fl == 'none', fl)
        lw = await pgm.evaluate("Math.max(...[...document.querySelectorAll('.story .prose p')].map(p=>p.getBoundingClientRect().width))")
        ok('390px 해설 문단 폭', lw <= 390, f'{lw:.0f}px'); await pgm.close()
        # 6. 가사 카드 조작 (v5.4) — 표시 항목은 모든 곡·모든 앨범에 함께 적용·기억, 최소 한 항목 유지, 곡마다 접기
        # 공개용 빌드에 실제 카드가 없으면 컴포넌트 페이지의 견본 카드로 같은 조작을 시험한다.
        LP = 'spitz/albums/kettle/index.html' if expected_cards('kettle') else 'design/components.html'
        LP2 = 'spitz/albums/souvenir/index.html' if expected_cards('souvenir') else 'design/components.html'
        ctx = await b.new_context(viewport={'width': 1280, 'height': 900})
        q = await ctx.new_page(); await q.goto(H(LP)); await q.wait_for_timeout(300)
        VIS_JS = "s=>[...document.querySelectorAll('section.lyrics '+s)].filter(e=>e.offsetParent!==null).length"
        ncard = await q.eval_on_selector_all('section.lyrics', 'e=>e.length')
        ok(f'가사 카드 조작 버튼 표시(스크립트 켜짐) {LP}', ncard > 0 and await q.eval_on_selector_all('.lyrics-tools:not([hidden])', 'e=>e.length') == ncard, str(ncard))
        ok('기본값: 원문·발음·번역 모두 선택, 초기 접힘 상태(AG-07 STEP 02)',
           await q.eval_on_selector_all('.lyrics-body[hidden]', 'e=>e.length') == ncard
           and await q.eval_on_selector_all('.lyrics-fold[aria-expanded="false"]', 'e=>e.length') == ncard
           and await q.eval_on_selector_all('.lyrics-layers button[aria-pressed="false"]', 'e=>e.length') == 0)
        fid = await q.eval_on_selector('section.lyrics >> nth=0', 'e=>e.id')
        await q.click(f'#{fid} .lyrics-fold'); await q.wait_for_timeout(80)
        ok('펼치기: 해당 카드만 펼침·원문·발음·번역 모두 표시',
           all([await q.evaluate(VIS_JS, x) > 0 for x in ('.o', '.r', '.k')])
           and await q.evaluate(f"(()=>{{const c=document.getElementById('{fid}');const bt=c.querySelector('.lyrics-fold');return !c.querySelector('.lyrics-body').hidden&&bt.getAttribute('aria-expanded')==='true'&&bt.textContent.trim()==='접기'}})()"))
        await q.click('section.lyrics >> nth=0 >> button[data-layer="r"]'); await q.wait_for_timeout(80)
        ok('발음 끄기 → 모든 카드에 적용', await q.evaluate(VIS_JS, '.r') == 0 and await q.evaluate(VIS_JS, '.o') > 0
           and await q.eval_on_selector_all('button[data-layer="r"][aria-pressed="true"]', 'e=>e.length') == 0)
        await q.click('section.lyrics >> nth=-1 >> button[data-layer="k"]'); await q.wait_for_timeout(80)
        ok('번역 끄기(다른 카드에서) → 원문만 표시', await q.evaluate(VIS_JS, '.k') == 0 and await q.evaluate(VIS_JS, '.o') > 0)
        lock = await q.eval_on_selector('section.lyrics >> nth=0 >> button[data-layer="o"]', 'e=>e.getAttribute("aria-disabled")')
        await q.click('section.lyrics >> nth=0 >> button[data-layer="o"]', force=True); await q.wait_for_timeout(80)   # aria-disabled 버튼을 실제로 눌러 본다
        ok('마지막 남은 항목은 끌 수 없음(최소 한 항목)', lock == 'true' and await q.evaluate(VIS_JS, '.o') > 0
           and not await q.evaluate("document.documentElement.classList.contains('lyr-hide-o')"))
        stored = await q.evaluate("JSON.parse(localStorage.getItem('sphilatz-lyrics')||'null')")
        ok('설정 저장(localStorage sphilatz-lyrics)', stored == {'o': True, 'r': False, 'k': False}, str(stored))
        q2 = await ctx.new_page(); await q2.goto(H(LP2)); await q2.wait_for_timeout(300)
        q2_folded = await q2.eval_on_selector_all('.lyrics-body[hidden]', 'e=>e.length') == await q2.eval_on_selector_all('section.lyrics', 'e=>e.length')
        await q2.click('section.lyrics >> nth=0 >> .lyrics-fold'); await q2.wait_for_timeout(80)
        ok(('다른 앨범 페이지에도 같은 설정 적용 · 초기 접힘 유지 (%s)' % LP2) if LP2 != LP else '새로 연 다른 탭에도 같은 설정 적용 · 초기 접힘 유지 (공개본: 견본 카드)',
           q2_folded and await q2.evaluate("document.documentElement.classList.contains('lyr-hide-r')&&document.documentElement.classList.contains('lyr-hide-k')")
           and await q2.evaluate(VIS_JS, '.r') == 0 and await q2.evaluate(VIS_JS, '.o') > 0)
        ok('첫 페인트 전 적용(머리글 스크립트)', 'lyr-hide-' in await q2.evaluate("document.documentElement.className"))
        await q2.click('section.lyrics >> nth=0 >> button[data-layer="r"]'); await q2.click('section.lyrics >> nth=0 >> button[data-layer="k"]'); await q2.wait_for_timeout(80)
        ok('다시 켜기 → 세 항목 모두 표시', all([await q2.evaluate(VIS_JS, x) > 0 for x in ('.o', '.r', '.k')]))
        await q.wait_for_timeout(150)
        ok('열려 있는 다른 페이지도 동기화(storage 이벤트)', await q.evaluate(VIS_JS, '.r') > 0 and await q.evaluate(VIS_JS, '.k') > 0)
        await q2.close()
        await q.reload(); await q.wait_for_timeout(250)
        fid = await q.eval_on_selector('section.lyrics >> nth=0', 'e=>e.id')
        await q.click(f'#{fid} .lyrics-fold'); await q.wait_for_timeout(80)
        ok('펼치기(재로드 후): 해당 카드만 펼침', await q.evaluate(f"(()=>{{const c=document.getElementById('{fid}');const bt=c.querySelector('.lyrics-fold');return !c.querySelector('.lyrics-body').hidden&&bt.getAttribute('aria-expanded')==='true'&&bt.textContent.trim()==='접기'}})()"))
        await q.click(f'#{fid} .lyrics-fold'); await q.wait_for_timeout(80)
        ok('접기: 해당 카드만 접힘·aria-expanded·버튼 글자', await q.evaluate(f"(()=>{{const c=document.getElementById('{fid}');const bt=c.querySelector('.lyrics-fold');"
           f"return c.querySelector('.lyrics-body').hidden&&bt.getAttribute('aria-expanded')==='false'&&bt.textContent.trim()==='펼치기'}})()")
           and await q.eval_on_selector_all('.lyrics-body[hidden]', 'e=>e.length') == ncard)
        await q.focus(f'#{fid} button[data-layer="o"]'); await q.keyboard.press('Tab')
        ok('키보드로 조작 버튼 이동', await q.evaluate("document.activeElement.dataset.layer") == 'r')
        await q.evaluate("localStorage.setItem('sphilatz-lyrics', JSON.stringify({o:false,r:false,k:false}))"); await q.reload(); await q.wait_for_timeout(250)
        await q.click('section.lyrics >> nth=0 >> .lyrics-fold'); await q.wait_for_timeout(80)
        ok('잘못된 저장값(모두 끔)이어도 원문은 표시', await q.evaluate(VIS_JS, '.o') > 0)
        await q.evaluate("localStorage.setItem('sphilatz-lyrics', '{broken')"); await q.reload(); await q.wait_for_timeout(250)
        await q.click('section.lyrics >> nth=0 >> .lyrics-fold'); await q.wait_for_timeout(80)
        ok('깨진 저장값 → 기본값(세 항목)', all([await q.evaluate(VIS_JS, x) > 0 for x in ('.o', '.r', '.k')]))
        await ctx.close()
        # 6-b. 스크립트 없이도 가사가 모두 보인다(조작 버튼만 숨김)
        ctx = await b.new_context(java_script_enabled=False); q = await ctx.new_page(); await q.goto(U(LP)); await q.wait_for_timeout(150)
        ok('스크립트 꺼짐: 가사 펼침·조작 버튼 숨김', await q.evaluate(VIS_JS, '.o') > 0 and await q.evaluate(VIS_JS, '.k') > 0
           and await q.eval_on_selector_all('.lyrics-tools', 'e=>e.filter(x=>x.offsetParent!==null).length') == 0)
        await ctx.close()
        # 6-c. 글꼴·대비·줄바꿈 (원문 Meiryo, 발음·번역 맑은 고딕, 라틴 문자·숫자 Verdana)
        for theme in ('light', 'dark'):
            for w in (1280, 768, 360):
                q = await b.new_page(viewport={'width': w, 'height': 900}, color_scheme=theme); await q.goto(U(LP)); await q.wait_for_timeout(200)
                await q.click('section.lyrics >> nth=0 >> .lyrics-fold'); await q.wait_for_timeout(80)
                r_ = await q.evaluate('''()=>{const L=c=>{const m=c.match(/[\\d.]+/g).map(Number);const f=v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4};return .2126*f(m[0])+.7152*f(m[1])+.0722*f(m[2])};
                  const cr=(a,b)=>{const x=L(a),y=L(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
                  const card=document.querySelector('section.lyrics');const bg=getComputedStyle(card).backgroundColor;const hb=getComputedStyle(card.querySelector('.lyrics-head')).backgroundColor;
                  const g=s=>getComputedStyle(card.querySelector(s));
                  const over=[...document.querySelectorAll('section.lyrics .ln span')].filter(e=>e.scrollWidth>e.clientWidth+1).length;
                  return {o:cr(g('.o').color,bg),r:cr(g('.r').color,bg),k:cr(g('.k').color,bg),t:cr(g('.lyrics-legend, .lyrics-title small').color,hb),
                          fo:g('.o').fontFamily,fr:g('.r').fontFamily,fk:g('.k').fontFamily,over,sw:document.documentElement.scrollWidth,
                          cw:card.getBoundingClientRect().width}}''')
                ok(f'가사 카드 글자 대비 {theme} {w}px', min(r_['o'], r_['r'], r_['k'], r_['t']) >= 4.5, 'o %.2f r %.2f k %.2f 안내 %.2f' % (r_['o'], r_['r'], r_['k'], r_['t']))
                ok(f'가사 카드 줄바꿈·가로 넘침 없음 {theme} {w}px', r_['over'] == 0 and r_['sw'] <= w and r_['cw'] <= w, f"넘친 줄 {r_['over']} 카드폭 {r_['cw']:.0f}")
                if theme == 'light' and w == 1280:
                    ok('가사 글꼴: 원문 Meiryo·발음/번역 맑은 고딕(라틴 Verdana 우선)', r_['fo'].startswith('"SPZ Latin", Meiryo') and r_['fr'].startswith('"SPZ Latin", "SPZ Kana", "Malgun Gothic"')
                       and r_['fk'] == r_['fr'] and 'serif' not in r_['fo'].replace('sans-serif', ''), r_['fo'][:40])
                await q.close()
        # 6-c'. 18장 전체 × 라이트/다크: 앨범 테마 색 위 가사 카드 글자 대비(원문·발음·번역·안내문·버튼)
        CR_JS = '''()=>{const L=c=>{const m=c.match(/[\\d.]+/g).map(Number);const f=v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4};return .2126*f(m[0])+.7152*f(m[1])+.0722*f(m[2])};
          const cr=(a,b)=>{const x=L(a),y=L(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};const card=document.querySelector('section.lyrics');if(!card)return null;
          const bg=getComputedStyle(card).backgroundColor,hb=getComputedStyle(card.querySelector('.lyrics-head')).backgroundColor,g=s=>getComputedStyle(card.querySelector(s)).color;
          const btn=card.querySelector('.lyrics-layers button');const bb=getComputedStyle(btn);
          return Math.min(cr(g('.o'),bg),cr(g('.r'),bg),cr(g('.k'),bg),cr(g('.lyrics-legend, .lyrics-title small'),hb),cr(g('.lyrics-title'),hb),cr(bb.color,/,\\s*0\\)$/.test(bb.backgroundColor)?hb:bb.backgroundColor))}'''
        for theme in ('light', 'dark'):
            worst = (99, '')
            for sl in (STUDIO if RESEARCH else []):
                if not expected_cards(sl):
                    continue
                await pg.goto(U(f'spitz/albums/{sl}/index.html')); await pg.evaluate(f"document.documentElement.dataset.theme='{theme}'"); await pg.wait_for_timeout(60)
                v = await pg.evaluate(CR_JS)
                if v is not None and v < worst[0]:
                    worst = (v, sl)
            if RESEARCH:
                ok(f'[연구본] 18장 가사 카드 최저 대비 {theme}', worst[0] >= 4.5, '%.2f (%s)' % worst)
        # 6-d. 컴포넌트 페이지 견본 카드: 지어낸 견본 문장 + 후리가나
        await pg.goto(U('design/components.html')); await pg.wait_for_timeout(200)
        ok('컴포넌트 페이지 견본 가사 카드·후리가나(ruby)', await pg.query_selector('#lyrics-demo') is not None
           and await pg.eval_on_selector_all('#lyrics-demo ruby rt', 'e=>e.length') >= 2 and '견본' in await pg.inner_text('#lyrics-demo .lyrics-head'))
        # 7. 30주년 재킷 전환
        await pg.goto(U('spitz/albums/sora-no-tobikata/index.html')); await pg.wait_for_timeout(200)
        await pg.click('[data-cover-switch] .chip:nth-child(2)'); await pg.wait_for_timeout(100)
        s = await pg.eval_on_selector('[data-cover-switch] img', 'e=>e.getAttribute("src")')
        ok('5집 30주년 재킷 전환', 'sora-no-tobikata-30th' in s, s)
        await pg.goto(U('spitz/albums/hachimitsu/index.html')); await pg.wait_for_timeout(200)
        await pg.click('[data-cover-switch] .chip:nth-child(2)'); await pg.wait_for_timeout(100)
        s = await pg.eval_on_selector('[data-cover-switch] img', 'e=>e.getAttribute("src")')
        ok('6집 30주년 재킷 전환', 'hachimitsu-30th' in s, s)
        # 8. 키보드: 스킵 링크
        await pg.goto(U('spitz/albums/kettle/index.html')); await pg.keyboard.press('Tab')
        ok('스킵 링크 첫 포커스', (await pg.evaluate('document.activeElement.className')) == 'skip')
        # 9. 대비: 실제 계산된 색
        for theme in ('light', 'dark'):
            await pg.goto(U('spitz/discography/index.html'))
            await pg.evaluate(f"document.documentElement.dataset.theme='{theme}'"); await pg.wait_for_timeout(100)
            worst = await pg.evaluate('''()=>{const L=c=>{const m=c.match(/\\d+(\\.\\d+)?/g).map(Number);const f=v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4};return .2126*f(m[0])+.7152*f(m[1])+.0722*f(m[2])};
              const cr=(a,b)=>{const x=L(a),y=L(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
              let min=99,who='';document.querySelectorAll('#disco-out article.card').forEach(c=>{const bg=getComputedStyle(document.body).backgroundColor;
              [['.type'],['.date'],['.title']].forEach(([s])=>{const e=c.querySelector(s);if(!e)return;const v=cr(getComputedStyle(e).color,bg);if(v<min){min=v;who=c.dataset.album+s}})});return [min,who]}''')
            ok(f'카드 글자 대비 {theme}', worst[0] >= 4.5, f'최저 {worst[0]:.2f} ({worst[1]})')
        await v56(b, pg)
        await v60(b, pg)
        await v601(b, pg)
        await v602(b, pg)
        await v603(b, pg)
        await v604(b, pg)
        await b.close()
    for sel, f in FONT_REPORT:
        results.append(('INFO', '실제 사용 글꼴 ' + sel, f))
    if '--lyrics-json' in sys.argv:   # 곡별 가사 카드 표시 시험 결과 (LYRICS_INTEGRATION_REPORT 작성용)
        pathlib.Path(sys.argv[sys.argv.index('--lyrics-json') + 1]).write_text(json.dumps(LYR_REPORT, ensure_ascii=False, indent=1), encoding='utf-8', newline='\n')
    w = max(len(r[1]) for r in results)
    for r in results:
        print(f'{r[0]:4}  {r[1]:<{w}}  {r[2]}')
    f = sum(r[0] == 'FAIL' for r in results)
    print(f'\n총 {len(results)}건 · 통과 {sum(r[0]=="PASS" for r in results)} · 실패 {f} · 건너뜀 {sum(r[0]=="SKIP" for r in results)} · 기록 {sum(r[0]=="INFO" for r in results)}')
    sys.exit(1 if f else 0)


if __name__ == '__main__':
    if '--static-only' in sys.argv:
        print('SKIP  스핏츠 시험(--static-only 지정 — 브라우저 기반 스위트)')
        print('\n총 1건 · 통과 0 · 실패 0 · 건너뜀 1 · 기록 0')
        sys.exit(0)
    if importlib.util.find_spec('playwright') is None:
        print("SKIP  스핏츠 시험(Playwright 없음)  No module named 'playwright'")
        print('\n총 1건 · 통과 0 · 실패 0 · 건너뜀 1 · 기록 0')
        sys.exit(0)
    asyncio.run(main())
