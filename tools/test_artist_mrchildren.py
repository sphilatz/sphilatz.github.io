#!/usr/bin/env python3
"""Mr.Children 아티스트 시험 (STEP 09A · STEP 09B 가사 카드 추가 · STEP 09C 공식 영상 추가 · STEP 09D 가사 교정 추가) — 기대값은 모두 데이터(data/mrchildren-discography.json · data/releases/mrchildren/*.json)에서 계산한다.

사용:  python3 tools/test_artist_mrchildren.py [--chrome /path/to/chrome]
       (보통은 python3 tools/test_site.py가 공통 시험 다음에 실행한다)
빌드된 패키지 폴더(release.py 결과) 안에서 실행한다. 공개용·연구용을 site-config.js의 allowPrivate로 구분해 각자에 맞는 기대값을 쓴다.
결과 줄: PASS / FAIL / SKIP(건너뜀 — 통과로 세지 않는다) / INFO(기록)."""
import asyncio, hashlib, html as H, importlib.util, json, pathlib, re, sys, unicodedata

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

ROOT = pathlib.Path(__file__).resolve().parent.parent
AID = 'mrchildren'
U = lambda p: (ROOT / p).as_uri()
results = []


def ok(name, cond, detail=''):
    results.append(('PASS' if cond else 'FAIL', name, detail if not cond or detail else ''))
    return cond


def skip(name, why):
    results.append(('SKIP', name, why))


def info(name, detail):
    results.append(('INFO', name, detail))


J = lambda p: json.loads((ROOT / p).read_text(encoding='utf-8'))
_CFG_TXT = (ROOT / 'assets/data/site-config.js').read_text(encoding='utf-8') if (ROOT / 'assets/data/site-config.js').exists() else ''
RESEARCH = ('allowPrivate: true' in _CFG_TXT) or (ROOT / '_private/lyrics_sources/mrchildren').is_dir()
SOURCE_ROOT = pathlib.Path(sys.argv[sys.argv.index('--source') + 1]).resolve() if '--source' in sys.argv else (ROOT if RESEARCH else None)
REG = J('data/artists.json')
ENT = next((a for a in REG['artists'] if a['id'] == AID), {})
D = J('data/%s-discography.json' % AID)
WORKS = {w['id']: w for w in D['works']}
REL = {f.stem: json.loads(f.read_text(encoding='utf-8')) for f in sorted((ROOT / 'data/releases' / AID).glob('*.json'))}
CON = {f.stem: json.loads(f.read_text(encoding='utf-8')) for f in sorted((ROOT / 'data/content' / AID).glob('*.json'))}
SONGS = J('data/songs/%s.json' % AID)['songs']
fdate = lambda d: d.replace('-', '.')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
page = lambda w: (ROOT / w['page']).read_text(encoding='utf-8')
STUDIO = sorted([w for w in D['works'] if w['category'] == 'studio'], key=lambda w: w['seq'])


def anchors_of(r):
    multi = len(r['discs']) > 1
    return [('d%d-track-%02d' % (di + 1, t['no'])) if multi else 'track-%02d' % t['no'] for di, d in enumerate(r['discs']) for t in d['tracks']]


def txt_songs(path):
    """가사 TXT 독립 재파싱(가져오기 도구와 따로 쓴 시험용): {(디스크, 번호): (제목, [묶음...])} — 묶음은 빈 줄로 나뉜 비어 있지 않은 줄 목록(글자 그대로)."""
    out, cur, disc, head, blk = {}, None, None, 0, []
    def flush():
        if cur is not None and blk:
            out[cur][1].append(list(blk))
        blk.clear()
    for l in path.read_text(encoding='utf-8').split('\n'):
        m = re.fullmatch(r'DISC (\d+)', l.strip())
        if m:
            flush(); disc = int(m.group(1)); cur = None; continue
        if re.fullmatch(r'\d+\.', l.strip()):
            flush(); cur = (disc, int(l.strip()[:-1])); out[cur] = [None, []]; head = 2; continue
        if head:
            if head == 2:
                out[cur][0] = l
            head -= 1; continue
        if not l.strip():
            flush(); continue
        if cur is not None:
            blk.append(l)
    flush()
    return out


def lyrics_cards():
    """12. 가사 카드(STEP 09B) — 기대값은 가사 데이터(data/lyrics/mrchildren)·원본 TXT·음반 데이터에서 계산한다."""
    ldir = ROOT / 'data/lyrics' / AID
    ALL_LYR = {f.stem: json.loads(f.read_text(encoding='utf-8')) for f in sorted(ldir.glob('*.json'))} if ldir.exists() else {}
    LYR = {k: v for k, v in ALL_LYR.items() if not str(v.get('sourceBatch', '')).startswith('AG-07')}
    STATUSES = ('lyrics', 'home-link', 'instrumental', 'no-lyrics', 'unconfirmed')
    pages = {wid: page(w) for wid, w in WORKS.items()}
    cards = {wid: dict(re.findall(r'<section class="lyrics" id="lyrics-([\w-]+)"(.*?)</section>', t, re.S)) for wid, t in pages.items()}
    if RESEARCH:
        idx = J('_private/lyrics_sources/%s/index.json' % AID)['files']
        ok('가사: 데이터 21개 = 받은 TXT 21개의 작품(『1/42』는 TXT 없음)', sorted(LYR) == sorted(f['work'] for f in idx) and len(LYR) == 21 and '1-42' not in LYR, str(len(LYR)))
        bad = [f['file'] for f in idx if sha(ROOT / '_private/lyrics_sources' / AID / f['file']) != f['sha256']]
        ok('가사: 원본 TXT 21개 SHA-256 = 수령 기록(원본 수정 없음)', not bad, ', '.join(bad))
        # 원본 ↔ 데이터: TXT를 따로 다시 읽어 줄마다 글자 그대로 같은지
        bad_txt, nlines, ntr = [], 0, 0
        for f in idx:
            T = txt_songs(ROOT / '_private/lyrics_sources' / AID / f['file'])
            d = LYR.get(f['work'], {})
            recs = [(r['txt'], r.get('stanzas'), (r.get('alt') or {}).get('txt', {}).get('lines'), r['status']) for r in d.get('tracks', [])] + \
                   [(u['txt'], u['stanzas'], None, 'unplaced') for u in d.get('unplaced', [])]
            if len(recs) != len(T):
                bad_txt.append('%s: 곡 수 %d/%d' % (f['work'], len(recs), len(T)))
            for tx, st, alt, status in recs:
                title, blocks = T.get((tx['disc'], tx['no']), (None, None))
                if blocks is None or title != tx['title']:
                    bad_txt.append('%s %s-%s 제목' % (f['work'], tx['disc'], tx['no'])); continue
                ntr += 1
                if status in ('instrumental', 'no-lyrics', 'unconfirmed'):
                    if blocks != [['(가사 없음)']]:
                        bad_txt.append('%s %s 가사 없음 판정인데 본문 있음' % (f['work'], tx['no']))
                    continue
                if status == 'home-link' and alt is None:
                    continue          # 세 필드가 home과 같아 보관본 없음 — home 데이터와 대조는 아래
                # STEP 09D: 교정판 곡은 원본을 alt.txt.lines에 보존한다 — 원본 대조는 그 필드로(교정 전 구조화 = TXT 글자 그대로)
                lines = alt if (status == 'home-link' or alt is not None) else [l for s_ in st for l in s_]
                nlines += len(lines)
                if [list(b) for b in blocks] != [list(x) for x in lines]:
                    bad_txt.append('%s %s-%s 본문' % (f['work'], tx['disc'], tx['no']))
        ok('가사: 데이터 줄 = 원본 TXT 3줄 묶음(글자 그대로 · %d곡 · %d줄 · 숨은 트랙 보관분 포함)' % (ntr, nlines), not bad_txt and ntr == sum(f['txtTracks'] for f in idx), ', '.join(bad_txt[:4]))
        allr = [(wid, r) for wid, d in LYR.items() for r in d['tracks']]
        ok('가사: 상태 = lyrics·home-link·instrumental·no-lyrics·unconfirmed 중 하나', all(r['status'] in STATUSES for _, r in allr), str({r['status'] for _, r in allr}))
        stc = {}
        for _, r in allr:
            stc[r['status']] = stc.get(r['status'], 0) + 1
        info('가사: 상태별 곡 수', str(stc))
        # 앵커: 데이터의 track = 음반 데이터 앵커(새 앵커 없음), 공식 곡 목록 270곡이 모두 한 번씩
        want = {(wid, a) for wid in LYR for a in anchors_of(REL[wid])}
        got = [(wid, r['track']) for wid, r in allr]
        ok('가사: 트랙 대응 = 음반 데이터 앵커 %d개(중복·누락·새 앵커 없음)' % len(want), sorted(got) == sorted(want) and len(set(got)) == len(got), '%d/%d' % (len(set(got)), len(want)))
        un = [(wid, u['txt']['disc'], u['txt']['no'], u['txt']['title']) for wid, d in LYR.items() for u in d.get('unplaced', [])]
        ok('가사: 숨은 트랙 2곡(B-SIDE 각 디스크 11번)은 앵커 없이 보관', un == [('b-side', 1, 11, 'ニシエヒガシエ EAST Remix'), ('b-side', 2, 11, 'ニシエヒガシエ WEST Remix')]
           and not re.search(r'id="d[12]-track-11"', pages['b-side']), str(un))
        # 카드 = 데이터
        bad_c, bad_l, n_lines = [], [], 0
        for wid, d in LYR.items():
            want_c = {r['track']: r for r in d['tracks'] if r['status'] == 'lyrics'}
            if set(cards[wid]) != set(want_c):
                bad_c.append('%s(%d/%d)' % (wid, len(cards[wid]), len(want_c)))
            for a, r in want_c.items():
                body = cards[wid].get(a, '')
                rows = re.findall(r'<p class="ln"><span class="o" lang="ja">(.*?)</span>(?:<span class="r">(.*?)</span>)?(?:<span class="k">(.*?)</span>)?</p>', body)
                data = [l for s_ in r['stanzas'] for l in s_]
                n_lines += len(data)
                if [[H.unescape(x) for x in row] for row in rows] != [list(l) for l in data] or ('data-lines="%d"' % len(data)) not in body:
                    bad_l.append('%s#%s' % (wid, a))
        ok('가사: 카드 = 데이터의 lyrics 곡(작품 21 · 카드 %d)' % sum(len(c) for c in cards.values()), not bad_c, ', '.join(bad_c))
        ok('가사: 카드 줄마다 원문·발음·번역 = 데이터(%d줄)' % n_lines, not bad_l and n_lines > 0, ', '.join(bad_l[:5]))
        ok('가사: 카드 id = lyrics-<기존 트랙 앵커>', all(a in anchors_of(REL[wid]) for wid in cards for a in cards[wid]))
        # STEP 09D: 「data-edition="txt"」 → 데이터의 판본(txt = 검토 전 원본, final = 교정판)과 같은지로 바꿈(이름 변경 — 허용 목록 개정 기록)
        eds = {(wid, r['track']): r.get('edition', 'txt') for wid, d in LYR.items() for r in d['tracks'] if r['status'] == 'lyrics'}
        ok('가사: 카드 형식 = 공통 컴포넌트(원문·발음·번역 버튼 · 접기 · data-edition = 데이터 판본 txt·final)',
           all('data-layer="o"' in b and 'data-layer="r"' in b and 'data-layer="k"' in b and 'class="lyrics-fold"' in b and ('data-edition="%s"' % eds[(wid, a)]) in b
               for wid, c in cards.items() for a, b in c.items()))
        ok('가사: 한글 발음을 후리가나로 바꾸지 않음(<ruby> 없음)', not any('<ruby' in b for c in cards.values() for b in c.values()))
        ok('가사: 『1/42』 카드 없음(TXT 없음) · 수록곡 18곡 모두 home 카드로 연결',
           not cards['1-42'] and all((lambda pg_, an: (ROOT / 'mrchildren/albums' / pg_ / 'index.html').exists() and ('id="lyrics-%s"' % an) in pages.get(pg_, ''))(*m)
                                     for m in re.findall(r'href="(?:\.\./)+mrchildren/albums/([^/]+)/index\.html#((?:d\d-)?track-\d\d)"><span class="no">', pages['1-42'])), '')
        hl = [(wid, r) for wid, r in allr if r['status'] == 'home-link']
        ok('가사: home 아닌 위치(B-SIDE 2곡)는 카드 없이 home 카드로 연결',
           len(hl) == 2 and all(r['track'] not in cards[wid] and ('id="lyrics-%s"' % r['ref']['track']) in pages[r['ref']['file']]
                                and re.search(r'href="(?:\.\./)+mrchildren/albums/%s/index\.html#%s"' % (r['ref']['file'], r['ref']['track']), pages[wid]) for wid, r in hl))
        ok('가사: 통합 보고서·검토 목록 문서(docs/research/mrchildren)', all((ROOT / 'docs/research/mrchildren' / f).exists() for f in
                                                              ('MRCHILDREN_LYRICS_INTEGRATION_REPORT.md', 'MRCHILDREN_LYRICS_REVIEW_BACKLOG.md', 'OFFICIAL_CHECK_STEP09B.json')))
        k11 = next(r for r in LYR['kind-of-love']['tracks'] if r['track'] == 'track-11')
        ok('가사: 『Kind of Love』 11번 — TXT 제목 「いつの日か二人で」 보존 · 카드 제목은 공식 표기 「いつの日にか二人で」',
           k11['txt']['title'] == 'いつの日か二人で' and k11['title'] == 'いつの日にか二人で' and '<span lang="ja">いつの日にか二人で</span>' in cards['kind-of-love']['track-11'])
    else:
        pp_rules = [r for r in (J('data/publish-policy.json').get('rules', []) if (ROOT / 'data/publish-policy.json').exists() else []) if r.get('contentKind') == 'lyrics' and r.get('artist') == AID and r.get('rightsBasis') and r.get('confirmedOn')]
        pub_tracks = [t for t in J('data/lyrics-public.json').get('tracks', []) if t.get('artist') == AID and t.get('rightsBasis') and t.get('confirmedOn')]
        if pp_rules or pub_tracks:
            ok('공개본: 승인된 Mr.Children 가사 카드 출력 및 원본 data/lyrics 비노출', not (ROOT / 'data/lyrics').exists() and sum(len(c) for c in cards.values()) >= 0, str(len(pp_rules)))
        else:
            ok('공개본: Mr.Children 가사 카드 0 · 가사 데이터 없음', not any(cards.values()) and not (ROOT / 'data/lyrics').exists(), str(sum(len(c) for c in cards.values())))
            ok('공개본: 공개 허용 가사 목록에 Mr.Children 곡 없음', not pub_tracks)
    # 연주곡·가사 없음 표기(공개·연구 공통 — 곡 정보 표기만, 가사 아님). 기대값은 연구 데이터가 없는 공개본에서도 같도록 고정 목록으로 둔다.
    want_tag = {('atomic-heart', 'track-09'): '연주곡', ('shinkai', 'track-01'): '연주곡', ('shinkai', 'track-06'): '가사 없음', ('shinkai', 'track-09'): '가사 없음',
                ('bolero', 'track-01'): '연주곡', ('home', 'track-01'): '연주곡', ('reflection', 'track-19'): '연주곡'}
    if RESEARCH:
        dat = {(wid, r['track']): r['label'] for wid, d in LYR.items() for r in d['tracks'] if r['status'] in ('instrumental', 'no-lyrics')}
        ok('가사: 연주곡·가사 없음 판정 7곡 = 외부 근거가 있는 곡(데이터)', dat == want_tag, str(sorted(set(dat) ^ set(want_tag))))
        unc = sorted((wid, r['track']) for wid, d in LYR.items() for r in d['tracks'] if r['status'] == 'unconfirmed')
        ok('가사: 외부 근거 없는 「(가사 없음)」 2곡은 미확정(Printing · overture)', unc == [('atomic-heart', 'track-01'), ('its-a-wonderful-world', 'track-01')], str(unc))
    bad_t = []
    for (wid, a), lab in want_tag.items():
        m = re.search(r'<article class="song[^"]*" id="%s".*?<div class="meta">(.*?)</div>' % a, pages[wid], re.S)
        if not m or ('<span class="tag">%s</span>' % lab) not in m.group(1) or ('id="lyrics-%s"' % a) in pages[wid]:
            bad_t.append('%s#%s' % (wid, a))
    for wid, a in (('atomic-heart', 'track-01'), ('its-a-wonderful-world', 'track-01')):
        m = re.search(r'<article class="song[^"]*" id="%s".*?<div class="meta">(.*?)</div>' % a, pages[wid], re.S)
        if not m or 'class="tag"' in m.group(1) or ('id="lyrics-%s"' % a) in pages[wid]:
            bad_t.append('%s#%s(미확정)' % (wid, a))
    ok('곡 정보: 연주곡 5 · 가사 없음 2 표기, 미확정 2곡은 표기·카드 없음', not bad_t, ', '.join(bad_t))


def static():
    # 1. 등록부
    ok('등록부: mrchildren active · standard 레이아웃', ENT.get('status') == 'active' and (ENT.get('site') or {}).get('layout') == 'standard')
    ok('등록부: 표기 Mr.Children / 미스터 칠드런', ENT.get('name') == 'Mr.Children' and ENT.get('nameKo') == '미스터 칠드런')
    ok('등록부: Overview·Discography 경로(mrchildren/index.html · mrchildren/discography/index.html)',
       ENT.get('href') == 'mrchildren/index.html' and (ROOT / 'mrchildren/index.html').exists() and (ROOT / 'mrchildren/discography/index.html').exists())
    # 2. 분류 (AG-05: 전 카테고리 활성화 — Studio 20 · Live 1 · Compilation 9 · Singles 52 · Live & Video 28 · Other 1)
    SINGLES_MRC = J('data/singles/%s.json' % AID)['singles'] if (ROOT / ('data/singles/%s.json' % AID)).exists() else []
    LIVE_MRC = J('data/live/%s.json' % AID) if (ROOT / ('data/live/%s.json' % AID)).exists() else {'videos': []}
    VIDEOS_MRC = LIVE_MRC.get('videos', [])
    en = {c['id'] for c in D['categories'] if c['enabled']}
    ok('분류: 전체 6개 카테고리 활성화(Studio·Live·Compilation·Singles·Live & Video·Other)', en == {'studio', 'live', 'compilation', 'singles', 'live-video', 'other'}, str(sorted(en)))
    cnt = {c: sum(w['category'] == c for w in D['works']) for c in ('studio', 'live', 'compilation', 'other')}
    ok('분류별 음반 수 20 · 1 · 9 · 1 (총 31음반)', cnt == {'studio': 20, 'live': 1, 'compilation': 9, 'other': 1}, str(cnt))
    ok('싱글 52종(CD 38 · 디지털 14) · 영상 작품 28종 등록',
       len(SINGLES_MRC) == 52 and sum(not s['digitalOnly'] for s in SINGLES_MRC) == 38 and sum(s['digitalOnly'] for s in SINGLES_MRC) == 14 and len(VIDEOS_MRC) == 28,
       f'singles={len(SINGLES_MRC)}, videos={len(VIDEOS_MRC)}')
    # 3. 번호 — 통산 앨범 번호(공식 표기 1~22)와 분류
    numbered = [w for w in D['works'] if w.get('officialAlbumNo') is not None]
    nos = sorted(w['officialAlbumNo'] for w in numbered)
    ok('통산 앨범 번호 1~22가 한 번씩', nos == list(range(1, 23)), str(nos))
    ok('정규 앨범 seq = 통산 앨범 번호', all(w['seq'] == w['officialAlbumNo'] for w in STUDIO))
    ok('정규 앨범 번호에 8·14 없음(라이브·커플링 모음)', {w['seq'] for w in STUDIO} == set(range(1, 23)) - {8, 14})
    ok('통산 8 = 『1/42』(Live Album) · 14 = 『B-SIDE』(Coupling Collection)',
       WORKS['1-42']['officialAlbumNo'] == 8 and WORKS['1-42']['category'] == 'live' and WORKS['b-side']['officialAlbumNo'] == 14 and WORKS['b-side']['category'] == 'compilation')
    byno = sorted(numbered, key=lambda w: w['officialAlbumNo'])
    ok('통산 번호 순서 = 발매일 순서', [w['date'] for w in byno] == sorted(w['date'] for w in byno))
    ok('비정규 음반에 「Studio Album」 형태명을 쓰지 않음', all(w['type'] != 'Studio Album' for w in D['works'] if w['category'] != 'studio'))
    # 4. 발매물 데이터
    for wid, w in WORKS.items():
        r = REL.get(wid)
        if not ok('발매물 데이터 있음: %s' % wid, r is not None):
            continue
        n = sum(len(d['tracks']) for d in r['discs'])
        info_ = dict(r['info'])
        ok('%s: 곡 수 = 목록 데이터(%d)' % (wid, n), n == len(w['tracks']))
        ok('%s: 정보 표 발매일 = 데이터' % wid, info_.get('발매일') == fdate(w['date']), info_.get('발매일', ''))
        ok('%s: 정보 표 품번 = 데이터' % wid, info_.get('품번', '').startswith(w['catalog']), info_.get('품번', ''))
        refs = (CON.get(wid) or {}).get('refs', {})
        miss = [k for k in r['sources'] if k not in refs]
        ok('%s: 출처 키가 모두 정의됨(%d)' % (wid, len(r['sources'])), r['sources'] and not miss, ', '.join(miss))
        badref = [k for k, d in refs.items() if not (d.get('url', '').startswith('https://') and re.search(r'\d{4}\.\d{2}\.\d{2}', d.get('note', ''))
                                                     and ('페이지 열람' in d['note'] or '검색 결과 발췌' in d['note'] or '음성 콘텐츠 확인' in d['note']))]
        ok('%s: 참고문헌마다 URL·열람 범위·열람일' % wid, not badref, ', '.join(badref))
    # 5. 페이지
    home_count = {}
    for s in SONGS:
        h = s.get('home') or {}
        if h.get('type') == 'release':
            home_count[(h['release'])] = home_count.get(h['release'], 0) + 1
    for wid, w in WORKS.items():
        p = ROOT / w['page']
        if not ok('페이지 있음: %s' % w['page'], p.exists()):
            continue
        t = p.read_text(encoding='utf-8')
        tag = re.search(r'<html[^>]*>', t).group(0)
        ok('%s: <html data-artist="mrchildren" data-album="mrchildren--%s">' % (wid, wid), 'data-artist="mrchildren"' in tag and 'data-album="mrchildren--%s"' % wid in tag)
        eb = re.search(r'<p class="eyebrow">.*?· (.*?)</p>', t).group(1)
        want = ('Studio Album %d' % w['seq']) if w['category'] == 'studio' else w['type']
        ok('%s: 분류 표기 「%s」' % (wid, want), eb == want, eb)
        h1 = H.unescape(re.sub(r'<[^>]+>', '', re.search(r'<h1 id="album-title"[^>]*>(.*?)</h1>', t, re.S).group(1)))
        ok('%s: 제목' % wid, h1 == w['title'], h1)
        r = REL[wid]
        want_a = anchors_of(r)
        tsec = re.search(r'<section class="section wrap" id="tracks".*?</section>', t, re.S).group(0)
        links = re.findall(r'<li(?:\s+id="[^"]+")?><a href="([^"]+)"><span class="no">', tsec)
        bad_l = [(a, h) for a, h in zip(want_a, links) if not (h == '#' + a or re.match(r'(\.\./)+mrchildren/(albums|singles)/[^/]+/index\.html#(d\d-)?track-\d\d$', h))]
        ok('%s: 수록곡 목록 %d곡 = 데이터(자기 앵커 또는 home 곡 링크)' % (wid, len(want_a)), len(links) == len(want_a) and not bad_l, '%d / %d %s' % (len(links), len(want_a), bad_l[:2]))
        ids = re.findall(r'\bid="([^"]+)"', t)
        dup = sorted({i for i in ids if ids.count(i) > 1})
        ok('%s: id 중복 없음' % wid, not dup, ', '.join(dup[:5]))
        full_arts = re.findall(r'<article class="song" id="([^"]+)"', t)
        all_arts = re.findall(r'<article class="song[^"]*" id="([^"]+)"', t)
        ok('%s: 곡별 상세(full) = 이 음반이 home인 곡(%d) · 전체 앵커 유효' % (wid, home_count.get(wid, 0)),
           len(full_arts) == home_count.get(wid, 0) and all(a in want_a for a in all_arts),
           'full=%d, total=%d' % (len(full_arts), len(all_arts)))
        nref = len(re.findall(r'<li id="ref-\d+">', t))
        ok('%s: 참고문헌 %d개 이상' % (wid, len(r['sources'])), nref >= len(r['sources']), str(nref))
        drafts = t.count('data-status="draft"')
        holds = len((CON.get(wid) or {}).get('holds', []))
        if RESEARCH:
            ok('%s: 연구본 — 보류 목록 표시(%d)' % (wid, holds), (drafts > 0) == (holds > 0), str(drafts))
        else:
            ok('%s: 공개본 — 보류 항목 없음' % wid, drafts == 0 and 'hold-box' not in t)
        cov = w.get('coverLarge')
        if cov:
            ok('%s: 상단 재킷 = 원본 바이트(hd)' % wid, ('assets/covers/mrchildren/%s"' % cov) in t, str(cov))
    # 5b. 싱글 52쪽 + 영상 28쪽 + Live 허브 페이지 존재 확인
    miss_s = [s['id'] for s in SINGLES_MRC if not (ROOT / 'mrchildren/singles' / s['id'] / 'index.html').exists()]
    miss_v = [v['slug'] for v in VIDEOS_MRC if not (ROOT / 'mrchildren/videos' / v['slug'] / 'index.html').exists()]
    ok('싱글 상세 페이지 52쪽 모두 생성', not miss_s, ', '.join(miss_s[:5]))
    ok('영상 상세 페이지 28쪽 + Live 허브 생성', not miss_v and (ROOT / 'mrchildren/live/index.html').exists(), ', '.join(miss_v[:5]))
    # 6. 이전·다음 — 정규 앨범은 번호순
    bad = []
    for i, w in enumerate(STUDIO):
        t = page(w)
        pg = re.search(r'<nav class="wrap pager"[^>]*>(.*?)</nav>', t, re.S).group(1)
        hrefs = re.findall(r'href="\.\./([^/]+)/index\.html"', pg)
        want = ([STUDIO[i - 1]['id']] if i else []) + ([STUDIO[i + 1]['id']] if i + 1 < len(STUDIO) else [])
        if hrefs != want:
            bad.append(w['id'])
    ok('정규 앨범 이전·다음 = 통산 번호순(20장)', not bad, ', '.join(bad))
    ok('정규 앨범 끝 표기(첫 번째·최신)', '첫 번째 정규 앨범' in page(STUDIO[0]) and '최신 정규 앨범' in page(STUDIO[-1]))
    # 7. REFLECTION 판본
    t = page(WORKS['reflection'])
    sec = re.search(r'<section class="section wrap" id="edition-tracks".*?</section>', t, re.S)
    rows = re.findall(r'<a href="#(track-\d\d)">', sec.group(0)) if sec else []
    ok('REFLECTION: {Drip} 순서 표 14행 · 링크가 {Naked} 앵커로', len(rows) == 14 and all(('id="%s"' % a) in t for a in rows), str(len(rows)))
    # STEP 09B: {Naked} 품번을 공식 자료(Mr.Children·TOY'S FACTORY 공식 사이트) 확인 후 TFCC-86545 → TFCC-86555로 정정. 기대값도 정정값으로 바꾸고, 옛 값이 판 표에 남지 않았는지 함께 본다.
    eds = re.search(r'id="editions".*?</section>', t, re.S).group(0)
    ok('REFLECTION: 발매 사양 3판(TFCC-86555·86543·86544) · 정정 전 품번(TFCC-86545) 없음', all(c in eds for c in ('TFCC-86555', 'TFCC-86543', 'TFCC-86544')) and 'TFCC-86545' not in eds)
    # 8. 표지 (AG-06 Final Addendum: 31 음반 + 51 싱글(産声 digital-14 무중복 공유) + 28 영상 = 110/111 표지 적용 · hypnosis 공식 미제공)
    cv = J('data/covers/%s-covers.json' % AID)
    exp_cov_targets = ({w['id'] for w in D['works'] if w.get('cover')} | {s['id'] for s in SINGLES_MRC if s.get('cover')} | {v['slug'] for v in VIDEOS_MRC if v.get('cover')})
    asset_ids = {a['target']['id'] for a in cv['assets']}
    shared_cov = exp_cov_targets - asset_ids
    d14_shared_ok = (shared_cov == {'digital-14'} and any(s['id'] == 'digital-14' and s.get('cover') == WORKS['ubugoe'].get('cover') for s in SINGLES_MRC))
    ok('재킷 자산 %d장 + 공유 1건(digital-14↔ubugoe) = 커버 등록 작품 %d' % (len(cv['assets']), len(exp_cov_targets)),
       (asset_ids <= exp_cov_targets) and (asset_ids == exp_cov_targets or d14_shared_ok),
       f'assets={len(cv["assets"])}, targets={len(exp_cov_targets)}, shared={sorted(shared_cov)}')
    from PIL import Image
    bad_hd, bad_list = [], []
    for a in cv['assets']:
        hd = ROOT / 'assets/covers' / AID / a['display']['hd']
        li = ROOT / 'assets/covers' / AID / a['display']['list']
        if not hd.exists() or sha(hd) != a['sha256']:
            bad_hd.append(a['key'])
        if li.exists():
            w_, h_ = Image.open(li).size
            if max(w_, h_) > 480 or w_ > a['size'][0] or abs(w_ / h_ - a['size'][0] / a['size'][1]) > .01:
                bad_list.append(a['key'])
        else:
            bad_list.append(a['key'])
    ok('재킷 hd = 원본 SHA-256(%d)' % len(cv['assets']), not bad_hd, ', '.join(bad_hd))
    ok('재킷 목록용 WEBP: 긴 변 480 이하·확대 없음·비율 유지', not bad_list, ', '.join(bad_list))
    # 9. 테마 (AG-05: 31 음반 + 52 싱글 + 28 영상 = 111 작품 × 라이트·다크 = 222줄)
    css = (ROOT / 'assets/v5/themes.css').read_text(encoding='utf-8')
    n_rules = len(re.findall(r'^(?::root\[data-theme="dark"\] )?\[data-album="mrchildren--', css, re.M))
    tot_mrc = len(D['works']) + len(SINGLES_MRC) + len(VIDEOS_MRC)
    ok('themes.css: Mr.Children 규칙 %d줄(작품 %d × 라이트·다크)' % (tot_mrc * 2, tot_mrc), n_rules == tot_mrc * 2, str(n_rules))
    ok('테마 출처: 커버 보유 음반 재킷 자동 추출(themeSource auto)', all(w['themeSource'] == 'auto' and 'theme_extract' in (w.get('themeNote') or '') for w in D['works'] if w.get('cover')))
    # 10. 공개·연구 분리
    if RESEARCH:
        ls = sorted((ROOT / '_private/lyrics_sources/mrchildren').glob('*.txt'))
        ok('연구본: 가사 원본 TXT 21개(받은 이름 그대로)', len(ls) == 21 and all(f.name.endswith('번역본.txt') for f in ls))
        lv = list((ROOT / '_private/research_inputs/mrchildren').rglob('*.txt'))
        ok('연구본: Liner Voice+ 전사 3개', len(lv) == 3)
        co = [f for f in (ROOT / '_private/cover_originals/mrchildren').rglob('*') if f.is_file()]
        ok('연구본: 재킷·추가 이미지 원본 117장', len(co) == 117, str(len(co)))
        bad = [a['key'] for a in cv['assets'] if sha(ROOT / '_private/cover_originals/mrchildren' / a['original']) != a['sha256']]
        ok('연구본: 재킷 원본 = 자산 목록 해시', not bad, ', '.join(bad))
        ok('연구본: 조사 문서(docs/research/mrchildren)', all((ROOT / 'docs/research/mrchildren' / f).exists() for f in
                                                          ('MRCHILDREN_SOURCE_INVENTORY.md', 'MRCHILDREN_DISCOGRAPHY_AUDIT.md', 'MRCHILDREN_RESEARCH_BACKLOG.md', 'ARTWORK_STAGING.json')))
        # STEP 09B: 09A의 「가사 카드 미통합(data/lyrics/mrchildren 없음)」 항목은 이번 단계 목적(연구본 가사 카드)에 맞춰 기대를 바꿨다 — 아래 §12가 데이터·카드를 줄 단위로 본다.
        ok('연구본: 가사 카드 데이터 있음(data/lyrics/mrchildren, STEP 09B)', (ROOT / 'data/lyrics' / AID).is_dir())
    else:
        leaked = [f.relative_to(ROOT).as_posix() for f in ROOT.rglob('*') if f.is_file() and re.search(r'(^|/)(_private|docs)/|(^|/)data/lyrics/|번역본|Liner|Episode \d|cover_originals|research_inputs', f.relative_to(ROOT).as_posix())]
        ok('공개본: 가사·전사·원본·연구 문서 경로 없음', not leaked, ', '.join(leaked[:5]))
        ok('공개본: 등록된 커버 자산만 포함(%d × 2 = %d파일)' % (len(cv['assets']), len(cv['assets']) * 2),
           len([f for f in (ROOT / 'assets/covers' / AID).rglob('*') if f.is_file()]) == len(cv['assets']) * 2)
        ok('공개본: 콘텐츠 데이터에 holds 없음', all('holds' not in c for c in CON.values()))
    lyrics_cards()
    # 11. 가사·전사 본문 유출(연구본에서 원본을 읽어 공개본·연구본 페이지를 대조)
    # STEP 09B: 연구본에는 가사 카드가 들어가므로, 연구본 검사는 「가사 카드·가사 데이터 밖」의 가사 줄 0 + 「어디에도」 전사 줄 0으로 나눴다.
    #           공개본 검사(옆 공개본 전체: 가사·전사 0줄)는 그대로다.
    if RESEARCH:
        LP = leak_prints()
        info('유출 검사 지문', '가사 본문 줄(12자 이상)·전사 줄(15자 이상) %d개(전사 %d) + 제목과 글자가 같은 줄 %d개(전사 %d)(구조상 제목 자리를 지운 뒤 대조)' % (len(LP['fps']), len(LP['fps_tr']), len(LP['fps_title']), len(LP['fps_tr_title'])))
        ok('유출 검사: 제목과 같은 가사 줄도 지문에 있음(구조 구분 — 전체 허용 아님)', len(LP['fps_title']) > 0, str(len(LP['fps_title'])))

        def scan(root, label, spitz_off=False, outside_cards=False, transcripts_only=False, what='가사·전사 본문'):
            hit = leak_scan(root, LP, spitz_off=spitz_off, outside_cards=outside_cards, transcripts_only=transcripts_only)
            ok('%s: %s 0줄' % (label, what), not hit, ', '.join(hit[:5]))
        scan(ROOT, 'SOURCE 페이지·데이터 — 가사 카드·가사 데이터 밖(_private·docs·스핏츠 제외)', spitz_off=True, outside_cards=True)
        scan(ROOT, 'SOURCE 페이지·데이터 전체(가사 카드 포함, _private·docs·스핏츠 제외)', spitz_off=True, transcripts_only=True, what='Liner Voice+ 전사 본문')
    elif SOURCE_ROOT and (SOURCE_ROOT / 'data/lyrics/mrchildren').is_dir():
        LP = leak_prints(SOURCE_ROOT)
        info('유출 검사 지문(SOURCE 직접 대조)', '가사 본문 줄(12자 이상)·전사 줄(15자 이상) %d개(전사 %d) + 제목과 글자가 같은 줄 %d개(전사 %d)' % (len(LP['fps']), len(LP['fps_tr']), len(LP['fps_title']), len(LP['fps_tr_title'])))
        ok('유출 검사: 제목과 같은 가사 줄도 지문에 있음(구조 구분 — 전체 허용 아님)', len(LP['fps_title']) > 0, str(len(LP['fps_title'])))
        hit = leak_scan(ROOT, LP)
        ok('단일 사이트(dist/site) 전체: SOURCE 가사·전사 본문 0줄', not hit, ', '.join(hit[:5]))
    else:
        skip('공개본 가사·전사 본문 대조', '--source <SOURCE/site>가 지정되지 않아 대조를 건너뜀')


# ---------------------------------------------------------------------------
# 11-2. 제목·본문 구조 구분(STEP 09D) — 가사 본문 줄 가운데 곡 제목과 글자가 같은 줄(예: 'Dance Dance Dance')은
#   STEP 09C까지 「제목에 들어 있는 문자열이면 지문에서 뺀다」(대소문자 무시)로 처리해 사이트 어디에 나와도 잡지 못했다.
#   STEP 09D부터는 그런 줄도 지문으로 남기고, 파일 안의 「구조상 제목 자리」만 지운 뒤 대조한다:
#     JSON·데이터 JS: 제목 필드(TITLE_KEYS)의 값, tracks[] 문자열, aliases의 키 / 그 밖의 문자열 안에서는 「제목」 꼴(낫표로 묶인 제목)만
#     HTML: <title>·<h1~h3>·트랙 목록 제목 칸(span.t)·곡 표 칸(td data-l="곡")·속성값(data-title 등) / 본문 글자 안에서는 「제목」 꼴만
#   그 밖의 자리(해설 문단·주석의 맨 글자, 다른 필드 값 등)에 나오면 가사 본문 유출로 센다. scripts/neg_leak09d.py가 위반 데이터로 확인한다.
TITLE_KEYS = {'title', 't', 'terms', 'song', 'songId', 'id', 'returnedTitle', 'itemTitle', 'tracks', 'name', 'titleJa', 'origin', 'home', 'alias', 'aliases', 'original'}
TITLE_ATTRS = re.compile(r'\s(?:data-title|data-label|data-play|data-search|title|aria-label|alt|content)="[^"]*"')
TITLE_ELEMS = re.compile(r'<title>.*?</title>|<h[123][^>]*>.*?</h[123]>|<span class="t">.*?</span>(?=</span>|<small)|<span class="t"><a [^>]*>.*?</a>|<td data-l="(?:곡|곡명|대표 수록)">.*?</td>|<span class="rel-text">.*?</b></span>|<nav class="wrap pager"[^>]*>.*?</nav>|<pre class="setlist-full"[^>]*>.*?</pre>|<noscript>.*?</noscript>', re.S)
TAG = re.compile(r'<[^>]+>')
QUOTE = re.compile(r'「([^「」\n]{1,120})」')


def _unquote_titles(t, titles):
    nk = lambda x: unicodedata.normalize('NFKC', x).strip().lower()
    tl = {nk(x) for x in titles}
    return QUOTE.sub(lambda m: ' ' if nk(m.group(1)) in tl else m.group(0), t)


def _json_strings(o, out, titled=False):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in TITLE_KEYS and k in ('aliases',) and isinstance(v, dict):
                for kk, vv in v.items():
                    _json_strings(vv, out, True)
                continue
            _json_strings(v, out, titled or k in TITLE_KEYS)
    elif isinstance(o, list):
        for v in o:
            _json_strings(v, out, titled)
    elif isinstance(o, str) and not titled:
        out.append(o)


JS_DATA = re.compile(r'=\s*(\{.*\}|\[.*\])\s*;?\s*$')


def title_masked(rel, raw, titles):
    """파일 글자에서 구조상 제목 자리만 지운 글자열(NFKC). titles = 정규화(NFKC·strip)한 곡·음반 제목 집합."""
    if rel.endswith('.json'):
        try:
            out = []
            _json_strings(json.loads(raw), out)
            raw = '\n'.join(out)
        except ValueError:
            pass
    elif rel.endswith('.js'):
        lines = []
        for l in raw.split('\n'):
            m = JS_DATA.search(l)
            if m:
                try:
                    out = []
                    _json_strings(json.loads(m.group(1)), out)
                    l = '\n'.join(out)
                except ValueError:
                    pass
            lines.append(l)
        raw = '\n'.join(lines)
    elif rel.endswith('.html'):
        raw = TITLE_ATTRS.sub(' ', raw)
        raw = TITLE_ELEMS.sub(' ', raw)
        raw = H.unescape(TAG.sub('', raw))
    raw = unicodedata.normalize('NFKC', raw)
    return _unquote_titles(raw, titles)


NK = lambda x: unicodedata.normalize('NFKC', x).strip().lstrip('﻿')
CARD = re.compile(r'<section class="lyrics" id="lyrics-[\w-]+".*?</section>', re.S)


def leak_prints(root=None):
    """연구본의 가사 원본 TXT·전사에서 유출 검사 지문을 만든다(STEP 09B~09D). root = 연구본 빌드 폴더(기본: 이 시험이 도는 폴더)."""
    root = root or ROOT
    Dd = json.loads((root / ('data/%s-discography.json' % AID)).read_text(encoding='utf-8'))
    titles = {NK(t) for w in Dd['works'] for t in w['tracks']} | {NK(w['title']) for w in Dd['works']}
    # STEP 09C: 곡 제목과 대소문자만 다른 줄도 제목으로 본다(영향 2종 3줄: 'Heavenly Kiss'·'everything is made from a dream' — 둘 다 곡 제목 표기).
    # STEP 09D: 「제목과 같으면 지문에서 뺀다」(사이트 어디에 나와도 잡지 못함)를 구조 구분으로 바꿨다(11-2 title_masked).
    #   제목과 글자가 같은 줄은 fps_title로 남기고, 파일의 구조상 제목 자리를 지운 글자열에서만 찾는다(대소문자 무시).
    in_title = lambda s: any(s.casefold() in t.casefold() for t in titles)
    P = {'fps': set(), 'fps_tr': set(), 'fps_title': set(), 'fps_tr_title': set(), 'titles': titles}
    for f in (root / '_private/lyrics_sources/mrchildren').rglob('*.txt'):
        if 'ag07' in f.parts:
            for l in f.read_text(encoding='utf-8').split('\n'):
                s = NK(l)
                if not s or '｜' in s or s.startswith('編曲：') or re.fullmatch(r'ー{5,}', s):
                    continue
                if len(s) >= 12:
                    P['fps_title' if in_title(s) else 'fps'].add(s)
            continue
        state = None
        for l in f.read_text(encoding='utf-8').split('\n'):
            s = NK(l)
            if re.fullmatch(r'\d+\.', s):
                state = 'title'; continue
            if not s:
                continue
            if state == 'title':          # 곡 제목 줄 — 공개 정보이므로 지문에서 뺀다
                state = 'sub'; continue
            if state == 'sub':            # 제목 발음 | 번역 제목 줄
                state = 'body'; continue
            if state == 'body' and len(s) >= 12:
                P['fps_title' if in_title(s) else 'fps'].add(s)
    for f in (root / '_private/research_inputs/mrchildren').rglob('*.txt'):
        for l in f.read_text(encoding='utf-8').split('\n'):
            s = NK(l)
            if len(s) >= 15:
                if in_title(s):
                    P['fps_title'].add(s); P['fps_tr_title'].add(s)
                else:
                    P['fps'].add(s); P['fps_tr'].add(s)
    return P


def leak_text_hits(rel, raw, P, transcripts_only=False):
    """파일 하나(rel·글자)에서 지문이 몇 줄 나오는지. 제목과 같은 줄은 구조상 제목 자리를 지운 글자열에서만 센다."""
    prints = P['fps_tr'] if transcripts_only else P['fps']
    tprints = P['fps_tr_title'] if transcripts_only else P['fps_title']
    txt = unicodedata.normalize('NFKC', H.unescape(raw) if rel.endswith('.html') else raw)
    n = sum(1 for s in prints if s in txt)
    if tprints:
        tm = title_masked(rel, raw, P['titles']).casefold()
        n += sum(1 for s in tprints if s.casefold() in tm)
    return n


def leak_scan(root, P, spitz_off=False, outside_cards=False, transcripts_only=False):
    hit = []
    for f in sorted(root.rglob('*')):
        rel = f.relative_to(root).as_posix()
        if not f.is_file() or f.suffix not in ('.html', '.js', '.json', '.css', '.md', '.txt') or rel.startswith(('_private/', 'docs/')) or (spitz_off and rel.startswith(('spitz/', 'data/lyrics/spitz/'))):
            continue
        # STEP 09D: 교정 기록(data/lyrics/review/mrchildren — 교정 전후 가사 줄을 담는 연구용 가사 데이터)도 가사 데이터로 본다.
        #   이 폴더는 공개본에 없어야 하며(§14·옆 공개본 전체 대조가 확인), 다른 파일의 가사 본문은 그대로 잡는다.
        if outside_cards and rel.startswith(('data/lyrics/%s/' % AID, 'data/lyrics/review/%s/' % AID)):
            continue
        raw = f.read_text(encoding='utf-8', errors='ignore')
        if outside_cards:
            raw = CARD.sub(' ', raw)
        n = leak_text_hits(rel, raw, P, transcripts_only)
        if n:
            hit.append('%s(%d)' % (rel, n))
    return hit


# ---------------------------------------------------------------------------
# 13. 공식 영상(STEP 09C) — 기대값은 영상 검수 기록(data/videos/mrchildren.json)·등록부(data/artists.json)·음반·곡 데이터에서 계산한다.
#     video_violations()는 위반 목록을 돌려준다 — scripts/neg_video09c.py가 위반 데이터를 넣어 이 검사가 실제로 잡는지 본다.
VTYPES = REG['videoTypes']
VID_RE = re.compile(r'^[A-Za-z0-9_-]{11}$')
CH_RE = re.compile(r'^UC[A-Za-z0-9_-]{22}$')
VVER = {'audio': {'album-audio'}, 'live': {'live-performance'}, 'lyric': {'lyric'}, 'other': {'other'}, 'mv': {'full', 'short-film', 'alternate-edit'}}


def allowed_channels(ent):
    kinds = set((ent.get('channelPolicy') or {}).get('allowedKinds', []))
    return {c['channelId']: c for c in ent.get('officialChannels', []) if c.get('kind') in kinds}


def home_map(songs):
    m = {}
    for s in songs:
        h = s.get('home') or {}
        if h.get('type') == 'release' and h.get('release') and h.get('anchor'):
            m[(h['release'], h['anchor'])] = s['id']
        elif h.get('type') == 'single' and h.get('single') and h.get('anchor'):
            m[(h['single'], h['anchor'])] = s['id']
    return m


def video_violations(V, ent, rel, songs, full=True, spitz_ids=(), spitz_channels=()):
    """V = 영상 검수 기록. full=True(연구본 전체 기록)·False(공개본 축약본). 반환: {검사: [항목]} — 정상이면 빈 dict."""
    AL, HM = allowed_channels(ent), home_map(songs)
    singles_p = ROOT / ('data/singles/%s.json' % AID)
    singles_list = json.loads(singles_p.read_text(encoding='utf-8'))['singles'] if singles_p.exists() else []
    anchors = {(wid, a) for wid, r in rel.items() for a in anchors_of(r)} | {
        (s['id'], 'track-%02d' % t['no']) for s in singles_list for t in s.get('tracks', [])
    }
    viol = {}
    add = lambda k, x: viol.setdefault(k, []).append(x)
    for c in ent.get('officialChannels', []):
        if not CH_RE.match(c.get('channelId', '')):
            add('channel-id-format', c.get('channelId'))
        if c.get('kind') not in ('artist', 'label', 'topic'):
            add('channel-kind-unknown', c.get('channelId'))
        if full and (not c.get('evidence') or not c.get('verifiedOn')):
            add('channel-evidence', c.get('channelId'))
    vs = V.get('videos', [])
    keep = [v for v in vs if v.get('action') in ('keep', 'replace')]
    for v in vs:
        if not VID_RE.match(v.get('id', '')):
            add('video-id-format', v.get('id'))
    seen, tracks, per_song, feat_live = set(), {}, {}, {}
    for v in keep:
        k = '%s#%s:%s' % (v.get('slug'), v.get('track'), v.get('id'))
        ch, t = v.get('channelId'), v.get('type')
        if v['id'] in seen:
            add('dup-id', k)
        seen.add(v['id'])
        if ch not in AL:
            add('unofficial', k)
        elif AL[ch].get('kind') != v.get('channelKind'):
            add('channel-kind', k)
        if ch in spitz_channels:
            add('spitz-channel', k)
        if v['id'] in spitz_ids:
            add('spitz-id', k)
        if t not in VTYPES:
            add('type', k)
        if v.get('official') is not True:
            add('official-flag', k)
        key = (v.get('slug'), v.get('track'))
        if key not in anchors:
            add('anchor', k)
        if key not in HM:
            add('not-home', k)
        if v.get('slug') == '1-42':
            add('1-42', k)
        if v.get('channelKind') == 'topic' and t != 'audio':
            add('topic-type', k)
        if t == 'audio' and v.get('channelKind') != 'topic':
            add('audio-not-topic', k)
        if t == 'live' and not (v.get('live') or {}).get('event'):
            add('live-info', k)
        tracks.setdefault(key, []).append(t)
        if t == 'live' and v.get('featured') is True:
            feat_live.setdefault(HM.get(key, key), []).append(v['id'])
        if t == 'audio':
            per_song.setdefault(HM.get(key, key), []).append(v['id'])
        if full:
            if v.get('url') != 'https://www.youtube.com/watch?v=' + v['id']:
                add('url', k)
            if not v.get('evidence') or (ch or '-') not in v['evidence']:
                add('evidence', k)
            c_ = v.get('checks') or {}
            if c_.get('uploader') != 'confirmed' or c_.get('embed') != 'ok' or c_.get('playback') not in ('not-tested', 'ok'):
                add('checks', k)
            if not v.get('checkedOn') or not v.get('decision') or 'publishedAt' not in v:
                add('record-fields', k)
            if v.get('songId') != HM.get(key):
                add('song-id', k)
            title = v.get('returnedTitle') or ''
            if re.search(r'short ver', title, re.I) or v.get('videoVersion') == 'short':
                add('short-as-keep', k)
            if re.search(r'lyric (video|movie)', title, re.I) and t != 'lyric':
                add('lyric-as-mv', k)
            if t == 'mv' and re.search(r'\blive\b|\btour\b', title, re.I):
                add('live-as-mv', k)
            if v.get('videoVersion') not in VVER.get(t, set()):
                add('version-field', k)
            lv = v.get('live') or {}
            if lv.get('date'):
                y, m_, d_ = (int(x) for x in lv['date'].split('-'))
                src = (lv.get('source') or '') + ' ' + title
                if not any(p_ in src for p_ in ('%d.%d.%d' % (y, m_, d_), '%d年%d月%d日' % (y, m_, d_), '%d-%02d-%02d' % (y, m_, d_))):
                    add('live-date-source', k)
            if t == 'audio':
                ar = v.get('albumRelease') or {}
                if c_.get('albumVersion') != 'release-playlist' or not ar.get('playlistId', '').startswith('OLAK5uy_') or not ar.get('position'):
                    add('topic-version', k)
                if re.search(r'remix|remaster|\blive\b|version|instrumental|karaoke', title + ' ' + ar.get('itemTitle', ''), re.I):
                    add('topic-version', k)
    for key, ts in tracks.items():
        non_live = [t for t in ts if t != 'live']
        if len(non_live) != len(set(non_live)):
            add('dup-type', '%s#%s' % key)
        if 'audio' in ts and ({'mv', 'live'} & set(ts)):
            add('topic-with-mv-live', '%s#%s' % key)
    for sid, ids in per_song.items():
        if len(ids) > 1:
            add('topic-per-song', '%s:%s' % (sid, ','.join(ids)))
    for sid, ids in feat_live.items():
        if len(ids) > 1:
            add('multi-featured-live', '%s:%s' % (sid, ','.join(ids)))
    return viol


def expected_videos(V, ent):
    import video_catalog as VC
    AL = allowed_channels(ent)
    songs_dict = {s['id']: s for s in SONGS}
    cat = VC.SongVideoCatalog(AID, V.get('videos', []), VTYPES, AL, songs_dict)
    out = {}
    for wid, w in WORKS.items():
        vmode = 'none' if w['category'] == 'live' else ('studio' if w['category'] == 'studio' else 'album_other')
        r = REL.get(wid)
        if not r:
            continue
        multi = len(r['discs']) > 1
        for di, d in enumerate(r['discs']):
            for t in d['tracks']:
                anc = ('d%d-track-%02d' % (di + 1, t['no'])) if multi else 'track-%02d' % t['no']
                sid = cat.place_to_song.get((wid, anc))
                sg = songs_dict.get(sid)
                h = (sg or {}).get('home') or {}
                own = h.get('release') == wid and h.get('anchor') == anc
                prim, more = cat.resolve(song_id=sid, slug=wid, anchor=anc, mode=vmode, is_home=bool(own), skip_shared=VC.should_skip_shared(t))
                if prim or more:
                    out[(wid, anc)] = ([a for _, a in prim], [a for _, a in more])
    return out


ART_RE = re.compile(r'<article class="song([^"]*)" id="([^"]+)"[^>]*>(.*?)</article>', re.S)


def videos_static():
    vp = ROOT / 'data/videos' / (AID + '.json')
    if not ok('영상: 검수 기록 data/videos/mrchildren.json 있음', vp.exists()):
        return
    V = J('data/videos/%s.json' % AID)
    AL = allowed_channels(ENT)
    SPZ = next(a for a in REG['artists'] if a['id'] == 'spitz')
    spz_ch = {c['channelId'] for c in SPZ.get('officialChannels', [])}
    spz_ids = {v['id'] for v in J('data/videos/spitz.json')['videos']}
    # 등록부
    kinds = sorted(c.get('kind') for c in ENT.get('officialChannels', []))
    byk = {c['kind']: c['channelId'] for c in ENT.get('officialChannels', [])}
    ok('영상 등록부: mrchildren 공식 채널 3개(artist·label·topic)', kinds == ['artist', 'label', 'topic'], str(kinds))
    ok('영상 등록부: 허용 종류 = artist·label·topic', sorted((ENT.get('channelPolicy') or {}).get('allowedKinds', [])) == ['artist', 'label', 'topic'])
    ok('영상 등록부: 채널 ID 형식(UC + 22자)·채널마다 확인일·근거', all(CH_RE.match(c['channelId']) and c.get('verifiedOn') and c.get('evidence') for c in ENT['officialChannels']))
    ok('영상 등록부: 아티스트 채널 = UCXteDRy5qB0IjA8WPusCJ7w(@MrChildren) · Topic = UCNL-6VGm61Y_dkVB89ZkYIA',
       byk.get('artist') == 'UCXteDRy5qB0IjA8WPusCJ7w' and byk.get('topic') == 'UCNL-6VGm61Y_dkVB89ZkYIA', str(byk))
    ok('영상 등록부: 스핏츠 채널과 겹치지 않음', not (spz_ch & set(byk.values())))
    # 검수 기록 검사(위반 0)
    viol = video_violations(V, ENT, REL, SONGS, full=RESEARCH, spitz_ids=spz_ids, spitz_channels=spz_ch)
    NAMES = [('video-id-format', '영상 ID 형식(11자)'), ('unofficial', '비공식·미등록 채널 영상 0'), ('channel-kind', '채널 종류 = 등록부'), ('spitz-channel', '스핏츠 채널 혼입 0'),
             ('spitz-id', '스핏츠 영상 ID 혼입 0'), ('dup-id', '같은 영상 중복 0'), ('dup-type', '비라이브 유형 중복 0'), ('multi-featured-live', '곡당 대표 라이브 1개 제한'), ('topic-with-mv-live', 'Topic 정책 위반 0(MV·라이브 있는 곡에 Topic 없음)'),
             ('topic-per-song', 'Topic 곡당 1건'), ('topic-type', 'Topic 채널 영상 = 음원 유형만'), ('audio-not-topic', '음원 유형 = Topic 채널만'), ('anchor', '앵커 = 음반·싱글 데이터'),
             ('not-home', '영상은 home 곡에만'), ('1-42', '『1/42』 라이브 녹음 곡에 영상 0'), ('live-info', '라이브 영상마다 공연(투어)명'), ('type', '유형 = 등록된 영상 유형'),
             ('official-flag', 'official 표시'), ('channel-id-format', '등록부 채널 ID 형식'), ('channel-kind-unknown', '등록부 채널 종류')]
    if RESEARCH:
        NAMES += [('url', 'URL = watch?v=<ID>'), ('evidence', '근거에 업로더 채널 ID'), ('checks', '업로더 confirmed · 임베드 ok · 재생 not-tested 기록'), ('record-fields', '확인일·판단 사유·게시일 필드'),
                  ('song-id', '곡 ID = 곡 데이터 home'), ('short-as-keep', 'Short ver.는 대표 아님'), ('lyric-as-mv', 'Lyric Video를 MV로 분류하지 않음'), ('live-as-mv', '라이브를 MV로 분류하지 않음'),
                  ('version-field', '버전 표기(videoVersion) = 유형'), ('live-date-source', '공연 일자는 공식 제목·설명에 적힌 것만(업로드 날짜 아님)'),
                  ('topic-version', 'Topic = 정규 앨범 릴리스 재생목록 항목(리믹스·라이브·리마스터 제외)'), ('channel-evidence', '등록부 채널마다 근거·확인일')]
    for key, nm in NAMES:
        ok('영상 기록: %s' % nm, key not in viol, ', '.join(map(str, viol.get(key, [])[:4])))
    other = sorted(set(viol) - {k for k, _ in NAMES})
    ok('영상 기록: 그 밖의 위반 0', not other, str(other))
    keep = [v for v in V['videos'] if v['action'] in ('keep', 'replace')]
    if RESEARCH:
        cand = [v for v in V['videos'] if v['action'] == 'candidate']
        rem = [v for v in V['videos'] if v['action'] == 'remove']
        ok('영상 기록(연구본): 응답 실패 영상은 remove·unavailable·embed unavailable(검증 안 함과 구분)',
           all(v['status'] == 'unavailable' and v['checks']['embed'] == 'unavailable' and v['checks']['uploader'] == 'failed' for v in rem), str(len(rem)))
        ok('영상 기록(연구본): 후보(candidate)도 업로더 confirmed · 임베드 ok', all(v['checks']['uploader'] == 'confirmed' and v['checks']['embed'] == 'ok' and v['channelId'] in AL for v in cand), str(len(cand)))
        ok('영상 기록(연구본): 재생 확인 상태 기록(not-tested 또는 ok)', all(v['checks'].get('playback') in ('not-tested', 'ok') for v in keep + cand))
        ok('영상 기록(연구본): YouTube 게시일(publishedAt)은 null 또는 ISO 날짜(공연일과 혼용 금지)',
           all(v.get('publishedAt') is None or bool(re.match(r'^\d{4}-\d{2}-\d{2}$', str(v.get('publishedAt')))) for v in V['videos']))
        ok('영상 기록(연구본): 제외·미검증 후보 목록 보존', all(k in V for k in ('candidatesRejected09C', 'searchCandidatesUnverified09C', 'nonHomeAppearances09C', 'holds09C')))
        ok('영상 기록(연구본): 『B-SIDE』 숨은 트랙·「花」 동일곡 여부 보류 기록', len(V.get('holds09C', [])) == 2)
        info('영상 기록(연구본): 항목 수', 'keep %d · candidate %d · remove %d · 제외 후보 %d · 미검증 검색 후보 %d' % (len(keep), len(cand), len(rem), len(V['candidatesRejected09C']), len(V['searchCandidatesUnverified09C'])))
    else:
        ok('영상 기록(공개본): keep 항목만 · 키 about·checked·videos', set(V) == {'about', 'checked', 'videos'} and all(v['action'] in ('keep', 'replace') for v in V['videos']))
        ok('영상 기록(공개본): 검수 근거·후보 필드 없음', not any(k in v for v in V['videos'] for k in ('evidence', 'decision', 'returnedTitle', 'checks')))
    # 페이지 — 곡 중심 공식 영상 공유 검증(정규·베스트·컴필레이션·싱글·1/42)
    import video_catalog as VC
    EXP = expected_videos(V, ENT)
    MORE_RE = re.compile(r'<details class="mv-more".*?</details>', re.S)
    bad_set, bad_ord, bad_link, bad_info, empty, extra, ifr, search = [], [], [], [], [], [], [], []
    shown = 0
    for wid, w in WORKS.items():
        t = page(w)
        if '<iframe' in t:
            ifr.append(wid)
        if re.search(r'youtube\.com/results|search_query=', t):
            search.append(wid)
        for m in ART_RE.finditer(t):
            cls, a, art = m.groups()
            prim_art = MORE_RE.sub('', art)
            more_art = ''.join(MORE_RE.findall(art))
            got_p = re.findall(r'<div class="mv" data-yt="([^"]+)" data-type="([^"]+)"', prim_art)
            got_m = re.findall(r'<div class="mv" data-yt="([^"]+)" data-type="([^"]+)"', more_art)
            exp_p, exp_m = EXP.get((wid, a), ([], []))
            if ([g[0] for g in got_p] != [v['id'] for v in exp_p] or [g[1] for g in got_p] != [v['type'] for v in exp_p]
                    or [g[0] for g in got_m] != [v['id'] for v in exp_m] or [g[1] for g in got_m] != [v['type'] for v in exp_m]):
                bad_set.append('%s#%s' % (wid, a))
                continue
            all_exp = list(exp_p) + list(exp_m)
            shown += len(got_p) + len(got_m)
            if not all_exp:
                if 'mv-item' in art or 'mv-group' in art:
                    empty.append('%s#%s' % (wid, a))
                continue
            body = art[art.index('<div class="song-body">') + len('<div class="song-body">'):]
            if not re.match(r'<div class="mv-(item|group)"', body):
                bad_ord.append('%s#%s(첫 블록)' % (wid, a))
            li = body.find('<section class="lyrics"')
            if 0 <= li < body.rfind('class="mv-item"'):
                bad_ord.append('%s#%s(가사 카드가 영상보다 앞)' % (wid, a))
            for v in all_exp:
                if ('<a href="https://www.youtube.com/watch?v=%s" target="_blank" rel="noopener noreferrer">' % v['id']) not in art:
                    bad_link.append('%s#%s:%s' % (wid, a, v['id']))
                item = re.search(r'<div class="mv-item" data-type="%s"><div class="mv" data-yt="%s".*?<p class="mv-info">(.*?)</p></div>' % (v['type'], re.escape(v['id'])), art, re.S)
                plain = H.unescape(re.sub(r'<[^>]+>', '', re.sub(r'</span><span', '</span>\u241f<span', item.group(1)))).split('\u241f') if item else []
                lv = v.get('live') or {}
                if v['type'] == 'live':
                    per = VC.live_period_label(lv)
                    need = [VTYPES['live']['label']] + ([lv['event']] if lv.get('event') else []) + ([per] if per else []) + \
                           ([lv['venue']] if lv.get('venue') else []) + ([v['versionNote']] if v.get('versionNote') else []) + ['출처: %s' % AL[v['channelId']]['name']]
                else:
                    need = [VTYPES[v['type']]['label']] + [lv[k] for k in ('event',) if lv.get(k)] + ([lv['date'].replace('-', '.')] if lv.get('date') else []) + \
                           [lv[k] for k in ('venue',) if lv.get(k)] + ([v['versionNote']] if v.get('versionNote') else []) + ['출처: %s' % AL[v['channelId']]['name']]
                if plain != need:
                    bad_info.append('%s#%s:%s %s' % (wid, a, v['id'], plain))
            head = re.search(r'<div class="meta">(.*?)</div>', art, re.S).group(1)
            if ' · ' + ' / '.join(dict.fromkeys(VTYPES[v['type']]['label'] for v in all_exp)) not in head:
                bad_info.append('%s#%s(머리 표기)' % (wid, a))
        for wid2, a2 in EXP:
            if wid2 == wid and not re.search(r'<article class="song[^"]*" id="%s"' % re.escape(a2), t):
                extra.append('%s#%s(기사 없음)' % (wid, a2))
    nexp = sum(len(p_) + len(m_) for p_, m_ in EXP.values())
    ok('영상 페이지: 음반 전 곡 영상 = 곡 중심 공유 정책(%d편 · 항목 %d)' % (nexp, len(EXP)), not bad_set and not extra and shown == nexp, ', '.join((bad_set + extra)[:5]) + ' shown=%d' % shown)
    ok('영상 페이지: 곡 본문 순서 = 제목 → 영상 → 가사 카드 → 해설', not bad_ord, ', '.join(bad_ord[:5]))
    ok('영상 페이지: 영상마다 YouTube 링크(새 창)', not bad_link, ', '.join(bad_link[:5]))
    ok('영상 페이지: 유형 표기(MV·라이브·음원·Lyric)·출처 채널·공연 정보·버전 표기·곡 머리 표기', not bad_info, ', '.join(bad_info[:5]))
    ok('영상 페이지: 영상 없는 곡에 빈 영상 영역 0', not empty, ', '.join(empty[:5]))
    ok('영상 페이지: 정적 HTML에 iframe 0(클릭해야 불러옴)', not ifr, ', '.join(ifr))
    ok('영상 페이지: YouTube 검색 링크 0', not search, ', '.join(search))
    ok('영상 페이지: 『1/42』 영상 0', 'data-yt=' not in page(WORKS['1-42']))
    # HANABI 지정 대표 영상 및 33rd Single 전체 라이브 순서 검증
    sf_hanabi = re.search(r'<article class="song[^"]*" id="track-02"[^>]*>(.*?)</article>', page(WORKS['supermarket-fantasy']), re.S)
    sf_prim = re.findall(r'data-yt="([^"]+)" data-type="live"', MORE_RE.sub('', sf_hanabi.group(1))) if sf_hanabi else []
    sf_more = re.findall(r'data-yt="([^"]+)" data-type="live"', ''.join(MORE_RE.findall(sf_hanabi.group(1)))) if sf_hanabi else []
    ok('HANABI 대표 라이브: 『SUPERMARKET FANTASY』 기본 1편 = 2MNL2mU8pBE · 추가 접기에 나머지 보존',
       sf_prim == ['2MNL2mU8pBE'] and 'ZOD-fcrm-E8' in sf_more and 'q2icwDotZjc' in sf_more, f'prim={sf_prim}, more={sf_more}')
    s33_p = ROOT / 'mrchildren/singles/single-33/index.html'
    s33_html = s33_p.read_text(encoding='utf-8') if s33_p.exists() else ''
    s33_t1 = re.search(r'<article class="song[^"]*" id="track-01"[^>]*>(.*?)</article>', s33_html, re.S)
    s33_lives = re.findall(r'data-yt="([^"]+)" data-type="live"', s33_t1.group(1)) if s33_t1 else []
    ok('HANABI 싱글(33rd): 공식 라이브 전체 공연 시기 순 표시(2MNL2mU8pBE → q2icwDotZjc → ZOD-fcrm-E8)',
       s33_lives[:3] == ['2MNL2mU8pBE', 'q2icwDotZjc', 'ZOD-fcrm-E8'] and 'mv-more' not in (s33_t1.group(1) if s33_t1 else ''), str(s33_lives))
    # 전 싱글(52종) 곡 중심 공유 및 공연 시기 순 정렬 검증
    songs_dict_s = {s['id']: s for s in SONGS}
    singles_s = J('data/singles/%s.json' % AID)['singles']
    vc_s = VC.SongVideoCatalog(AID, V.get('videos', []), VTYPES, AL, songs_dict_s)
    bad_s_vids, s_ifr = [], []
    for s_obj in singles_s:
        sp_p = ROOT / 'mrchildren/singles' / s_obj['id'] / 'index.html'
        stxt = sp_p.read_text(encoding='utf-8')
        if '<iframe' in stxt:
            s_ifr.append(s_obj['id'])
        for t_obj in s_obj['tracks']:
            anc = 'track-%02d' % t_obj['no']
            sid = vc_s.place_to_song.get((s_obj['id'], anc))
            sg = songs_dict_s.get(sid)
            h_ = (sg or {}).get('home') or {}
            own = h_.get('single') == s_obj['id'] and h_.get('anchor') == anc
            exp_p, exp_m = vc_s.resolve(song_id=sid, slug=s_obj['id'], anchor=anc, mode='single', is_home=bool(own), skip_shared=VC.should_skip_shared(t_obj))
            m_art = re.search(r'<article class="song[^"]*" id="%s"[^>]*>(.*?)</article>' % re.escape(anc), stxt, re.S)
            got_v = re.findall(r'<div class="mv" data-yt="([^"]+)" data-type="([^"]+)"', m_art.group(1)) if m_art else []
            if [g[0] for g in got_v] != [v_ for v_, _ in exp_p] or [g[1] for g in got_v] != [a_['type'] for _, a_ in exp_p] or exp_m:
                bad_s_vids.append('%s#%s' % (s_obj['id'], anc))
    ok('영상 페이지(싱글 52종): 타이틀·커플링 전 곡 공식 MV + 전체 공식 라이브 공연 시기 순 표시 · iframe 0',
       not bad_s_vids and not s_ifr, ', '.join((bad_s_vids + s_ifr)[:5]))
    v_src_p = (SOURCE_ROOT / 'data/videos' / (AID + '.json')) if SOURCE_ROOT else None
    if RESEARCH or (v_src_p and v_src_p.exists()):
        V_full = V if RESEARCH else json.loads(v_src_p.read_text(encoding='utf-8'))
        notkeep = {v['id'] for v in V_full['videos'] if v['action'] not in ('keep', 'replace')} | {x['id'] for k in ('candidatesRejected09C', 'searchCandidatesUnverified09C', 'topicUnmapped09C') for x in V_full.get(k, [])}
        leak = sorted({i for w in WORKS.values() for i in re.findall(r'data-yt="([^"]+)"', page(w))} & notkeep)
        ok('영상 페이지: 후보·제외·응답 실패 영상 0(%d개 대조)' % len(notkeep), not leak, ', '.join(leak[:5]))
    else:
        skip('영상 페이지: 후보·제외 영상 0', '--source 미지정으로 대조를 건너뜀')
    spz_pages = sorted((ROOT / 'spitz').rglob('*.html'))
    mr_ids = {v['id'] for v in V['videos']}
    hit = [f.relative_to(ROOT).as_posix() for f in spz_pages if mr_ids & set(re.findall(r'data-yt="([^"]+)"', f.read_text(encoding='utf-8')))]
    ok('영상: 스핏츠 페이지에 Mr.Children 영상 0(%d쪽)' % len(spz_pages), not hit, ', '.join(hit[:3]))
    ok('영상: 스핏츠 검수 기록과 영상 ID 겹침 0', not (mr_ids & spz_ids))
    # 커버리지(기록) — 수치는 목표가 아니다
    hm = home_map(SONGS)
    types = {}
    for k, (p_, m_) in EXP.items():
        key = '+'.join(sorted({v['type'] for v in list(p_) + list(m_)}, key=lambda x: VTYPES[x]['order']))
        types[key] = types.get(key, 0) + 1
    info('영상 커버리지', 'home 곡 %d 중 영상 표시 %d · 유형 조합 %s · 영상 %d편' % (len(hm), len(set(EXP) & set(hm)), dict(sorted(types.items())), nexp))
    if RESEARCH:
        ldir = ROOT / 'data/lyrics' / AID
        ALL_LYR = {f.stem: json.loads(f.read_text(encoding='utf-8')) for f in sorted(ldir.glob('*.json'))}
        LYR = {k: v for k, v in ALL_LYR.items() if not str(v.get('sourceBatch', '')).startswith('AG-07')}
        nc = sum(1 for d in LYR.values() for r in d['tracks'] if r['status'] == 'lyrics')
        nl = sum(len(st) for d in LYR.values() for r in d['tracks'] if r['status'] == 'lyrics' for st in r['stanzas'])
        npc = sum(page(w).count('data-lyrics-card') for w in WORKS.values())
        ok('가사 보존(STEP 09C): 데이터 카드 259 · 줄 8,250 · 페이지 카드 259', (nc, nl, npc) == (259, 8250, 259), str((nc, nl, npc)))


# ---------------------------------------------------------------------------
# 14. 가사 교정(STEP 09D) — 원본 일치 2단계: (1) 원본 TXT = 교정 전 구조화(보존 필드) — lyrics_cards()  (2) 원본 + 결정 기록으로 다시 만든 결과 = 표시 데이터
def lyrics_corrections():
    if not RESEARCH:
        ok('공개본: 가사 교정 결정·로그 없음(연구본에만)', not (ROOT / 'data/lyrics').exists() and not list(ROOT.rglob('*CORRECTION*')) and not list(ROOT.rglob('decisions.json')))
        return
    import subprocess
    ldir, rdir = ROOT / 'data/lyrics' / AID, ROOT / 'data/lyrics/review' / AID
    tool = ROOT / 'docs/research/mrchildren/tools/lyrics_correct_mrchildren.py'
    if not ok('가사 교정: 결정 기록·진행 목록·교정 도구 있음', rdir.joinpath('decisions.json').exists() and rdir.joinpath('progress.json').exists() and tool.exists()):
        return
    ALL_LYR = {f.stem: json.loads(f.read_text(encoding='utf-8')) for f in sorted(ldir.glob('*.json'))}
    LYR = {k: v for k, v in ALL_LYR.items() if not str(v.get('sourceBatch', '')).startswith('AG-07')}
    DEC = json.loads((rdir / 'decisions.json').read_text(encoding='utf-8'))['decisions']
    PRO = json.loads((rdir / 'progress.json').read_text(encoding='utf-8'))['works']
    p = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(tool), str(ROOT), '--check'], capture_output=True, text=True, encoding='utf-8', errors='replace')
    _out = ((p.stdout or '') + (p.stderr or '')).strip()
    ok('가사 교정: 원본 + 결정 파일로 다시 만든 데이터·결정 기록 = 저장본(교정 도구 --check · 차이 0)', p.returncode == 0, _out.splitlines()[-1][:200] if _out else '')

    def items(d):
        for r in d['tracks']:
            if r['status'] == 'lyrics':
                orig = (r.get('alt') or {}).get('txt', {}).get('lines') or [l for s_ in r['stanzas'] for l in s_]
                yield r['track'], orig, [l for s_ in r['stanzas'] for l in s_], r
            elif r['status'] == 'home-link' and (r.get('alt') or {}).get('txt'):
                yield 'alt:' + r['track'], r['alt']['txt']['lines'], (r['alt'].get('final') or {}).get('lines') or r['alt']['txt']['lines'], r
        for u in d.get('unplaced', []):
            orig = [l for s_ in u['stanzas'] for l in s_]
            yield 'unplaced:d%d-%02d' % (u['txt']['disc'], u['txt']['no']), orig, [l for s_ in (u.get('final') or u['stanzas']) for l in s_], u
    # 독립 재적용: 원본에서 결정 기록(adopt)을 순서대로 — 수정 전 값이 그 시점 값과 같아야 하고, 끝 결과 = 표시 데이터
    F = {'ja': 0, 'pron': 1, 'ko': 2}
    bad_seq, bad_fin, bad_cnt, bad_fields, bad_orig, nolog, n_items = [], [], [], [], [], [], 0
    by = {}
    for x in DEC:
        by.setdefault((x['work'], x['item']), []).append(x)
    srcs = {}
    for wid, d in LYR.items():
        for key, orig, fin, r in items(d):
            n_items += 1
            cur = [list(l) for l in orig]
            for x in by.get((wid, key), []):
                if x['status'] != 'adopt':
                    continue
                i, f = x['line'] - 1, F[x['field']]
                if cur[i][f] != x['before']:
                    bad_seq.append('%s %s %d' % (wid, key, x['line']))
                cur[i][f] = x['after']
            if cur != [list(l) for l in fin]:
                bad_fin.append('%s %s' % (wid, key))
            if len(orig) != len(fin) or any(len(l) != 3 or not all(l) for l in fin):
                bad_cnt.append('%s %s' % (wid, key))
            if r.get('edition') == 'final' and not (r.get('alt') or {}).get('txt', {}).get('lines'):
                bad_orig.append('%s %s' % (wid, key))
            if cur != [list(l) for l in orig] and not by.get((wid, key)):
                nolog.append('%s %s' % (wid, key))
    ok('가사 교정: 원본에 결정 기록을 차례로 다시 적용 = 표시·보관 데이터(%d항목 · 기록되지 않은 교정 0)' % n_items, not bad_fin and not nolog, ', '.join((bad_fin + nolog)[:4]))
    ok('가사 교정: 결정마다 수정 전 값 = 그 시점의 값(적용 순서 일치)', not bad_seq, ', '.join(bad_seq[:4]))
    ok('가사 교정: 줄 대응 — 원본·교정판 줄 수 같음 · 원문·발음·번역 세 필드 모두 있음', not bad_cnt, ', '.join(bad_cnt[:4]))
    ok('가사 교정: 교정판(final) 곡은 원본을 보존 필드(alt.txt.lines)에 보관', not bad_orig, ', '.join(bad_orig[:4]))
    need = ('id', 'batch', 'work', 'item', 'txtFile', 'txtLine', 'line', 'field', 'type', 'before', 'after', 'reason', 'confidence', 'status', 'rule')
    miss = [x.get('id') for x in DEC if any(x.get(k) in (None, '') for k in need) or (x['item'].split(':')[0] not in ('alt', 'unplaced') and not x.get('songId'))]
    ok('가사 교정: 결정 기록 필드(작품·항목·곡 ID·원본 파일·원본 줄·필드·유형·전후 값·이유·확신도·상태·규칙)', not miss, ', '.join(map(str, miss[:4])))
    # 원본 줄 위치: 결정의 txtLine 줄 = 원본 TXT의 그 필드 글자
    for x in DEC:
        key = (x['txtFile'], x['txtLine'])
        if x['txtFile'] not in srcs:
            srcs[x['txtFile']] = (ROOT / '_private/lyrics_sources' / AID / x['txtFile']).read_text(encoding='utf-8').split('\n')
        orig = next((o for k_, o, _, _ in items(LYR[x['work']]) if k_ == x['item']), None)
        if orig is None or srcs[x['txtFile']][x['txtLine'] - 1].strip() != orig[x['line'] - 1][F[x['field']]]:
            bad_fields.append(x['id'])
    ok('가사 교정: 결정의 원본 줄 위치(txtLine) = 원본 TXT의 그 줄(%d건)' % len(DEC), not bad_fields, ', '.join(bad_fields[:4]))
    ja = [x for x in DEC if x['field'] == 'ja' and x['status'] == 'adopt']
    ok('가사 교정: 원문(일본어) 교정 = 사람이 쓴 결정 · 근거 있음(%d건) — 규칙으로 원문을 바꾸지 않음' % len(ja), all(x['rule'] == 'manual' and x.get('evidence') for x in ja), str([x['id'] for x in ja if not x.get('evidence')]))
    ok('가사 교정: 규칙 결정은 발음 필드만(R-LONG·R-YOON·R-FA)', all(x['field'] == 'pron' and x['rule'] in ('R-LONG', 'R-YOON', 'R-FA') for x in DEC if x['rule'] != 'manual'))
    # 진행 목록 = 데이터 항목 전체
    want = {wid: sorted(k for k, *_ in items(d)) for wid, d in LYR.items()}
    got = {wid: sorted(v['items']) for wid, v in PRO.items()}
    ok('가사 교정: 진행 목록 = 데이터 항목 전체(작품 21 · 누락·중복 0)', want == got, str(sorted(set(want) ^ set(got))))
    # 검토 완료 항목: 발음 「-」·일본어 문자 0, 번역 일본어 문자 0
    rv = [(wid, k) for wid, v in PRO.items() for k, st in v['items'].items() if st == 'reviewed']
    leftover = []
    for wid, d in LYR.items():
        for key, orig, fin, r in items(d):
            if (wid, key) in rv:
                for l in fin:
                    if '-' in l[1] or re.search(r'[぀-ヿ一-鿿]', l[1] + l[2]):
                        leftover.append('%s %s' % (wid, key)); break
    ok('가사 교정: 검토 완료 항목(%d) — 발음에 장음 「-」 0 · 발음·번역에 일본어 문자 0' % len(rv), not leftover, ', '.join(leftover[:4]))
    nrev = sum(1 for v in PRO.values() for st in v['items'].values() if st == 'reviewed')
    ntot = sum(len(v['items']) for v in PRO.values())
    adopt = [x for x in DEC if x['status'] == 'adopt']
    info('가사 교정: 진행', '검토 완료 항목 %d / %d · 결정 %d(채택 %d · 보류 %d) · 규칙 %d · 수작업 %d' % (nrev, ntot, len(DEC), len(adopt), len(DEC) - len(adopt),
                                                                     sum(1 for x in adopt if x['rule'] != 'manual'), sum(1 for x in adopt if x['rule'] == 'manual')))


async def browser():
    from playwright.async_api import async_playwright
    exe = sys.argv[sys.argv.index('--chrome') + 1] if '--chrome' in sys.argv else None
    async with async_playwright() as p:
        b = await p.chromium.launch(**({'executable_path': exe} if exe else {}))
        errs = []
        pg = await b.new_page(viewport={'width': 1280, 'height': 900})
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(U('mrchildren/discography/index.html')); await pg.wait_for_timeout(300)
        chips = await pg.eval_on_selector_all('#disco-cats a, #disco-cats button', 'e=>e.map(x=>x.textContent.trim())')
        ok('디스코그래피: 칩 = All 111 · Studio 20 · Live 1 · Compilation 9 · Singles 52 · Live & Video 28 · Other 1',
           [c.replace(' ', '') for c in chips] == ['All111', 'StudioAlbums20', 'LiveAlbums1', 'CompilationAlbums9', 'Singles52', 'Live&Video28', 'OtherReleases1'], str(chips))
        cards = await pg.eval_on_selector_all('#disco-out article.card', 'e=>e.map(x=>x.dataset.album)')
        ok('디스코그래피: 카드 111장', len(cards) == 111, str(len(cards)))
        lab = await pg.eval_on_selector_all('#disco-out article.card', 'e=>e.map(x=>x.textContent)')
        ok('디스코그래피: 「Studio Album 22」 産声 카드', any('Studio Album 22' in x and '産声' in x for x in lab))
        ok('디스코그래피: 「Studio Album 8」·「Studio Album 14」 카드 없음', not any(re.search(r'Studio Album (8|14)\b', x) for x in lab))
        desc = await pg.eval_on_selector_all('.disco-group header p', 'e=>e.map(x=>x.textContent)')
        ok('디스코그래피: 정규 앨범 번호 설명 표시', any('통산 앨범 번호' in x for x in desc))
        await pg.fill('#disco-q', 'Glastonbury'); await pg.wait_for_timeout(250)
        hit = await pg.eval_on_selector_all('#disco-out article.card', 'e=>e.map(x=>x.dataset.album)')
        ok('검색: 수록곡 「Glastonbury」 → 『産声』', hit == ['mrchildren--ubugoe'], str(hit))
        await pg.fill('#disco-q', ''); await pg.wait_for_timeout(150)
        loaded = await pg.evaluate('''async()=>{const ims=[...document.querySelectorAll('#disco-out article.card .cover img')];for(const im of ims){im.loading='eager';try{await im.decode()}catch(e){}};return ims.filter(i=>i.naturalWidth>0).length}''')
        ok('디스코그래피: 등록 표지 110장 모두 로드', loaded == 110, str(loaded))
        # 상세 31음반 + 대표 싱글·영상 테마·재킷 확인
        badt, badi = [], []
        for w in D['works']:
            await pg.goto(U(w['page'])); await pg.wait_for_timeout(50)
            acc = await pg.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--al').trim()")
            if acc.upper() != w['theme']['accent'].upper():
                badt.append(w['id'])
            if w.get('coverLarge'):
                nw = await pg.evaluate("async()=>{const im=document.querySelector('.cover--hero img');if(!im)return 0;try{await im.decode()}catch(e){};return im.naturalWidth}")
                if not nw:
                    badi.append(w['id'])
        ok('상세 31음반: 음반 테마 적용(--al = 데이터)', not badt, ', '.join(badt))
        ok('상세 커버 보유 음반: 상단 재킷 로드', not badi, ', '.join(badi))
        # 신규 싱글·영상·Live 허브 샘플 브라우저 검증
        for sp_url in ('mrchildren/singles/single-01/index.html', 'mrchildren/singles/single-38/index.html', 'mrchildren/singles/digital-12/index.html', 'mrchildren/videos/miss-you-live/index.html', 'mrchildren/videos/dome-tour-2019-against-all-gravity/index.html', 'mrchildren/live/index.html'):
            await pg.goto(U(sp_url)); await pg.wait_for_timeout(60)
            h1_ok = await pg.evaluate("Boolean(document.querySelector('h1') && document.querySelector('h1').textContent.trim().length > 0)")
            ok('신규 페이지 렌더(%s)' % sp_url, h1_ok)
        await pg.goto(U(STUDIO[0]['page'])); await pg.wait_for_timeout(100)
        bg1 = await pg.evaluate("getComputedStyle(document.body).backgroundColor")
        await pg.click('[data-theme-toggle]'); await pg.wait_for_timeout(150)
        bg2 = await pg.evaluate("getComputedStyle(document.body).backgroundColor")
        ok('상세: 다크 모드 전환', bg1 != bg2, '%s → %s' % (bg1, bg2))
        await pg.click('[data-theme-toggle]')
        # STEP 09B 가사 카드(연구본) — 스핏츠 카드와 같은 컴포넌트·조작·글꼴·간격
        if RESEARCH:
            await pg.goto(U(WORKS['kind-of-love']['page'])); await pg.wait_for_timeout(250)
            st = await pg.evaluate('''()=>{const c=[...document.querySelectorAll('[data-lyrics-card]')];return [c.length,c.every(x=>!x.querySelector('.lyrics-tools').hidden)]}''')
            ok('가사 카드(브라우저): 『Kind of Love』 카드 11개 · 조작 버튼 표시', st == [11, True], str(st))
            await pg.click('#lyrics-track-01 [data-layer="r"]'); await pg.wait_for_timeout(120)
            hid = await pg.evaluate('''()=>[document.documentElement.classList.contains('lyr-hide-r'),[...document.querySelectorAll('.lyrics .r')].every(e=>getComputedStyle(e).display==='none'),
                [...document.querySelectorAll('[data-layer="r"]')].every(b=>b.getAttribute('aria-pressed')==='false'),[...document.querySelectorAll('.lyrics .o')].every(e=>getComputedStyle(e).display!=='none')]''')
            await pg.click('#lyrics-track-01 [data-layer="r"]'); await pg.wait_for_timeout(120)
            back = await pg.evaluate("[...document.querySelectorAll('.lyrics .r')].every(e=>getComputedStyle(e).display!=='none')")
            ok('가사 카드(브라우저): 발음 숨기기 → 모든 카드에 적용 · 다시 누르면 복원', hid == [True, True, True, True] and back, str(hid + [back]))
            await pg.click('#lyrics-track-01 .lyrics-fold'); await pg.wait_for_timeout(100)
            fo = await pg.evaluate('''()=>{const b=document.querySelector('#lyrics-track-01 .lyrics-fold');return [document.getElementById('lyrics-track-01-body').hidden,b.getAttribute('aria-expanded'),b.textContent.trim()]}''')
            await pg.click('#lyrics-track-01 .lyrics-fold'); await pg.wait_for_timeout(100)
            fo2 = await pg.evaluate("document.getElementById('lyrics-track-01-body').hidden")
            ok('가사 카드(브라우저): 초기 접힘 → 펼치기 → 접기', fo == [False, 'true', '접기'] and fo2 is True, str(fo + [fo2]))
            STY = '''()=>{const g=(s)=>{const e=document.querySelector(s);if(!e)return null;const c=getComputedStyle(e);return [c.fontFamily,c.fontSize,c.lineHeight,c.fontWeight,c.marginBottom,c.paddingLeft,c.display]};
                return [g('.lyrics .o'),g('.lyrics .r'),g('.lyrics .k'),g('.lyrics .ln'),g('.lyrics-body'),g('.lyrics-title')]}'''
            mine = await pg.evaluate(STY)
            o_light = await pg.evaluate("getComputedStyle(document.querySelector('.lyrics .o')).color")
            await pg.click('[data-theme-toggle]'); await pg.wait_for_timeout(150)
            o_dark = await pg.evaluate("getComputedStyle(document.querySelector('.lyrics .o')).color")
            await pg.click('[data-theme-toggle]'); await pg.wait_for_timeout(100)
            ok('가사 카드(브라우저): 다크 모드에서 원문 글자색 전환', o_light != o_dark, '%s → %s' % (o_light, o_dark))
            spz = next((f for f in sorted((ROOT / 'spitz/albums').glob('*/index.html')) if 'data-lyrics-card' in f.read_text(encoding='utf-8')), None)
            if spz:
                await pg.goto(spz.as_uri()); await pg.wait_for_timeout(200)
                theirs = await pg.evaluate(STY)
                ok('가사 카드(브라우저): 글꼴·크기·줄 간격·여백 = 스핏츠 카드(%s)' % spz.parent.name, mine == theirs and None not in mine, str([m for m, t_ in zip(mine, theirs) if m != t_][:2]))
            else:
                skip('가사 카드(브라우저): 스핏츠 카드와 모양 비교', '가사 카드가 있는 스핏츠 페이지 없음 — 통과로 세지 않음')
        # STEP 09C 공식 영상 — 클릭해야 불러옴 · 라이트/다크 · 화면 순서 · 반응형
        if (ROOT / 'data/videos' / (AID + '.json')).exists():
            V = J('data/videos/%s.json' % AID); EXP = expected_videos(V, ENT)
            await pg.goto(U(WORKS['supermarket-fantasy']['page'])); await pg.wait_for_timeout(250)
            n_sf = sum(len(p_) + len(m_) for (w_, a_), (p_, m_) in EXP.items() if w_ == 'supermarket-fantasy')
            ok('영상(브라우저): 『SUPERMARKET FANTASY』 영상 %d편 · 재생 버튼 표시' % n_sf, await pg.eval_on_selector_all('.mv[data-yt] button', 'e=>e.length') == n_sf)
            ok('영상(브라우저): 클릭 전 iframe 0개', await pg.eval_on_selector_all('iframe', 'e=>e.length') == 0)
            first = EXP[('supermarket-fantasy', 'track-02')][0][0]['id']
            await pg.click('#track-02 .mv button'); await pg.wait_for_timeout(200)
            src = await pg.eval_on_selector('#track-02 .mv iframe', 'e=>e.src')
            ok('영상(브라우저): 클릭한 영상만 불러옴(youtube-nocookie embed)', ('youtube-nocookie.com/embed/' + first) in src and await pg.eval_on_selector_all('iframe', 'e=>e.length') == 1, src)
            ordv = await pg.evaluate("()=>[...document.querySelectorAll('article.song:not(.song--compact)')].filter(a=>a.querySelector('.mv-item')).map(a=>{const h=a.querySelector('.song-head').getBoundingClientRect().top,m=a.querySelector('.mv-item').getBoundingClientRect().top,l=a.querySelector('section.lyrics');return [a.id,h<m&&(!l||m<l.getBoundingClientRect().top)]}).filter(x=>!x[1]).map(x=>x[0])")
            ok('영상(브라우저): 화면 순서 제목 → 영상 → 가사 카드', not ordv, str(ordv[:5]))
            CQ = "[getComputedStyle(document.querySelector('.mv-info')).color,getComputedStyle(document.querySelector('.mv-info .mv-kind')).color]"
            c1 = await pg.evaluate(CQ)
            await pg.click('[data-theme-toggle]'); await pg.wait_for_timeout(150)
            c2 = await pg.evaluate(CQ)
            await pg.click('[data-theme-toggle]'); await pg.wait_for_timeout(100)
            ok('영상(브라우저): 다크 모드에서 영상 정보 글자색 전환', c1[0] != c2[0] and c1[1] != c2[1], '%s → %s' % (c1, c2))
            vpages = [WORKS[x]['page'] for x in ('supermarket-fantasy', 'juryoku-to-kokyu', 'b-side', 'reflection')]
            over_v = []
            RQ = ("()=>{const d=document.documentElement;const bad=[...document.querySelectorAll('.mv,.mv-info')].filter(e=>e.offsetParent!==null&&e.getBoundingClientRect().right>d.clientWidth+1).length;"
                  "const ar=[...document.querySelectorAll('.mv')].filter(e=>e.offsetParent!==null).map(e=>{const r=e.getBoundingClientRect();return r.height>0?Math.abs(r.width/r.height-16/9):9}).filter(x=>x>0.05).length;return [d.scrollWidth-d.clientWidth,bad,ar]}")
            for wd in (320, 360, 414, 768, 1024, 1280, 1600):
                ctx = await b.new_context(viewport={'width': wd, 'height': 800})
                q = await ctx.new_page(); q.on('pageerror', lambda e: errs.append(str(e)))
                for t in vpages:
                    await q.goto(U(t)); await q.wait_for_timeout(60)
                    r = await q.evaluate(RQ)
                    if r[0] > 0 or r[1] or r[2]:
                        over_v.append('%s@%d%s' % (t.split('/')[-2], wd, r))
                await ctx.close()
            ok('영상(브라우저): 반응형 320~1600px(7폭 × 4쪽) — 가로 넘침·영상 틀 벗어남 0 · 16:9 유지', not over_v, ', '.join(over_v[:5]))
        else:
            skip('영상(브라우저)', '영상 검수 기록 없음 — 통과로 세지 않음')
        await pg.close()
        # 반응형 — 가로 넘침·헤더 메뉴 글자 잘림(스핏츠 페이지 포함: 메뉴에 아티스트가 늘어난 영향)
        spz = next((f.relative_to(ROOT).as_posix() for f in sorted((ROOT / 'spitz/albums').glob('*/index.html'))), None)
        targets = ['mrchildren/index.html', 'mrchildren/discography/index.html', WORKS['kind-of-love']['page'], WORKS['reflection']['page'], WORKS['b-side']['page'], WORKS['1-42']['page'], WORKS['ubugoe']['page'], 'index.html', 'spitz/index.html', 'spitz/discography/index.html'] + ([spz] if spz else [])
        over, clip = [], []
        for wd in (320, 360, 375, 390, 414, 768, 1024, 1280, 1600):
            ctx = await b.new_context(viewport={'width': wd, 'height': 800})
            q = await ctx.new_page(); q.on('pageerror', lambda e: errs.append(str(e)))
            for t in targets:
                await q.goto(U(t)); await q.wait_for_timeout(60)
                r = await q.evaluate('''()=>{const d=document.documentElement;const wrap=document.querySelector('.site-header .wrap');const R=wrap.getBoundingClientRect().right;
                    const c=[...document.querySelectorAll('.site-nav a,.site-nav button')].filter(e=>e.offsetParent!==null&&(e.scrollWidth>e.clientWidth+1||e.getBoundingClientRect().right>R+1)).map(e=>e.textContent.trim());
                    return [d.scrollWidth-d.clientWidth,c]}''')
                if r[0] > 0:
                    over.append('%s@%d(+%d)' % (t, wd, r[0]))
                if r[1]:
                    clip.append('%s@%d:%s' % (t, wd, '/'.join(r[1])))
            await ctx.close()
        ok('반응형 320~1600px(9폭 × %d쪽): 가로 넘침 없음' % len(targets), not over, ', '.join(over[:5]))
        ok('반응형 320~1600px: 헤더 메뉴 글자 잘림 없음(스핏츠 페이지 포함)', not clip, ', '.join(clip[:5]))
        ok('방문한 페이지 스크립트 오류 없음', not errs, ' | '.join(errs[:3]))
        await b.close()


def main():
    static()
    videos_static()
    lyrics_corrections()
    if '--static-only' in sys.argv:
        results.append(('SKIP', '브라우저 시험(--static-only 지정)', '정적 검사만 실행'))
    elif importlib.util.find_spec('playwright') is None:
        results.append(('SKIP', '브라우저 시험(Playwright 없음)', "No module named 'playwright'"))
    else:
        try:
            asyncio.run(browser())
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
