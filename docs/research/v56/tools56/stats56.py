# -*- coding: utf-8 -*-
"""v5.6 최종 집계 — 데이터·빌드 결과에서 계산해 _work56/stats56.json 으로 저장 (보고서 숫자의 단일 출처)"""
import collections, json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / 'tools'))
from songs_build import key as skey

PUB = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path('/tmp/d56/public')
RES = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else pathlib.Path('/tmp/d56/research')
J = lambda p: json.loads((HERE / p).read_text(encoding='utf-8'))
D = J('data/spitz-discography.json')
S = J('data/singles/spitz.json')['singles']
SG = J('data/songs/spitz.json')
OV = J('data/songs/spitz-overrides.json')
REL = {f.stem: json.loads(f.read_text(encoding='utf-8')) for f in sorted((HERE / 'data/releases/spitz').glob('*.json'))}
LY = {f.stem: json.loads(f.read_text(encoding='utf-8')) for f in sorted((HERE / 'data/lyrics/spitz').glob('*.json'))}
VID = J('data/videos/spitz.json')
COV = J('data/covers/spitz-covers.json')
SRC = [json.loads(l) for l in (HERE / '_work56/research/sources.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
NEW_LY = ['kachofugetsu', 'kachofugetsu-plus', 'iroirogoromo', 'orutana', 'aurora', 'cyclehit-1991-1997', 'cyclehit-1997-2005', 'cyclehit-2006-2017']
st = {}

# 페이지
def pages(root):
    h = sorted(p.relative_to(root).as_posix() for p in root.rglob('*.html'))
    return {'html': len(h), 'albums': sum(1 for x in h if x.startswith('spitz/albums/')), 'singles': sum(1 for x in h if x.startswith('spitz/singles/')), 'other': [x for x in h if not x.startswith(('spitz/albums/', 'spitz/singles/'))]}
st['pages'] = {'public': pages(PUB), 'research': pages(RES), 'studio': sum(1 for w in D['works'] if w['category'] == 'studio' and w.get('pageStatus') == 'v5'),
               'nonStudio': len(REL), 'singles': len(S)}
st['pages']['detail'] = st['pages']['studio'] + st['pages']['nonStudio'] + st['pages']['singles']

# 작품·에디션
vis_cats = {c['id'] for c in D['categories'] if c['enabled']}
st['works'] = {'visibleReleases': sum(1 for w in D['works'] if w['category'] in vis_cats), 'byCategory': dict(collections.Counter(w['category'] for w in D['works'] if w['category'] in vis_cats)),
               'singles': len(S), 'digitalSingles': sum(1 for s in S if s['digitalOnly']), 'archivedInactive': [w['id'] for w in D['works'] if w['category'] not in vis_cats]}
ed_disco = sum(len(w.get('editions', [])) for w in D['works'] if w['category'] in vis_cats)
ed_rel = sum(len(r.get('editions', [])) for r in REL.values())
ed_single = sum(len(s.get('editions', [])) for s in S)
bonus = [(rid, e['label'], b['title']) for rid, r in REL.items() for e in r.get('editions', []) for b in e.get('bonus', [])]
st['editions'] = {'discographyCoverEditions': ed_disco, 'releaseEditionRows': ed_rel, 'singleExtraEditions': ed_single, 'bonusTracks': bonus}

# 곡·수록 항목·녹음(버전 표기 기준)
songs = SG['songs']
st['songs'] = dict(SG['counts'])
st['songs']['trackItems'] = SG['counts']['appearances'] + SG['counts']['singleTracks']
rec = set()
for s in songs:
    for a in s['appearances']:
        rec.add((s['id'], (a.get('version') or '').strip()))
    for x in s['singles']:
        rec.add((s['id'], (x.get('version') or '').strip()))
st['songs']['recordingsByVersionLabel'] = len(rec)
st['songs']['songsWithVersionLabels'] = sum(1 for s in songs if len({v for k, v in rec if k == s['id']}) > 1)
st['songs']['homeTypes'] = dict(collections.Counter(s['home']['type'] for s in songs))
st['songs']['singleOnly'] = sorted(s['title'] for s in songs if not s['appearances'])
st['versions'] = {'songs': len(OV['songs'] and [k for k, v in OV['songs'].items() if v.get('versions')]),
                  'rows': sum(len(v.get('versions', [])) for v in OV['songs'].values()),
                  'list': {k: [x['label'] for x in v['versions']] for k, v in OV['songs'].items() if v.get('versions')}}
st['credits'] = {'overrideSongs': sum(1 for v in OV['songs'].values() if v.get('credits'))}

# 가사
def decision_counts():
    """결정 파일(data/lyrics/review/spitz/<음반>.txt)의 그룹별 항목 수 — pE 발음 수정, pA 원음 확인 필요 메모, pH 보류, kE 번역 수정"""
    c = collections.Counter()
    for f in ('kachofugetsu', 'iroirogoromo', 'orutana', 'aurora'):
        p = HERE / 'data/lyrics/review/spitz' / (f + '.txt')
        if not p.exists():
            continue
        for line in p.read_text(encoding='utf-8').splitlines():
            if not re.match(r'^\d\d ', line):
                continue
            for grp in line[3:].split(' ; '):
                g, _, items = grp.strip().partition(' ')
                c[g] += len([x for x in items.split(' | ') if x.strip()])
    return dict(c)


by_place = {(a['release'], a['anchor']): s for s in songs for a in s['appearances']}
lyr_songs, instr_songs = set(), set()
recs = collections.Counter()
for f, d in LY.items():
    for t in d['tracks']:
        s = by_place.get((f, t['track']))
        if t['status'] in ('lyrics', 'ref') and s:
            lyr_songs.add(s['id'])
        if t['status'] in ('instrumental', 'no-lyrics') and s:
            instr_songs.add(s['id'])
        recs[(('new' if f in NEW_LY else 'studio'), t['status'], t.get('edition', ''))] += 1
new_final = [(f, t) for f in NEW_LY for t in LY[f]['tracks'] if t['status'] == 'lyrics' and t.get('edition') == 'final' and not t.get('lyricsVersion')]
demo = [(f, t) for f in NEW_LY for t in LY[f]['tracks'] if t['status'] == 'lyrics' and t.get('edition') == 'final' and t.get('lyricsVersion')]   # v5.6.1 초기판 3줄 1조
new_src = [(f, t) for f in NEW_LY for t in LY[f]['tracks'] if t['status'] == 'lyrics' and t.get('edition') == 'source']
refs = [(f, t['track'], t['ref']) for f in NEW_LY for t in LY[f]['tracks'] if t['status'] == 'ref']
studio_l = sum(1 for f, d in LY.items() if f not in NEW_LY for t in d['tracks'] if t['status'] == 'lyrics')
missing = sorted(((s['title'], s['home'].get('release') or s['home'].get('single')) for s in songs if s['id'] not in lyr_songs and s['id'] not in instr_songs), key=lambda x: x[0])
st['lyrics'] = {'studioRecords': studio_l, 'newFinal': len(new_final), 'newSourceOnly': len(new_src), 'refs': len(refs), 'uniqueLyricRecords': studio_l + len(new_final) + len(demo) + len(new_src),
                'demoVersions': [(f, t['track'], t['title'], t['lyricsVersion'], t['review']['lines'], t['review']['sharedWithOfficial'], t['review']['newLines'], t['review']['sourceMatch']) for f, t in demo],
                'demoLines': sum(t['review']['lines'] for f, t in demo), 'demoNewLines': sum(t['review']['newLines'] for f, t in demo),
                'newFinalLines': sum(len(st_) for f, t in new_final for st_ in t['stanzas']),
                'newSourceLines': sum(len(st_) for f, t in new_src for st_ in t['stanzas']),
                'newSourceLinesWithPronKo': sum(1 for f, t in new_src for st_ in t['stanzas'] for l in st_ if l[1] and l[2]),
                'autoPronLines': sum(t['review'].get('autoPron', 0) for f, t in new_final),
                'pronDecisions': decision_counts(),
                'koReviewed': sum(1 for f, t in new_final if t['review'].get('ko') not in ('not-reviewed', None)),
                'songsWithLyrics': len(lyr_songs), 'instrumentalSongs': len(instr_songs), 'songsMissingLyrics': len(missing), 'missing': missing,
                'refList': refs, 'sourceOnly': [(f, t['track'], t['title'], t.get('lyricsVersion'), t['review'].get('matchedLines'), t['review'].get('lines')) for f, t in new_src]}

def cards(root):
    n = collections.Counter()
    for p in root.rglob('*.html'):
        rel = p.relative_to(root).as_posix()
        k = 'singles' if rel.startswith('spitz/singles/') else ('albums-new' if rel.startswith('spitz/albums/') and rel.split('/')[2] in REL else ('albums-studio' if rel.startswith('spitz/albums/') else 'other'))
        n[k] += p.read_text(encoding='utf-8').count('data-lyrics-card')
    return dict(n)
st['lyrics']['cardsResearch'] = cards(RES)
st['lyrics']['cardsPublic'] = cards(PUB)

# 영상
def vids(root):
    n, ids = collections.Counter(), set()
    for p in root.rglob('*.html'):
        rel = p.relative_to(root).as_posix()
        k = 'singles' if rel.startswith('spitz/singles/') else ('albums-new' if rel.startswith('spitz/albums/') and rel.split('/')[2] in REL else ('albums-studio' if rel.startswith('spitz/albums/') else 'other'))
        f = re.findall(r'data-yt="([\w-]{11})"', p.read_text(encoding='utf-8'))
        n[k] += len(f); ids |= set(f)
    return dict(n), len(ids)
vv = VID['videos']
st['videos'] = {'records': len(vv), 'byAction': dict(collections.Counter(v['action'] for v in vv)), 'byType': dict(collections.Counter(v['type'] for v in vv if v['action'] in ('keep', 'replace'))),
                'new56': [(v['slug'], v['track'], v['id']) for v in vv if v.get('origin') == 'step06a1'], 'rejected56': len(VID.get('candidatesRejected06A1', [])),
                'shownOnPages': vids(PUB)[0], 'uniqueShown': vids(PUB)[1]}

# 재킷
st['covers'] = {'assets': len(COV['assets']), 'byTarget': dict(collections.Counter(a['target']['type'] for a in COV['assets'])),
                'hdBytes': sum(a['bytes'] for a in COV['assets']), 'notProvided': COV.get('notProvided')}

# 출처
def readcls(r):
    return 'page' if r.startswith('fetched') else ('snippet' if 'snippet' in r else ('project' if '프로젝트' in r else 'failed'))
st['sources'] = {'total': len(SRC), 'byRead': dict(collections.Counter(readcls(s['read']) for s in SRC)), 'byKind': dict(collections.Counter(s['kind'].split(' ')[0] for s in SRC)),
                 'failed': [(s['id'], s['read']) for s in SRC if readcls(s['read']) == 'failed']}
(HERE / '_work56/stats56.json').write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps({k: (v if k not in ('lyrics', 'versions', 'videos') else {kk: vv for kk, vv in v.items() if kk not in ('missing', 'refList', 'list', 'new56', 'sourceOnly')}) for k, v in st.items()}, ensure_ascii=False, indent=1))
