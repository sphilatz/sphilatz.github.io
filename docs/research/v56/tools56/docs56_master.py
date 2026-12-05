# -*- coding: utf-8 -*-
"""v5.6 비정규 음반 MASTER 문서 생성 → docs/research/v56/masters/
근거: data/releases·data/content·data/songs·data/lyrics·data/videos(사이트 데이터) + _work56/research(조사 노트·출처 색인)
가사 본문은 문서에 옮기지 않는다(줄 수·상태만)."""
import collections, json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / 'tools'))
from songs_build import key as skey

J = lambda p: json.loads((HERE / p).read_text(encoding='utf-8'))
D = J('data/spitz-discography.json'); W = {w['id']: w for w in D['works']}
S = {s['id']: s for s in J('data/singles/spitz.json')['singles']}
SONGS = {s['id']: s for s in J('data/songs/spitz.json')['songs']}
REL = {f.stem: json.loads(f.read_text(encoding='utf-8')) for f in sorted((HERE / 'data/releases/spitz').glob('*.json'))}
LY = {f.stem: json.loads(f.read_text(encoding='utf-8')) for f in sorted((HERE / 'data/lyrics/spitz').glob('*.json'))}
VID = J('data/videos/spitz.json')['videos']
SRC = {s['id']: s for s in (json.loads(l) for l in (HERE / '_work56/research/sources.jsonl').read_text(encoding='utf-8').splitlines() if l.strip())}
CRED = {}
for a in J('data/credits/spitz.json')['albums']:
    for t in a['tracks']:
        CRED[(a['slug'], t['track'])] = t
OUT = HERE / 'docs/research/v56/masters'
NOTES = {}
for f in ('notes_special.md', 'notes_other.md', 'notes_cyclehit.md', 'official_releases.md'):
    txt = (HERE / '_work56/research' / f).read_text(encoding='utf-8')
    for blk in re.split(r'\n(?=## )', txt):
        if blk.startswith('## '):
            NOTES.setdefault(f, []).append(blk.strip())
        elif blk.startswith('# '):
            NOTES.setdefault(f + ':head', []).append(blk.strip())

KEYS = {  # 조사 노트 제목에서 음반을 찾는 열쇠말
    'kachofugetsu': ['## 花鳥風月 ('], 'kachofugetsu-plus': ['## 花鳥風月+'], 'iroirogoromo': ['## 色色衣'], 'orutana': ['## おるたな'],
    'aurora': ['## オーロラ'], '99ep': ['## 99ep'], 'hibari-no-kokoro-indies': ['## ヒバリのこころ'], 'recycle-greatest-hits': ['## RECYCLE'],
    'cyclehit-1991-1997': ['## CYCLE HIT 1991-1997', '## CYCLE HIT 2017'], 'cyclehit-1997-2005': ['## CYCLE HIT 1997-2005'],
    'cyclehit-2006-2017': ['## CYCLE HIT 2006-2017', '## 2017 신곡'], 'cyclehit-box-1991-2017': ['## 30th Anniversary BOX'],
    'cyclehit-playlist-2025-1991': ['## CYCLE HIT PLAYLIST'],
}
OFFICIAL = {'kachofugetsu': '## 花鳥風月 —', 'kachofugetsu-plus': '## 花鳥風月+ —', 'iroirogoromo': '## 色色衣 —', 'orutana': '## おるたな —', 'aurora': '## オーロラ',
            '99ep': '## 99ep —', 'cyclehit-1991-1997': '## CYCLE HIT 1991-1997', 'cyclehit-1997-2005': '## CYCLE HIT 1997-2005', 'cyclehit-2006-2017': '## CYCLE HIT 2006-2017',
            'cyclehit-box-1991-2017': '## 30th Anniversary BOX', 'cyclehit-playlist-2025-1991': '## CYCLE HIT PLAYLIST'}


def readscope(r):
    return '페이지 열람(요약)' if r.startswith('fetched') else ('검색 결과 발췌만' if 'snippet' in r else ('사용자 프로젝트 자료' if '프로젝트' in r else '열람 실패·미열람'))


def md_cell(x):
    return str(x if x not in (None, '') else '—').replace('|', '／').replace('\n', ' ')


def strip_tags(s):
    return re.sub(r'<[^>]+>', '', s)


def ly_state(rid, anchor):
    t = next((x for x in LY.get(rid, {}).get('tracks', []) if x['track'] == anchor), None)
    if not t:
        return '가사 데이터 없음 → home 참조' if True else ''
    if t['status'] == 'ref':
        return '공유 → %s/%s' % (t['ref']['file'], t['ref']['track'])
    if t['status'] != 'lyrics':
        return t['status']
    n = sum(len(s) for s in t['stanzas'])
    full = sum(1 for s in t['stanzas'] for l in s if l[1] and l[2])
    return '%s판 %d줄(발음·번역 %d줄)' % ({'final': '최종', 'source': '원문'}.get(t.get('edition'), t.get('edition')), n, full)


def section_release(rid):
    r, w = REL[rid], W[rid]
    c = J('data/content/%s.json' % rid)
    out = []
    out.append('## 1. 기본 정보\n\n| 항목 | 값 |\n|---|---|\n| 사이트 분류 | %s (`%s`) |\n| 표기 | %s |\n| 발매일 | %s |\n| 레이블 | %s |\n| 대표 품번 | %s |\n| 공개 페이지 | `%s` |\n| 데이터 | `data/releases/spitz/%s.json` · `data/content/%s.json` |\n'
               % (w['category'], w['type'], 'Special Album %d' % w['seq'] if w['category'] == 'special' else w['type'], w['date'], md_cell(r.get('label')), md_cell(r.get('catalog')), w['page'], rid, rid))
    out[-1] += ('| 재킷 | %s |\n' % (('고해상도 `assets/covers/spitz/%s` (원본 바이트 그대로)' % w['coverLarge']) if w.get('coverLarge') else ('`%s`' % w['cover'] if w.get('cover') else '없음 — 이미지 미제공(대체 타일 표시)')))
    out.append('\n**공식·자료 기준 정보 표(페이지 표시 그대로)**\n\n| 항목 | 값 |\n|---|---|\n' + ''.join('| %s | %s |\n' % (md_cell(k), md_cell(v)) for k, v in r['info']))
    # 수록곡
    rows = []
    for di, d in enumerate(r['discs']):
        for t in d['tracks']:
            anchor = ('d%d-track-%02d' % (di + 1, t['no'])) if len(r['discs']) > 1 else 'track-%02d' % t['no']
            sg = SONGS.get(skey(t.get('song') or t['title']))
            home = sg['home'] if sg else {}
            hs = (home.get('release') or home.get('single') or '—') + '#' + home.get('anchor', '')
            own = home.get('release') == rid and home.get('anchor') == anchor
            sing = ', '.join('%s(%s)' % (x['single'], x['role']) for x in (sg or {}).get('singles', []))
            nv = sum(1 for v in VID if v['slug'] == rid and v['track'] == anchor and v['action'] in ('keep', 'replace'))
            rows.append('| %s%d | %s | `%s` | %s | %s | %s | %s | %s | %s |' % (('D%d-' % (di + 1)) if len(r['discs']) > 1 else '', t['no'], md_cell(t['title']), sg['id'] if sg else '?',
                        '**이 음반**' if own else hs, md_cell(t.get('version')), md_cell(t.get('origin')), md_cell(sing), ly_state(rid, anchor) if own or (LY.get(rid) and any(x['track'] == anchor for x in LY[rid]['tracks'])) else '→ home', nv or '—'))
    for e in r.get('editions', []):
        for t in e.get('bonus', []):
            sg = SONGS.get(skey(t.get('song') or t['title']))
            rows.append('| B%d | %s | `%s` | 이 음반(%s) | %s | %s | — | %s | — |' % (t['no'], md_cell(t['title']), sg['id'] if sg else '?', e['label'], md_cell(t.get('version')), md_cell(t.get('origin')), ly_state(rid, 'bonus-%02d' % t['no'])))
    out.append('\n## 2. 수록곡과 곡 데이터\n\n곡 ID는 `data/songs/spitz.json`의 키(NFKC·구두점 제거 제목). home = 가사·해설을 두는 대표 수록 위치(정규 > 스페셜 > EP > CYCLE HIT > 기타 > 싱글).\n\n'
               '| # | 곡 | 곡 ID | home | 버전 표기 | 수록 경위 | 싱글 | 가사 | 공식 영상 |\n|---|---|---|---|---|---|---|---|---|\n' + '\n'.join(rows) + '\n')
    eds = r.get('editions', [])
    if eds:
        out.append('\n## 3. 발매 사양\n\n| 판 | 발매일 | 품번 | 구분 | 내용 | 보너스 |\n|---|---|---|---|---|---|\n' + ''.join(
            '| %s | %s | %s | %s | %s | %s |\n' % (md_cell(e['label']), md_cell(e.get('date')), md_cell(e.get('catalog')), md_cell(e.get('kind')), md_cell(e.get('note')), md_cell(', '.join(b['title'] for b in e.get('bonus', []))))
            for e in eds))
    # 해설
    t = ['\n## 4. 공개 페이지 해설(반영본)\n']
    if c.get('intro'):
        t.append('### 음반 소개\n' + '\n\n'.join(strip_tags(p) for p in c['intro']) + '\n\n근거: ' + ', '.join('`%s`' % k for k in c.get('introRefs', [])) + '\n')
    if c.get('introTable'):
        it = c['introTable']
        t.append('\n**%s**\n\n| %s |\n|%s\n' % (it.get('caption', ''), ' | '.join(it['head']), '---|' * len(it['head'])) + ''.join('| %s |\n' % ' | '.join(md_cell(strip_tags(str(x))) for x in row) for row in it['rows']))
    for ch in (c.get('story') or {}).get('chapters', []):
        t.append('\n### %s%s\n%s\n\n근거: %s\n' % (ch['h'], ' (보류)' if ch.get('hold') else '', '\n\n'.join(strip_tags(p) if isinstance(p, str) else '· ' + ' / '.join(map(strip_tags, p.get('list', []))) for p in ch['body']),
                                              ', '.join('`%s`' % k for k in ch.get('refs', [])) or '—'))
        if ch.get('table'):
            tb = ch['table']
            t.append('\n| %s |\n|%s\n' % (' | '.join(tb.get('head', [])), '---|' * len(tb.get('head', []))) + ''.join('| %s |\n' % ' | '.join(md_cell(strip_tags(str(x))) for x in row) for row in tb['rows']))
    for aid, sgx in (c.get('songs') or {}).items():
        t.append('\n### 곡 메모 — %s\n%s\n\n근거: %s\n' % (aid, '\n\n'.join(strip_tags(p) for p in sgx.get('body', [])), ', '.join('`%s`' % k for k in sgx.get('refs', [])) or '—'))
    out.append(''.join(t))
    # 조사 노트
    nb = []
    for f in ('notes_special.md', 'notes_other.md', 'notes_cyclehit.md'):
        for blk in NOTES.get(f, []):
            if any(blk.startswith(k) for k in KEYS.get(rid, [])):
                nb.append('*%s*\n\n%s' % (f, blk.replace('\n## ', '\n#### ').replace('## ', '#### ', 1)))
    if rid.startswith('cyclehit') and NOTES.get('notes_cyclehit.md:head'):
        nb.append('*notes_cyclehit.md (시리즈 공통)*\n\n' + NOTES['notes_cyclehit.md:head'][0].replace('# ', '#### ', 1))
    for blk in NOTES.get('official_releases.md', []):
        if OFFICIAL.get(rid) and blk.startswith(OFFICIAL[rid]):
            nb.append('*official_releases.md (공식 사이트 요약)*\n\n' + blk.replace('## ', '#### ', 1))
    out.append('\n## 5. 조사 노트 원본(작업 기록 그대로)\n\n' + ('\n\n'.join(nb) if nb else '(이 음반만 다룬 노트 없음 — 공식 페이지·공통 노트 참조)') + '\n')
    # 출처
    keys = list(dict.fromkeys(list(c.get('refs', {}).keys()) + r.get('sources', [])))
    out.append('\n## 6. 출처 (출처 색인 `NON_STUDIO_SOURCE_INDEX.md`와 같은 ID)\n\n| ID | 제목 | 매체 | 날짜 | 1차/2차 | 열람 범위 | 근거로 쓴 항목 | URL |\n|---|---|---|---|---|---|---|---|\n' + ''.join(
        '| `%s` | %s | %s | %s | %s | %s | %s | %s |\n' % (k, md_cell(SRC[k]['title']), md_cell(SRC[k]['pub']), md_cell(SRC[k].get('date')), md_cell(SRC[k]['kind']), readscope(SRC[k]['read']),
                                                    md_cell(SRC[k]['supports']), SRC[k].get('url') or '(링크 없음)') for k in keys))
    hs = c.get('holds', [])
    out.append('\n## 7. 공개 보류·미확인 항목\n\n' + ('| 위치 | 내용 | 이유 |\n|---|---|---|\n' + ''.join('| %s | %s | %s |\n' % (md_cell(h['where']), md_cell(strip_tags(h['text'])), md_cell(h['reason'])) for h in hs) if hs else '없음') + '\n')
    return '\n'.join(out)


HEADER = ('> 연구용 문서(STEP 06A.1 · v5.6, 2026-12-05). 공개 패키지에 넣지 않는다. 가사 본문은 옮기지 않았다.\n'
          '> 외부 자료는 실제로 연 범위(페이지 요약 / 검색 결과 발췌 / 열람 실패)를 출처마다 적었다. 검색 발췌만 본 자료를 전문을 읽은 것처럼 쓰지 않는다.\n'
          '> 음원을 직접 청취해 확인한 내용은 없다.\n')

FILES = [
    ('SPITZ_SP1_花鳥風月_MASTER.md', '『花鳥風月』 (Special Album 1, 1999)', ['kachofugetsu']),
    ('SPITZ_SP2_色色衣_MASTER.md', '『色色衣』 (Special Album 2, 2004)', ['iroirogoromo']),
    ('SPITZ_SP3_おるたな_MASTER.md', '『おるたな』 (Special Album 3, 2012)', ['orutana']),
    ('SPITZ_SP4_花鳥風月+_MASTER.md', '『花鳥風月+』 (Special Album 4, 2021)', ['kachofugetsu-plus']),
    ('SPITZ_MINI_オーロラになれなかった人のために_MASTER.md', '『オーロラになれなかった人のために』 (Mini Album, 1992)', ['aurora']),
    ('SPITZ_EP_99ep_MASTER.md', '『99ep』 (EP, 1999)', ['99ep']),
    ('SPITZ_INDIES_ヒバリのこころ_MASTER.md', '『ヒバリのこころ』 인디즈 미니 앨범 (1990)', ['hibari-no-kokoro-indies']),
    ('SPITZ_OTHER_RECYCLE_MASTER.md', '『RECYCLE Greatest Hits of SPITZ』 (1999)', ['recycle-greatest-hits']),
    ('SPITZ_CYCLEHIT_MASTER.md', 'CYCLE HIT 시리즈 5종 (2006·2017·2026) — 통합 MASTER', ['cyclehit-1991-1997', 'cyclehit-1997-2005', 'cyclehit-2006-2017', 'cyclehit-box-1991-2017', 'cyclehit-playlist-2025-1991']),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for fn, title, ids in FILES:
        parts = ['# SPITZ — %s MASTER\n' % title, HEADER]
        if len(ids) > 1:
            parts.append('\n이 문서는 CYCLE HIT 5종을 한 문서로 통합했다(지시상 통합 허용). 각 음반은 아래 `# ` 단위 절로 나뉜다. 목차: ' + ' · '.join('[%s](#%s)' % (W[i]['title'], i) for i in ids) + '\n')
            for i in ids:
                parts.append('\n---\n\n# <a id="%s"></a>%s\n\n' % (i, W[i]['title']) + section_release(i).replace('\n## ', '\n### ').replace('\n### 음반 소개', '\n#### 음반 소개'))
        else:
            parts.append('\n' + section_release(ids[0]))
        (OUT / fn).write_text('\n'.join(parts) + '\n', encoding='utf-8')
        print(fn, len('\n'.join(parts)))


if __name__ == '__main__':
    main()
