# -*- coding: utf-8 -*-
"""v6.0 최종 집계 — 데이터·빌드 결과에서 계산해 _work60/stats60.json 으로 저장 (보고서 숫자의 단일 출처)"""
import collections, json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HERE / 'tools'))
import live_render as LV

PUB = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path('/tmp/d60/public')
RES = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else pathlib.Path('/tmp/d60/research')
J = lambda p: json.loads((HERE / p).read_text(encoding='utf-8'))
D, S, SG = J('data/spitz-discography.json'), J('data/singles/spitz.json')['singles'], J('data/songs/spitz.json')
REL = {f.stem for f in (HERE / 'data/releases/spitz').glob('*.json')}
LY = {f.stem: json.loads(f.read_text(encoding='utf-8')) for f in sorted((HERE / 'data/lyrics/spitz').glob('*.json'))}
L = J('data/live/spitz.json')
COV = J('data/covers/spitz-covers.json')
VID = J('data/videos/spitz.json')
SRC60 = [json.loads(l) for l in (HERE / '_work60/research/sources60.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
st = {}


def pages(root):
    h = sorted(p.relative_to(root).as_posix() for p in root.rglob('*.html'))
    return {'html': len(h), 'albums': sum(1 for x in h if x.startswith('spitz/albums/')), 'singles': sum(1 for x in h if x.startswith('spitz/singles/')),
            'videos': sum(1 for x in h if x.startswith('spitz/videos/')), 'other': [x for x in h if not x.startswith(('spitz/albums/', 'spitz/singles/', 'spitz/videos/'))]}


st['pages'] = {'public': pages(PUB), 'research': pages(RES)}
songs = SG['songs']
by_place = {(a['release'], a['anchor']): s for s in songs for a in s['appearances']}
by_single = {(x['single'], 'track-%02d' % x['track']): s for s in songs for x in s['singles']}
lyr, instr, recs, versions = set(), set(), collections.Counter(), []
for f, d in LY.items():
    for t in d['tracks']:
        s = by_place.get((f, t['track'])) or by_single.get((f, t['track']))
        if not s:
            continue
        if t['status'] in ('lyrics', 'ref') and not t.get('lyricsVersion'):
            lyr.add(s['id'])
        if t['status'] in ('instrumental', 'no-lyrics'):
            instr.add(s['id'])
        if t['status'] == 'lyrics' and t.get('lyricsVersion'):
            versions.append((f, t['track'], t['title'], t['lyricsVersion']))
        recs[(t['status'], t.get('edition', ''))] += 1
new60 = [(f, t) for f in ('cyclehit-2006-2017', 'single-42', 'single-43', 'single-46') for t in LY.get(f, {}).get('tracks', [])
         if t['status'] == 'lyrics' and (f.startswith('single-') or t['track'] in ('track-13', 'track-14', 'track-15'))]
missing = sorted((s['title'], s['home'].get('release') or s['home'].get('single')) for s in songs if s['id'] not in lyr and s['id'] not in instr)
st['lyrics'] = {'songs': len(songs), 'songsWithLyrics': len(lyr), 'instrumental': sorted(s['title'] for s in songs if s['id'] in instr), 'missing': missing,
                'coverage': '%d/%d' % (len(lyr) + len(instr), len(songs)), 'lyricCoverage': '%d/%d' % (len(lyr), len(songs) - len(instr)),
                'separateVersions': versions, 'records': {'%s/%s' % k: v for k, v in recs.items()},
                'new60': [(f, t['track'], t['title'], sum(len(x) for x in t['stanzas']), len(t['stanzas']), t['review'].get('sourceMatch'), t['review'].get('stanzaMatch'),
                           sum(1 for x in t['stanzas'] for l in x if not (l[1] and l[2]))) for f, t in new60]}
st['lyrics']['new60Lines'] = sum(x[3] for x in st['lyrics']['new60'])
st['lyrics']['new60Stanzas'] = sum(x[4] for x in st['lyrics']['new60'])
# 번역 검토(v6.0)
rv = [(f, t) for f, d in LY.items() for t in d['tracks'] if t.get('review', {}).get('ko') == 'line-reviewed-v6.0']
st['koReview'] = {'songs': len(rv), 'lines': sum(len(x) for f, t in rv for x in t['stanzas']), 'edits': sum(len(t['review'].get('koEdits', [])) for f, t in rv),
                  'holds': sum(len(t['review'].get('koHolds', [])) for f, t in rv)}


def cards(root):
    n = collections.Counter()
    for p in root.rglob('*.html'):
        rel = p.relative_to(root).as_posix()
        k = rel.split('/')[1] if rel.startswith('spitz/') and rel.count('/') >= 2 else 'other'
        n[k] += p.read_text(encoding='utf-8').count('data-lyrics-card')
    return dict(n)


st['lyricCards'] = {'research': cards(RES), 'public': cards(PUB)}
# 라이브·영상
V, C, P = L['videos'], {c['id']: c for c in L['concerts']}, L['performances']
items = [(v, d, it) for v in V for d in v['discs'] for it in LV.all_items(d)]
real_c = [c for c in L['concerts'] if c['kind'] != 'unknown' and c['id'] not in ('c-festivarena-bonus', 'c-gogo8')]
songs_linked = {it['song'] for v, d, it in items if it.get('song')}
conc_linked = {p['concert'] for p in P if p['song']}
st['live'] = {'videos': len(V), 'bySubtype': dict(collections.Counter(v['subtype'] for v in V)), 'officialListEntries': sum(len(v['officialNo']) for v in V),
              'editions': sum(len(v['editions']) for v in V), 'screenings': [(v['slug'], s['type'], s.get('date')) for v in V for s in v['screenings']],
              'concertRecords': len(L['concerts']), 'datedConcerts': len([c for c in L['concerts'] if c.get('date')]),
              'concertsByBasis': dict(collections.Counter(c['basis'] for c in L['concerts'] if c.get('date'))),
              'concertsByEvidence': dict(collections.Counter(e for c in L['concerts'] if c.get('date') or c['kind'] == 'rehearsal' for e in (c.get('evidence') or [c['basis']]))),
              'operatorVerifiedConcerts': sum(1 for c in L['concerts'] if c.get('operatorVerified')), 'operatorOnlyConcerts': sum(1 for c in L['concerts'] if c.get('operatorVerified') and not c.get('officialAnnounced')),
              'itemRows': len(items), 'itemByKind': dict(collections.Counter(it['kind'] for v, d, it in items)),
              'songItems': sum(1 for v, d, it in items if it['kind'] in ('song', 'mv')), 'linkedSongItems': sum(1 for v, d, it in items if it.get('song') and it['kind'] in ('song', 'mv')),
              'uniqueSongsInVideos': len(songs_linked), 'performances': len(P), 'performancesLinkedToSongs': sum(1 for p in P if p['song']),
              'performancesMultiAppear': sum(1 for p in P if len(p['appearsIn']) > 1), 'cdReuseRefs': sum(1 for p in P for a in p['appearsIn'] if a.get('via')),
              'concertsLinkedToSongs': len(conc_linked), 'unmatched': L['unmatched'],
              'officialLiveClips': sum(1 for v, d, it in items if it.get('officialVideo')), 'mvItems': sum(1 for v, d, it in items if it['kind'] == 'mv'),
              'holds': sum(len(v.get('holds', [])) for v in V)}
idx = LV.song_index(L)
st['live']['songsWithLiveBlock'] = len(idx)


def count_in(root, pat):
    return sum(len(re.findall(pat, p.read_text(encoding='utf-8'))) for p in root.rglob('*.html'))


st['live']['relLiveBlocksPublic'] = count_in(PUB, r'class="versions rel-live"')
st['live']['relLiveBlocksResearch'] = count_in(RES, r'class="versions rel-live"')
st['covers'] = {'assets': len(COV['assets']), 'byTarget': dict(collections.Counter(a['target']['type'] for a in COV['assets']))}
vv = [v for v in VID['videos'] if v['action'] in ('keep', 'replace')]
st['officialVideos'] = {'shown': len(vv), 'byType': dict(collections.Counter(v['type'] for v in vv))}


def readcls(r):
    r = r or ''
    if r.startswith('fetched'):
        return 'page-fetched(summary)'
    if 'snippet' in r or 'search result' in r:
        return 'search-result-excerpt'
    if '이미지' in r:
        return 'image-viewed'
    return 'other'


st['sources60'] = {'total': len(SRC60), 'byRead': dict(collections.Counter(readcls(s.get('read')) for s in SRC60)),
                   'japanese': sum(1 for s in SRC60 if s.get('pub') and re.search(r'[ぁ-んァ-ン一-龥]|LiveFans|OTOTOY|UtaTen|Real Sound|Billboard JAPAN|TOWER|rockinon|generasia', (s.get('pub') or '') + (s.get('url') or '')))}
(HERE / '_work60/stats60.json').write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps({k: v for k, v in st.items() if k != 'lyrics'}, ensure_ascii=False)[:3000])
print({k: v for k, v in st['lyrics'].items() if k not in ('missing', 'records')})
print('missing', st['lyrics']['missing'])
