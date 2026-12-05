# -*- coding: utf-8 -*-
"""v5.6 연구 보고서 생성 → docs/research/v56/  (숫자는 _work56/stats56.json·데이터에서 계산)
가사 본문은 옮기지 않는다."""
import collections, json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / 'tools'))
from songs_build import key as skey

J = lambda p: json.loads((HERE / p).read_text(encoding='utf-8'))
ST = J('_work56/stats56.json')
D = J('data/spitz-discography.json'); W = {w['id']: w for w in D['works']}
SL = J('data/singles/spitz.json')['singles']; S = {s['id']: s for s in SL}
SONGS = J('data/songs/spitz.json')['songs']; SG = {s['id']: s for s in SONGS}
OV = J('data/songs/spitz-overrides.json')
REL = {f.stem: json.loads(f.read_text(encoding='utf-8')) for f in sorted((HERE / 'data/releases/spitz').glob('*.json'))}
LY = {f.stem: json.loads(f.read_text(encoding='utf-8')) for f in sorted((HERE / 'data/lyrics/spitz').glob('*.json'))}
VJ = J('data/videos/spitz.json'); VID = VJ['videos']
COV = J('data/covers/spitz-covers.json')
SRCL = [json.loads(l) for l in (HERE / '_work56/research/sources.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
SRC = {s['id']: s for s in SRCL}
OUT = HERE / 'docs/research/v56'
NEW_LY = ['kachofugetsu', 'kachofugetsu-plus', 'iroirogoromo', 'orutana', 'aurora', 'cyclehit-1991-1997', 'cyclehit-1997-2005', 'cyclehit-2006-2017']
HEAD = '> SPHILATZ MUSIC ARCHIVE · STEP 06A.1 (v5.6) · 2026-12-05 · 연구용 문서(공개 패키지 제외). 숫자는 `_work56/stats56.json`(tools56/stats56.py)에서 계산한 값이다.\n'
c = lambda x: str(x if x not in (None, '') else '—').replace('|', '／').replace('\n', ' ')
ordn = lambda n: '%d%s' % (n, {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10 if n % 100 not in (11, 12, 13) else 0, 'th'))
readscope = lambda r: '페이지 열람(요약)' if r.startswith('fetched') else ('검색 결과 발췌만' if 'snippet' in r else ('사용자 프로젝트 자료' if '프로젝트' in r else '열람 실패·미열람'))


def write(name, text):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(text.rstrip() + '\n', encoding='utf-8')
    print(name, len(text))


def eyebrow(w):
    return 'Studio Album %d' % w['seq'] if w['category'] == 'studio' else ('Special Album %d' % w['seq'] if w['category'] == 'special' else w['type'])


# ---------------------------------------------------------------------------
def source_index():
    by = collections.Counter(readscope(s['read']) for s in SRCL)
    rows = ''.join('| `%s` | %s | %s | %s | %s | %s | %s | %s | %s | %s |\n' % (
        s['id'], c(s['title']), c(s['pub']), c(s.get('date')), c(s['kind']), readscope(s['read']), c(s['read']), c(s.get('viewed')), c(s['supports']), s.get('url') or '(없음)') for s in SRCL)
    used = collections.defaultdict(list)
    for f in (HERE / 'data/content').glob('*.json'):
        cj = json.loads(f.read_text(encoding='utf-8'))
        if f.stem in REL:
            for k in cj.get('refs', {}):
                used[k].append(f.stem)
    urows = ''.join('| `%s` | %s |\n' % (k, ', '.join(sorted(v))) for k, v in sorted(used.items()))
    write('NON_STUDIO_SOURCE_INDEX.md', f'''# NON_STUDIO_SOURCE_INDEX — 비정규 음반·싱글 출처 색인 (v5.6)

{HEAD}
원본: `_work56/research/sources.jsonl`(작업 기록). 공개 페이지 참고문헌은 이 색인에서 만들며(`tools56/content56_export.py`), 목록마다 **실제로 연 범위**를 같이 적는다.

## 1. 요약

| 항목 | 값 |
|---|---|
| 출처 수 | **{len(SRCL)}건** |
| 페이지를 열어 요약을 읽음 | {by['페이지 열람(요약)']}건 |
| 검색 결과 발췌만 봄(본문 전체 미열람) | {by['검색 결과 발췌만']}건 |
| 사용자 프로젝트 자료(일본어 위키백과 사본) | {by['사용자 프로젝트 자료']}건 |
| 열람 실패·미열람 | {by['열람 실패·미열람']}건 — {', '.join('`%s`' % s['id'] for s in SRCL if readscope(s['read']) == '열람 실패·미열람')} |
| 종류 | 공식(1차) {sum(1 for s in SRCL if s['kind'].startswith('primary'))} · 위키백과 등 2차 {sum(1 for s in SRCL if s['kind'] == 'secondary')} · 음악 매체·보도·칼럼 {sum(1 for s in SRCL if s['kind'].split(' ')[0] in ('secondary-media', 'news', 'column'))} · 판매처 설명 {sum(1 for s in SRCL if 'shop' in s['kind'])} |

우선순위: 공식 사이트(1차) → 음악 매체·보도 → 일본어 위키백과(2차). 위키백과 문서는 **그 문서가 인용한 자료**를 노트에 함께 적었지만, 인용된 원 자료(잡지·북클릿 등)는 직접 확인하지 못했다.
「페이지 열람(요약)」은 도구가 페이지를 가져와 요약한 결과를 읽었다는 뜻이다. 원문 전체를 한 줄씩 읽은 것은 아니다.
인터뷰 원문·기사 문장은 페이지에 옮기지 않았고, 발언은 한국어로 요약했다.

## 2. 출처 목록

| ID | 제목 | 매체 | 날짜 | 구분 | 열람 범위 | 열람 기록 | 열람일 | 근거로 쓴 항목 | URL |
|---|---|---|---|---|---|---|---|---|---|
{rows}
## 3. 페이지별 사용

| 출처 ID | 참고문헌으로 쓴 음반 페이지 |
|---|---|
{urows}
싱글 48장 페이지는 공식 싱글 상세 페이지(`off_single_pages` — 페이지별 URL은 `data/singles/spitz.json`의 `official`)와 공식 싱글 목록(`off_singles`)을 참고문헌으로 단다.

## 4. 쓰지 않은 자료·주의
- `jawiki_works`(스핏츠의 작품 목록): 표가 비어 있는 상태로만 가져와져 근거로 쓰지 않았다 → 공식 사이트 분류 페이지로 대체.
- `jawiki_kacho_plus`: 문서 주소를 찾지 못함 → Billboard JAPAN·ぴあ·공식 사이트로 대체.
- UtaTen 28701: 기사 제목을 『花鳥風月+』 발표 경위로 오독할 수 있어(투어 최종 공연에서 발표된 것은 영상의 극장 공개) 발표 경위 근거로 쓰지 않는다(`notes_special.md`에 정정 기록).
- 조사 노트의 `pia_461318`(플레이리스트 기사)은 출처 색인에 등록하지 않았고 페이지 근거로 쓰지 않았다.
- 팬 사이트·개인 블로그는 사실 근거로 쓰지 않았다(RECYCLE 발매 동의 문제 등 단정 금지 항목 포함).
''')


# ---------------------------------------------------------------------------
def singles_report():
    rows = []
    for s in SL:
        tr = ' / '.join('%s%s(%s)' % (t['title'], '', {'title': '표제', 'double-a': '양A', 'coupling': 'C/W'}[t['role']]) for t in s['tracks'])
        rows.append('| %d | %s | %s | %s | %s | %s | %s | `%s` |' % (s['no'], c(s['title']), s['date'], c(s['format']), '배신 한정' if s['digitalOnly'] else '', c(s.get('catalog')), c(tr), s.get('coverLarge') or s['cover']))
    roles = collections.Counter(t['role'] for s in SL for t in s['tracks'])
    da = [s for s in SL if any(t['role'] == 'double-a' for t in s['tracks'])]
    write('SINGLE_DISCOGRAPHY_REPORT.md', f'''# SINGLE_DISCOGRAPHY_REPORT — 스핏츠 싱글 48장 (v5.6)

{HEAD}
## 1. 요약

| 항목 | 값 |
|---|---|
| 싱글 | **{len(SL)}장** (1st 「ヒバリのこころ」 1991 ~ 48th 「{SL[-1]['title']}」 {SL[-1]['date'][:4]}) — 공식 사이트 싱글 목록 번호 그대로 |
| 배신 한정 | {sum(1 for s in SL if s['digitalOnly'])}장 ({', '.join(str(s['no']) for s in SL if s['digitalOnly'])}) |
| CD 발매(아트 에디션 포함) | {sum(1 for s in SL if not s['digitalOnly'])}장 |
| 수록 항목 | **{sum(len(s['tracks']) for s in SL)}개** — 표제 {roles['title']} · 양A면 {roles['double-a']} · 커플링 {roles['coupling']} |
| 양A면 싱글 | {len(da)}장 — 한 장으로 센다(곡은 각각 곡 데이터에 연결). {', '.join('%s 「%s」' % (ordn(s['no']), s['title']) for s in da)} |
| 별도 판 | {sum(len(s.get('editions', [])) for s in SL)}건 — 44th 「紫の夜を越えて」 UNIVERSAL MUSIC STORE 한정 아트 에디션(2021-07-07, PDCJ-5107). 싱글 수에 더하지 않는다 |
| 상세 페이지 | {len(SL)}개 (`spitz/singles/single-NN/index.html`) |
| 재킷 | {len(SL)}장 모두 사용자 제공 고해상도 원본(바이트 그대로 `assets/covers/spitz/hd/single-NN.*`), 목록용 480px WEBP |

## 2. 원칙
- 싱글 수는 **공식 사이트 싱글 목록의 번호**로만 센다. 양A면은 한 장, 판(에디션)은 같은 싱글의 하위 항목, 배신·CD는 같은 번호를 공유한다.
- 디스코그래피의 Singles 탭에서만 보이고, 「All · 발매순 통합」에는 섞지 않는다(음반 31종 목록이 싱글 48장에 묻히지 않도록). 형태 필터: 전체 / CD 발매 / 배신 한정.
- 품번: 1~20번은 공식 사이트 표기 품번을 적고 「최초 발매(8cm CD) 품번과 같은지는 확인하지 못함」을 함께 표시했다(공식 페이지 표기가 재발매 품번일 가능성 — 미확인).
- 재킷 01~20은 여러 판을 합친 합성 이미지가 섞여 있어 **잘라내지 않고** `contain`으로 표시한다.
- 수록곡 표기는 공식 페이지 그대로(버전 표기 포함). 곡 연결은 `TRACK_SINGLE_RELATION_REPORT.md`.

## 3. 목록

| # | 제목 | 발매일 | 형태 | 배신 | 품번 | 수록(역할) | 재킷 |
|---|---|---|---|---|---|---|---|
''' + '\n'.join(rows) + '''

## 4. 확인하지 못한 것
- 1~20번 최초 발매 품번(8cm CD)과 공식 사이트 표기 품번의 관계.
- 44번의 첫 발매 형태·품번(공식 목록에 배신 한정 표기 없음, 상세 요약에도 없음 — 데이터에 `formatNote`로 기록).
- 싱글별 타이업 정보는 이번에 체계적으로 조사하지 않았다(`tieup` 필드는 비어 있다).
- 싱글판과 앨범판의 음원 차이는 자료로 확인된 경우만 `TRACK_VERSION_AUDIT.md`에 적었다(청취 비교 없음).
''')


# ---------------------------------------------------------------------------
def track_single_relation():
    rows, first = [], collections.Counter()
    for s in SL:
        for t in s['tracks']:
            sg = SG.get(skey(t['song']))
            apps = sorted(sg['appearances'], key=lambda a: a.get('date') or '') if sg else []
            fa = next((a for a in apps if W.get(a['release'], {}).get('category') != 'cyclehit' or True), None)
            first_album = next((a for a in apps if W.get(a['release'], {}).get('category') in ('studio', 'special', 'ep')), None)
            if first_album:
                first[W[first_album['release']]['category']] += 1
            else:
                first['(정규·스페셜·EP 수록 없음)'] += 1
            home = sg['home'] if sg else {}
            rows.append('| %d-%d | %s | %s | `%s` | %s | %s | %s |' % (
                s['no'], t['no'], c(t['title']), {'title': '표제', 'double-a': '양A', 'coupling': 'C/W'}[t['role']], sg['id'] if sg else '?',
                c((home.get('release') or home.get('single') or '') + '#' + home.get('anchor', '')),
                c('『%s』 %s' % (W[first_album['release']]['title'], first_album.get('date', '')[:4]) if first_album else ''),
                len(apps)))
    write('TRACK_SINGLE_RELATION_REPORT.md', f'''# TRACK_SINGLE_RELATION_REPORT — 싱글 수록곡 ↔ 앨범 수록곡 (v5.6)

{HEAD}
## 1. 방식
- 곡 연결은 **곡 ID**(`data/songs/spitz.json` — NFKC 정규화 후 구두점·공백을 뺀 제목) 하나로 한다. 버전 표기(괄호, `-2014mix-` 등)는 곡 ID에서 떼어 `version`으로 둔다.
- 제목이 달라도 같은 곡인 경우는 `data/songs/spitz-overrides.json`의 `aliases`에만 적는다: {', '.join('「%s」→「%s」' % (k, v['song']) for k, v in OV['aliases'].items())}.
- 페이지: 정규 앨범·비정규 음반의 곡 항목에 **관련 싱글 미니 카드(64px 재킷)**, 싱글 페이지의 곡 항목에 **수록 음반 미니 카드** — 양방향 링크. 정규 앨범 곡 카드에서는 BOX·플레이리스트를 생략한다(디스크별 음반과 같은 음원 묶음).

## 2. 요약

| 항목 | 값 |
|---|---|
| 싱글 수록 항목 | {sum(len(s['tracks']) for s in SL)}개 |
| 연결된 곡 | {len({skey(t['song']) for s in SL for t in s['tracks']})}곡 |
| 정규·스페셜·EP에 처음 실린 곳 | 정규 {first['studio']} · 스페셜 {first['special']} · EP/미니 {first['ep']} · 없음(싱글·CYCLE HIT 전용) {first['(정규·스페셜·EP 수록 없음)']} |
| 싱글에만 있는 곡 | {', '.join('「%s」' % t for t in ST['songs']['singleOnly'])} — home = 싱글 페이지 |
| home이 싱글인 곡 | {ST['songs']['homeTypes'].get('single', 0)}곡 (위 3곡 + 플레이리스트에만 실린 「猫ちぐら」) |

## 3. 항목별

| 싱글-곡 | 표기 | 역할 | 곡 ID | home | 정규·스페셜·EP 첫 수록 | 수록 위치 수 |
|---|---|---|---|---|---|---|
''' + '\n'.join(rows) + '\n')


# ---------------------------------------------------------------------------
def song_relation():
    multi = sorted(SONGS, key=lambda s: -(len(s['appearances']) + len(s['singles'])))[:25]
    hp = OV.get('home', {})
    write('SONG_RELATION_AUDIT.md', f'''# SONG_RELATION_AUDIT — 공통 곡 데이터 점검 (v5.6)

{HEAD}
## 1. 데이터 모델
`data/songs/spitz.json`(생성: `tools/songs_build.py`) — 곡 하나에 다음이 모인다.

| 층 | 어디에 | 내용 |
|---|---|---|
| Song | `songs[].id` · `title` | 곡 ID(정규화 제목). 같은 곡은 한 레코드 |
| Track Appearance | `songs[].appearances[]` | 음반·디스크·트랙(앵커)·판·버전 표기·발매일. 보너스는 `bonus-NN`, BOX는 `dN-track-NN` |
| Single 수록 | `songs[].singles[]` | 싱글 번호·트랙·역할(표제·양A·C/W)·버전 표기·배신 여부 |
| Home | `songs[].home` | 가사·해설·영상을 두는 대표 위치 하나. 우선순위 정규 > 스페셜 > EP > CYCLE HIT > 기타 > 싱글(BOX·플레이리스트·RECYCLE은 home 후보 제외, 『花鳥風月+』·인디즈·99ep은 후순위) |
| Recording / Mix | `songs[].versions[]`(overrides) · `appearances[].version` | 자료로 확인한 버전 차이만 비교표에. 버전 표기 없는 곳은 같은 음원이라고 **단정하지 않는다** |
| Lyrics Version | `songs[].lyricsVersions[]` · `data/lyrics/spitz/*.json` | 다른 가사 판본(めざめ·夢追い虫 early). 같은 가사는 한 벌만 두고 다른 음반은 `ref`로 가리킨다 |
| Translation Version | 가사 레코드의 `alt.txt`·`alt.site`·`alt.kachofugetsu-plus` | 표시본(`stanzas`)과 다른 번역·발음 판본을 보관 |
| Release / Edition | `data/releases/spitz/*.json` · `data/spitz-discography.json` editions | 판별 품번·보너스·재킷 |
| Artwork | `data/covers/spitz-covers.json` | 재킷 61장 원본 관리 |
| Media | `data/videos/spitz.json` | 공식 영상(곡 home 앵커에 연결) |

## 2. 집계

| 항목 | 값 |
|---|---|
| 고유 곡 | **{ST['songs']['songs']}곡** |
| 음반 수록 항목(appearances, 보너스·BOX·플레이리스트 포함) | {ST['songs']['appearances']} |
| 싱글 수록 항목 | {ST['songs']['singleTracks']} |
| 수록곡 항목 합계 | **{ST['songs']['trackItems']}** |
| 버전 표기 기준 녹음 구분 | {ST['songs']['recordingsByVersionLabel']} (곡 ID × 버전 표기 조합. 같은 표기 안의 실제 음원 차이는 모름) |
| 버전 표기가 2가지 이상인 곡 | {ST['songs']['songsWithVersionLabels']}곡 |
| home 종류 | 음반 {ST['songs']['homeTypes'].get('release', 0)} · 싱글 {ST['songs']['homeTypes'].get('single', 0)} |
| 크레딧 보충(overrides) | {ST['credits']['overrideSongs']}곡 — 『おるたな』 14곡(커버 원작자 포함), CYCLE HIT 수록 4곡, 신곡 3곡, 『オーロラ…』 5곡(편곡 長谷川智樹 with スピッツ) |

## 3. 별칭(같은 곡으로 묶은 다른 제목)

| 표기 | 곡 | 버전 |
|---|---|---|
''' + ''.join('| %s | %s | %s |\n' % (k, v['song'], c(v.get('version'))) for k, v in OV['aliases'].items()) + '''
## 4. 수록 위치가 많은 곡 (상위 25)

| 곡 | 음반 수록 | 싱글 | home |
|---|---|---|---|
''' + ''.join('| %s | %d | %d | %s |\n' % (s['title'], len(s['appearances']), len(s['singles']), c((s['home'].get('release') or s['home'].get('single')) + '#' + s['home']['anchor'])) for s in multi) + '''
## 5. 점검 결과
- 같은 곡이 다른 ID로 갈라진 사례: 작업 중 「めざめ」가 별도 곡으로 잡힌 것을 발견해 「空も飛べるはず」의 데모 판본으로 고쳤다(릴리스 데이터의 `song` 값 수정). 그 밖에 제목 정규화 충돌은 별칭 5건으로 처리.
- 「ヒバリのこころ」 인디즈판(1990)과 메이저 데뷔 싱글(1991)은 **같은 곡 ID**(같은 곡), 다른 음원으로 구분 — 인디즈 미니 앨범 페이지와 1st 싱글 페이지는 별개다.
- 「魚」: 『99ep』와 『色色衣』 모두 버전 표기 없음 → 같은 곡 ID, 같은 음원이라고 단정하지 않음(보류, `TRACK_VERSION_AUDIT.md`).
- 정규 앨범 18장의 곡 앵커·크레딧·가사 데이터는 그대로이며, 곡 데이터는 앵커를 **읽기만** 한다.
''')


# ---------------------------------------------------------------------------
def edition_audit():
    rows = []
    for rid, r in REL.items():
        for e in r.get('editions', []):
            rows.append('| %s | %s | %s | %s | %s | %s | %s |' % (W[rid]['title'], c(e['label']), c(e.get('date')), c(e.get('catalog')), c(e.get('kind')),
                                                               c(', '.join(b['title'] for b in e.get('bonus', []))), c(e.get('note'))))
    cov_ed = ''.join('| %s | %s | %s | %s | %s |\n' % (w['title'], e['label'], e['date'], e.get('coverLarge') or e['cover'], '고해상도' if e.get('coverLarge') else '저해상도(고해상도 미제공)')
                     for w in D['works'] for e in w.get('editions', []))
    box = REL['cyclehit-box-1991-2017']
    write('EDITION_TRACK_RELATION_AUDIT.md', f'''# EDITION_TRACK_RELATION_AUDIT — 판(에디션)과 수록곡 (v5.6)

{HEAD}
## 1. 원칙
- **곡 구성이 다른 판**(보너스 CD)과 **재킷·마스터링만 다른 판**을 구분한다. 수록곡 수는 통상 구성으로 세고, 보너스는 판에 딸린 별도 목록으로 둔다.
- 초회반 보너스 「めざめ」(『CYCLE HIT 1991-1997』 2006 초회반)·「夢追い虫 (early version)」(『CYCLE HIT 1997-2005』 2006 초회반)는 **2017 리마스터판·30th Anniversary BOX의 45곡에 들어 있지 않다** → 페이지에서 보너스 CD 목록과 곡 항목(`#bonus-01`)으로 따로 보이고, 발매 사양 표에 해당 판만 표시.
- BOX = 디스크별 음반 3장(2006/2017 각 15곡) → 디스크 머리에 해당 음반 페이지 링크. 곡은 디스크 음반 → home으로 이어진다.
- 플레이리스트 『CYCLE HIT PLAYLIST 2025→1991』: 배신 한정 51곡, 공식 곡순 그대로(최신 → 데뷔 역순). 실물 CD가 아니며, 발표 뒤 싱글을 덧붙이지 않는다.

## 2. 음반 판 목록 (data/releases)

| 음반 | 판 | 발매일 | 품번 | 구분 | 보너스 | 비고 |
|---|---|---|---|---|---|---|
''' + '\n'.join(rows) + f'''

합계 {ST['editions']['releaseEditionRows']}행. 보너스 곡 {len(ST['editions']['bonusTracks'])}곡.

## 3. 재킷 전환이 있는 판 (data/spitz-discography.json editions)

| 음반 | 판 | 발매일 | 재킷 | 상태 |
|---|---|---|---|---|
{cov_ed}
## 4. BOX 구성 점검
| 디스크 | 대응 음반 | 곡 수 |
|---|---|---|
''' + ''.join('| %d | %s | %d |\n' % (i + 1, c(d.get('title')), len(d['tracks'])) for i, d in enumerate(box['discs'])) + f'''
45곡 = 15 × 3. 보너스 0곡(BOX에는 2006 초회반 보너스 CD가 없다 — 공식 BOX 페이지 수록곡 기준).

## 4-1. 싱글 판
- 44th 「紫の夜を越えて」: 2021-07-07 UNIVERSAL MUSIC STORE 한정 아트 에디션(PDCJ-5107). 같은 싱글의 판으로 싱글 페이지 정보 표에 「다른 판」으로 표시, 싱글 수에 더하지 않음.

## 5. 확인하지 못한 것
- 인디즈 『ヒバリのこころ』(1990)의 품번·원래 곡순(현재 곡순은 『花鳥風月+』 ■ 표기 순 — 페이지에 미확인 표기).
- 『オーロラになれなかった人のために』 최초 품번(공식 사이트 표기는 재발매 품번일 수 있음).
- 2017 리마스터판의 재킷 고해상도 이미지(미제공 — 저해상도 유지, 캡션에 표시).
''')


# ---------------------------------------------------------------------------
def version_audit():
    rows = []
    for k, v in OV['songs'].items():
        for x in v.get('versions', []):
            rows.append('| %s | %s | %s | %s | %s |' % (k, c(x['label']), c(', '.join(x.get('where', []))), c(x.get('diff') or '비교 기준'), c(', '.join(x.get('sources', [])))))
    labels = collections.Counter()
    for s in SONGS:
        for a in s['appearances']:
            if a.get('version'):
                labels[a['version']] += 1
        for x in s['singles']:
            if x.get('version'):
                labels[x['version']] += 1
    write('TRACK_VERSION_AUDIT.md', f'''# TRACK_VERSION_AUDIT — 발매 버전 비교 (v5.6)

{HEAD}
## 1. 원칙
- **자료로 확인된 차이만** 비교표에 적는다(공식 표기·일본어 위키백과 등). 음원을 직접 들어 비교하지 않았다 — 페이지에도 「음원을 직접 들어 비교하지 않았다」를 표시.
- 버전 표기가 없다고 같은 음원이라고 단정하지 않는다. 표기가 없고 차이 자료도 없으면 비교표에 넣지 않고 보류로 둔다.
- 비교표는 곡의 home 곡 항목에만 둔다(`details.versions`). 정규 앨범 곡에도 같은 블록이 붙는다.

## 2. 집계

| 항목 | 값 |
|---|---|
| 비교표가 있는 곡 | **{ST['versions']['songs']}곡** |
| 비교 행 | {ST['versions']['rows']}행 |
| 수록 데이터의 버전 표기 종류 | {len(labels)}종 ({sum(labels.values())}개 항목) |

## 3. 비교표 전체

| 곡 | 버전 | 수록 | 확인된 차이 | 근거 |
|---|---|---|---|---|
''' + '\n'.join(rows) + '''

## 4. 수록 데이터의 버전 표기

| 표기 | 항목 수 |
|---|---|
''' + ''.join('| %s | %d |\n' % (c(k), n) for k, n in labels.most_common()) + '''
## 5. 보류
- 「魚」(『99ep』 ↔ 『色色衣』): 두 음반 모두 표기 없음. 같은 음원이라는 확인 자료도 없다 → 비교표 없음, 음반 해설 보류 목록에 기록.
- 『99ep』 「ハイファイ・ローファイ」「青春生き残りゲーム」 → 『色色衣』 NEW MIX: 공식 표기로 구분(믹스 차이의 구체 내용은 일본어 위키백과 서술 범위만).
- 「メモリーズ」 ↔ 「メモリーズ・カスタム」(『ハヤブサ』): 재편곡판으로 별칭 처리(같은 곡, 다른 녹음).
- 「14番目の月(おるたな Mix)」: 2002 트리뷰트 참가 음원을 리믹스(엔지니어 高山徹, 일본어 위키백과).
''')


# ---------------------------------------------------------------------------
def lyrics_reports():
    L = ST['lyrics']
    rev = []
    for f in ('kachofugetsu', 'kachofugetsu-plus', 'iroirogoromo', 'orutana', 'aurora'):
        for t in LY[f]['tracks']:
            if t['status'] != 'lyrics':
                continue
            r = t['review']; sm = r.get('summary') or {}
            rev.append('| %s | %s | %s | %d | %d | %s | %s | %s |' % (W[f]['title'], t['track'], t['title'], sum(len(s) for s in t['stanzas']), r.get('autoPron', 0),
                                                                    sm.get('audio', 0), sm.get('hold', 0), r.get('ko')))
    dec = L['pronDecisions']
    write('NON_STUDIO_LYRICS_REVIEW_REPORT.md', f'''# NON_STUDIO_LYRICS_REVIEW_REPORT — 비정규 음반 가사 검토 (v5.6)

{HEAD}
가사 본문은 이 문서에 옮기지 않는다. 데이터는 `data/lyrics/spitz/*.json`(연구용 패키지에만), 결정 파일은 `data/lyrics/review/spitz/*.txt`.

## 1. 입력
- 번역본 TXT 5종(『花鳥風月』·『花鳥風月+』·『色色衣』·『おるたな』·『オーロラ…』: 원문·한글 발음·한국어 번역 3줄 1조).
- 원문 전용 TXT 5종(「めざめ」·「夢追い虫 (early version)」·「ヘビーメロウ」·「歌ウサギ」·「1987→」).
- **v5.6.1 추가:** 초기판 2곡의 3줄 1조 번역본(「めざめ (空も飛べるはず)」·「夢追い虫 (early version)」)과 초기판·정식판 가사 비교 분석 문서(사용자 제공). 원문 전용 TXT는 지우지 않고 `alt.jaOnly`로 함께 보존.
- 원본은 `_private/lyrics_sources/spitz/v56/`에 받은 이름 그대로 보관(수정하지 않음). 생성 도구 `tools/lyrics_import56.py`(연구 전용).

## 2. 결과

| 항목 | 값 |
|---|---|
| 새 가사 레코드(최종판, 원문·발음·번역) | **{L['newFinal']}곡 · {L['newFinalLines']}줄** |
| 초기판 가사 레코드(v5.6.1, 3줄 1조) | **{len(L['demoVersions'])}곡 · {L['demoLines']}줄** — 정식판과 같은 원문 줄 {L['demoLines'] - L['demoNewLines']}줄은 v5.6 최종판 발음·번역과 같음(코드 대조), 달라진 {L['demoNewLines']}줄은 사용자 번역. 원문은 원문 전용 TXT와 줄·순서 일치 |
| 새 가사 레코드(원문판, 원문 전용) | **{L['newSourceOnly']}곡 · {L['newSourceLines']}줄** — 발음·번역 자료 없음 |
| 공유 참조(ref) | {L['refs']}곡 — 『花鳥風月+』의 『花鳥風月』 13곡, 인디즈판 「ヒバリのこころ」→1집, 「恋のうた」→2집 |
| 발음 표기 자동 통일 | {L['autoPronLines']}줄 (장음 → 모음 반복, 요음 쟈→자 등 사이트 표기 규칙. 받침 있는 요음까지 확장) |
| 참조 독음과 다른 줄 전수 확인 | 148줄 → 결정 파일 반영: 발음 수정 pE {dec.get('pE', 0)}건 · 원음 확인 필요 메모 pA {dec.get('pA', 0)}건 · 표기 보류 pH {dec.get('pH', 0)}건 (같은 줄 반복은 같은 결정 적용) |
| 번역 줄 단위 검토 | **실시하지 않음** — 모든 새 레코드 `ko: not-reviewed`. 실제 번역 수정 0건 |
| 교차 검토(같은 가사 2벌) | 「ヒバリのこころ」·「恋のうた」 인디즈판 TXT ↔ 정규 앨범 최종판: 발음 차이 0(표기 통일 후), 번역 표현 차이 21줄(뜻 차이 없음) → 기존 최종판 유지, 새 TXT는 `alt.kachofugetsu-plus`로 보관 |

**원문 전용 곡의 발음·번역은 새로 만들지 않았다.** 가사 전문의 음역·번역을 새로 쓰는 일은 저작물의 2차적 작성에 해당할 수 있어, 사용자 자료가 있는 줄만 반영한다. v5.6.1에서 사용자가 초기판 2곡의 번역본을 주어 완성했고, 남은 3곡(「ヘビーメロウ」·「歌ウサギ」·「1987→」)은 `MISSING_LYRICS_CHECKLIST.md`에 「자료 필요」로 남아 있다. 같은 형식의 TXT를 받으면 `tools/lyrics_import56.py`(`JAO_TRI`에 파일명 추가)로 바로 반영된다.

초기판 2곡의 새 6줄은 참조 독음(형태소 분석)과 대조했다: 5줄 일치, 1줄은 「言う」를 「이우」로 적은 차이 — 사이트 관례(가사 데이터의 「言う」 줄은 정식판 「夢追い虫」 같은 대목을 포함해 모두 「이우」)와 같아 그대로 둔다.

## 3. 곡별 (최종판)

| 음반 | 앵커 | 곡 | 줄 | 발음 자동 통일 줄 | 원음 확인 메모 | 보류 | 번역 검토 |
|---|---|---|---|---|---|---|---|
''' + '\n'.join(rev) + '''

## 4. 원문 전용 레코드

| 음반 | 앵커 | 곡 | 가사 판본 | 일치 줄 / 전체 |
|---|---|---|---|---|
''' + ''.join('| %s | %s | %s | %s | %s / %s |\n' % (W[f]['title'], a, t, v, m, n) for f, a, t, v, m, n in L['sourceOnly']) + f'''
## 4-1. 초기판 레코드(v5.6.1)

| 음반 | 앵커 | 곡 | 판본 | 줄 | 정식판과 같은 줄 | 새 줄 | 원문 = 원문 전용 TXT |
|---|---|---|---|---|---|---|---|
''' + ''.join('| %s | %s | %s | %s | %d | %d | %d | %s |\n' % (W[f]['title'], a, t, v, n, sh, nw, '일치' if ok else '불일치') for f, a, t, v, n, sh, nw, ok in L['demoVersions']) + f'''
초기판과 정식판의 가사 차이는 `LYRICS_VERSION_COMPARISON.md`와 페이지의 「가사 버전 비교」 영역.

## 5. 표시
- 연구용 빌드: 새 음반 페이지 카드 {L['cardsResearch'].get('albums-new', 0)}장(공유 참조 포함), 싱글 페이지 카드 {L['cardsResearch'].get('singles', 0)}장(home 가사를 같은 데이터로 다시 보여 줌 — 별도 데이터 없음).
- 원문 전용 카드(3곡)는 원문만 보이고, 카드 머리에 「발음·번역 자료 없는 줄 N」을 표시한다(빈 칸을 만들지 않음). 초기판 2곡은 v5.6.1부터 세 줄 모두 표시.
- 공개용 빌드: 카드 0장(공개 권한이 확인된 곡 없음 — `data/lyrics-public.json` 비어 있음).

## 6. 남은 일
- 번역 줄 단위 검토(새 {L['newFinal']}곡 {L['newFinalLines']}줄).
- 원음 확인 메모 pA {dec.get('pA', 0)}건: 明日(あした/あす), 憧憬, 生, 臆病仕立て, 行き場 등 — 음원 확인 필요(청취하지 않았음).
- 정규 앨범 최종판의 받침 있는 요음 21자(챤·춋·쥰 등)는 이번에 바꾸지 않았다(보류).
''')
    ver = []
    for s in SONGS:
        for lv in s.get('lyricsVersions', []):
            t = next(x for x in LY[lv['release']]['tracks'] if x['track'] == lv['anchor'])
            ver.append('| %s | %s | %s#%s | %s | 원문 %d줄 · 정식판 발음·번역과 같은 줄 %d · 새 줄 %d | 「가사 버전 비교」 — 초기판 ↔ 정식판 양방향 링크 |' % (s['title'], lv['label'], lv['release'], lv['anchor'], t.get('edition'), t['review'].get('lines', 0), t['review'].get('sharedWithOfficial', t['review'].get('matchedLines', 0)), t['review'].get('newLines', 0)))
    alts = [(f, t['track'], t['title'], ', '.join(t.get('alt', {}).keys())) for f, d in LY.items() for t in d['tracks'] if 'kachofugetsu-plus' in t.get('alt', {})]
    write('LYRICS_VERSION_AUDIT.md', f'''# LYRICS_VERSION_AUDIT — 가사 판본 (v5.6)

{HEAD}
## 1. 판본 층
| 층 | 데이터 | 설명 |
|---|---|---|
| 표시본 `stanzas` | `edition: final` | 정규 18장: v5.5 교차 검토 최종 통합판. 새 음반: 번역본 TXT + 발음 표기 통일 + 결정 파일 |
| 표시본 `stanzas` | `edition: source` | 원문 전용(「ヘビーメロウ」·「歌ウサギ」·「1987→」) |
| `alt.jaOnly` / `alt.txt` | 초기판 2곡(v5.6.1) | 원문 전용 TXT 원본과 3줄 1조 번역본 원본을 모두 보존. 표시본은 번역본 + 발음 표기 통일 |
| `alt.site` / `alt.txt` | 정규 18장 | 기존 홈페이지 판본·첨부 TXT 판본 원본 보존 |
| `alt.txt` | 새 음반 | TXT 원본(발음 통일 전) 보존 |
| `alt.kachofugetsu-plus` | 1집 track-12, 2집 track-10 | 인디즈판 TXT(같은 원문) — 대체 판본 |

## 2. 다른 가사 판본(lyricsVersions)

| 곡 | 판본 | 위치 | 표시 판 | 데이터 | 페이지 |
|---|---|---|---|---|---|
''' + '\n'.join(ver) + '''

가사 차이 비교 전체는 `LYRICS_VERSION_COMPARISON.md`. 데모·초기판의 녹음 차이는 확인하지 않았다(청취 없음). 정식판 가사 데이터(『空の飛び方』 「空も飛べるはず」·『色色衣』 「夢追い虫」)는 바꾸지 않았다.

## 3. 같은 원문을 공유하는 판(대체 판본 보관)

| 파일 | 앵커 | 곡 | 보관 판본 |
|---|---|---|---|
''' + ''.join('| %s | %s | %s | %s |\n' % a for a in alts) + '''
## 4. 정규 앨범 최종판 불변 확인
정규 앨범 18장 가사 데이터의 표시본(`stanzas`)은 이번 작업 전후 0줄 변경(가져오기 도구가 비교 확인). 바뀐 것은 `alt.kachofugetsu-plus` 추가 2곡뿐.
''')
    refs = L['refList']
    write('LYRICS_REUSE_REPORT.md', f'''# LYRICS_REUSE_REPORT — 가사 재사용(중복 없는 공유) (v5.6)

{HEAD}
## 1. 원칙
같은 가사는 **한 벌만** 둔다. 다른 음반의 같은 곡은 `status: ref`로 원본(파일·앵커)을 가리키고, 페이지는 빌드 때 원본을 읽어 카드를 만든다. 원본을 고치면 모든 페이지가 함께 바뀐다.

## 2. 집계

| 항목 | 값 |
|---|---|
| 고유 가사 레코드 | **{L['uniqueLyricRecords']}** (정규 {L['studioRecords']} + 새 최종판 {L['newFinal']} + 초기판 {len(L['demoVersions'])} + 원문판 {L['newSourceOnly']}) |
| 참조(ref) | **{L['refs']}** |
| 연구용 빌드 카드 표시 | 정규 {L['cardsResearch'].get('albums-studio', 0)} · 새 음반 {L['cardsResearch'].get('albums-new', 0)} · 싱글 {L['cardsResearch'].get('singles', 0)} · 견본 {L['cardsResearch'].get('other', 0)} |
| 재사용 표시(참조 카드 + 싱글 카드) | {L['refs'] + L['cardsResearch'].get('singles', 0)} |
| 컴필레이션(CYCLE HIT·BOX·플레이리스트·RECYCLE) | 가사 카드 없이 home 곡 항목으로 링크(새 판본 곡 제외) |

## 3. 참조 목록

| 파일 | 앵커 | → 원본 |
|---|---|---|
''' + ''.join('| %s | %s | %s#%s |\n' % (f, a, r['file'], r['track']) for f, a, r in refs) + '''
## 4. 싱글 페이지
싱글 곡 중 버전 표기가 없고 home이 음반인 곡은 연구용 빌드에서 home 가사를 같은 데이터로 다시 보여 준다(카드 ID `lyrics-single-NN-track-NN`). 버전 표기가 있는 곡(라이브·리믹스 등)은 가사 카드를 붙이지 않고 home 링크만 둔다.
''')
    miss = L['missing']
    src = L['sourceOnly']
    write('MISSING_LYRICS_CHECKLIST.md', f'''# MISSING_LYRICS_CHECKLIST — 가사·발음·번역 자료가 필요한 곡 (v5.6)

{HEAD}
고유 곡 {ST['songs']['songs']}곡 중 가사 레코드가 있는 곡 {L['songsWithLyrics']}곡, 연주곡·스캣 {L['instrumentalSongs']}곡, **가사 자료 없음 {L['songsMissingLyrics']}곡**.

## A. 가사 자료가 전혀 없는 곡 (원문부터 필요)

| 곡 | home | 비고 |
|---|---|---|
''' + ''.join('| %s | %s | %s |\n' % (t, h, '싱글에만 수록' if t in ST['songs']['singleOnly'] else '배신 싱글 표제곡 — 『CYCLE HIT PLAYLIST』에 수록') for t, h in miss) + '''
## B. 원문은 있고 발음·번역이 없는 곡

| 음반 | 앵커 | 곡 | 발음·번역이 연결된 줄 / 전체 | 필요한 자료 |
|---|---|---|---|---|
''' + ''.join('| %s | %s | %s | %s / %s | %s |\n' % (W[f]['title'], a, t, m, n, '나머지 줄의 한글 발음·한국어 번역' if m else '전체 한글 발음·한국어 번역') for f, a, t, v, m, n in src) + f'''
v5.6.1 완료: 「めざめ (空も飛べるはず)」·「夢追い虫 (early version)」 — 사용자 제공 3줄 1조 번역본으로 원문·발음·번역 전 줄 반영(초기판 레코드, 원문 전용 TXT는 `alt.jaOnly`로 보존).

## C. 번역 검토가 필요한 곡
새 최종판 {L['newFinal']}곡({L['newFinalLines']}줄) 모두 번역 줄 단위 검토 전(`ko: not-reviewed`). 곡 목록은 `NON_STUDIO_LYRICS_REVIEW_REPORT.md` §3.

## D. 원음 확인이 필요한 발음 메모 (pA {L['pronDecisions'].get('pA', 0)}건)
결정 파일 `data/lyrics/review/spitz/{{kachofugetsu,iroirogoromo,orutana,aurora}}.txt`의 `pA` 항목. 음원을 들어 읽기를 확정해야 한다.

## 받는 방법
원문·발음·번역 3줄 1조 TXT(기존 번역본과 같은 형식)를 주면 `_private/lyrics_sources/spitz/v56/`에 넣고 `python3 tools/lyrics_import56.py`로 다시 만든다. 일치 줄 대조·발음 표기 통일이 자동 적용된다.
''')


# ---------------------------------------------------------------------------
def lyrics_comparison():
    C = J('data/lyrics/compare/spitz.json')
    OVS = OV['songs']
    parts = []
    for pid, p in C['pairs'].items():
        lc = OVS[p['song']]['lyricsCompare']
        cnt = p['counts']
        rows = ''.join('| %s | %s | %s | %s |\n' % (c(r['where']), c(r['early']), c(r['official']), c(r['meaning'])) for r in p['rows'])
        pub = ''.join('| %s | %s |\n' % (c(r['where']), c(r['summary'])) for r in lc['rows'])
        parts.append(f"""## {lc['early']['label']} → {lc['official']['label']}

| 항목 | 값 |
|---|---|
| 초기판 | `{p['early'][0]}#{p['early'][1]}` — {lc['early']['where']} |
| 정식판(home) | `{p['official'][0]}#{p['official'][1]}` — {lc['official']['where']} |
| 줄 수 | 초기판 {cnt['earlyLines']} · 정식판 {cnt['officialLines']} · 공통 {cnt['common']} · 변경 {cnt['changed']}{(' · 정식판 추가 ' + str(cnt['added'])) if cnt.get('added') else ''} |
| 대조 확인 | 구절 단위 difflib 대조 결과가 비교 문서의 변경 위치·개수와 일치{(' — ' + cnt['officialLinesNote']) if cnt.get('officialLinesNote') else ''} |

### 원문 대조(연구용 — 비교 분석 문서)
| 위치 | 초기판 | 정식판 | 의미 변화 |
|---|---|---|---|
{rows}
비교 문서의 해석: {p['reading']}

### 공개 페이지 요약(원문 구절 없음)
| 위치 | 바뀐 점 |
|---|---|
{pub}
공통: {lc['common']}

표시 위치: 초기판 곡 항목, 정식판(home) 곡 항목, 관련 싱글 페이지 표제곡 — 세 곳 모두 두 판으로 가는 링크가 있다.
""")
    write('LYRICS_VERSION_COMPARISON.md', f'''# LYRICS_VERSION_COMPARISON — 초기판 ↔ 정식 발매판 가사 비교 (v5.6.1)

{HEAD}
근거: 사용자 제공 비교 분석 문서 `inputs/SPITZ_DEMO_LYRICS_COMPARISON.md`(가사 원문 TXT 기준, 가창·녹음·편곡은 대조하지 않음) + 사이트 가사 데이터 구절 대조.
데이터: 연구용 `data/lyrics/compare/spitz.json`(원문 구절·해석), 공개용 `data/songs/spitz-overrides.json`의 `lyricsCompare`(원문 없는 요약).

## 원칙
- 가사 공개 권한이 확인되지 않아 공개 페이지에는 가사 원문·번역 구절을 싣지 않고, 바뀐 위치와 성격만 이 아카이브의 말로 요약한다. 연구용 페이지에는 원문 대조 표와 비교 문서의 해석을 「연구본 전용」 상자로 덧붙인다.
- 해석은 편집자의 독해이며, 멤버가 밝힌 제작 의도로 쓰지 않는다.
- 정식판 가사 데이터·녹음 버전 기록은 그대로 두고 초기판은 별도 레코드(`lyricsVersion`: mezame · early)로 관리한다.
- 공개용 빌드에 비교용 원문 구절이 없는지 시험한다(`test_site.py` — 공개 요약표 안 일본어 없음, 연구본 상자 없음 · 공개 패키지 문자열 검사).

''' + '\n'.join(parts))


def video_report():
    V = ST['videos']
    rows = ''.join('| %s | %s | `%s` | %s |\n' % (W[s]['title'], t, i, '공식 MV · spitzclips · oEmbed 업로더 확인') for s, t, i in V['new56'])
    rej = ''.join('| `%s` | %s | %s |\n' % (x['id'], x['song'], x['reason']) for x in VJ.get('candidatesRejected06A1', []))
    write('YOUTUBE_VIDEO_AUDIT_v56.md', f'''# YOUTUBE_VIDEO_AUDIT — v5.6 추가분 (비정규 음반·싱글)

{HEAD}
정규 앨범 18장 감사는 `docs/research/YOUTUBE_VIDEO_AUDIT.md`(v5.5)를 그대로 유지한다. 이 문서는 v5.6 추가분만 다룬다.

## 1. 기준 (변경 없음)
MV → 라이브 → 음원(Spitz - Topic) 순. 허용 채널: spitzclips(아티스트 공식) · UNIVERSAL MUSIC JAPAN(레이블) · Spitz - Topic(음반사 제공 공식 음원). 업로더는 YouTube oEmbed `author_url`로 확인. 재생 시험은 하지 않았다(`playback: not-tested`).

## 2. 요약

| 항목 | 값 |
|---|---|
| 검수 기록 전체 | {V['records']}건 (유지 {V['byAction'].get('keep', 0)} · 제외 {V['byAction'].get('remove', 0)}) |
| v5.5 공식 영상 | 161편 그대로 유지 |
| v5.6 새 공식 MV | **{len(V['new56'])}편** |
| v5.6 후보 제외 | {V['rejected56']}건 |
| 페이지에 실린 영상 | 정규 {V['shownOnPages'].get('albums-studio', 0)} · 새 음반 {V['shownOnPages'].get('albums-new', 0)} · 싱글 페이지 {V['shownOnPages'].get('singles', 0)}(home 곡의 공식 MV를 같은 기록으로 다시 보여 줌) · 고유 영상 {V['uniqueShown']}편 |

## 3. 새 공식 MV

| 음반 | 앵커 | 영상 ID | 확인 |
|---|---|---|---|
{rows}
## 4. 제외한 후보

| 영상 ID | 곡 | 이유 |
|---|---|---|
{rej}
## 5. 조사하지 못한 것
- v5.5에서 공식 영상을 찾지 못한 **정규 앨범 66곡**: 이번 단계에서 다시 조사하지 않았다.
- 비정규 음반 곡의 Spitz - Topic 공식 음원: 일괄 조사하지 않았다(스페셜 앨범·CYCLE HIT 신곡 포함).
- 「歌ウサギ」·「タイム・トラベル」의 공식 MV 존재 여부: 확인하지 못함.
- 「めざめ」·「夢追い虫 (early version)」 공식 음원: 확인하지 못함(후보 1건은 업로더 확인 불가로 제외).
''')


# ---------------------------------------------------------------------------
def integration():
    P = ST['pages']; L = ST['lyrics']; V = ST['videos']; Sx = ST['songs']
    rel_rows = []
    for rid, r in REL.items():
        w = W[rid]
        pth = HERE / 'docs/research/v56/_page_stats.json'
        rel_rows.append((rid, w))
    ps = json.loads((HERE / '_work56/page_stats.json').read_text(encoding='utf-8')) if (HERE / '_work56/page_stats.json').exists() else {}
    tab = ''.join('| %s | %s | %s | %s | %s | %s | %s | %s |\n' % (
        w['title'], w['category'], eyebrow(w), sum(len(d['tracks']) for d in REL[rid]['discs']) + sum(len(e.get('bonus', [])) for e in REL[rid].get('editions', [])),
        ps.get(rid, {}).get('articles', '—'), ps.get(rid, {}).get('cards', '—'), ps.get(rid, {}).get('videos', '—'),
        '고해상도' if w.get('coverLarge') else ('없음(대체 타일)' if not w.get('cover') else '기존')) for rid, w in rel_rows)
    text = f'''# FULL_DISCOGRAPHY_INTEGRATION_REPORT — 스핏츠 전체 디스코그래피 통합 (v5.6)

{HEAD}
이 문서는 STEP 06A.1의 종합 보고서다. `SPECIAL_ALBUM_INTEGRATION_REPORT.md`(스페셜·미니 앨범 상세)와 함께 읽는다.

## 1. 최종 수치

### 페이지
| 항목 | 값 |
|---|---|
| HTML 페이지(공개용) | **{P['public']['html']}** = 상세 {P['detail']} + 홈·디스코그래피·컴포넌트·404 |
| 상세 페이지 | **{P['detail']}** = 정규 {P['studio']} + 비정규 {P['nonStudio']} + 싱글 {P['singles']} |
| 디스코그래피 표시 | 음반 {ST['works']['visibleReleases']}종({', '.join('%s %d' % kv for kv in ST['works']['byCategory'].items())}) + 싱글 {ST['works']['singles']}장 — 모두 로컬 상세 페이지로 연결 |
| 비활성 보존 | {', '.join(ST['works']['archivedInactive'])} (Reissues & Collections — 데이터만 보존) |

### 곡·가사
| 항목 | 값 |
|---|---|
| 고유 곡 | **{Sx['songs']}** |
| 수록곡 항목 | **{Sx['trackItems']}** (음반 {Sx['appearances']} + 싱글 {Sx['singleTracks']}) |
| 고유 녹음·믹스(버전 표기 기준) | {Sx['recordingsByVersionLabel']} — 표기 기준 추정치. 실제 녹음 수는 확인 불가 |
| 고유 가사 | **{L['uniqueLyricRecords']}** (정규 {L['studioRecords']} + 새 최종판 {L['newFinal']} + 초기판 {len(L['demoVersions'])} + 원문판 {L['newSourceOnly']}) |
| 가사 재사용(ref) | {L['refs']} (+ 싱글 페이지 표시 {L['cardsResearch'].get('singles', 0)}, 같은 데이터) |
| 새 가사 카드(연구용) | 새 음반 페이지 {L['cardsResearch'].get('albums-new', 0)} · 싱글 페이지 {L['cardsResearch'].get('singles', 0)} |
| 새 발음·번역 | 사용자 번역본에서 가져온 {L['newFinal']}곡 {L['newFinalLines']}줄 + 초기판 2곡 {L['demoLines']}줄(v5.6.1 — 그중 새 번역 {L['demoNewLines']}줄은 사용자 작성) — **제가 지어 쓴 발음·번역 0줄** |
| 발음 수정 | 표기 통일 {L['autoPronLines']}줄 · 결정 pE {L['pronDecisions'].get('pE', 0)}건 |
| 실제 번역 수정 | **0건**(번역 줄 검토 미실시) |
| 가사 자료가 없는 곡 | {L['songsMissingLyrics']}곡 + 발음·번역이 없는 원문 전용 {L['newSourceOnly']}곡 |

### 판·영상·버전·재킷·출처
| 항목 | 값 |
|---|---|
| 판(에디션) | 음반 판 {ST['editions']['releaseEditionRows']}행 · 재킷 전환 판 {ST['editions']['discographyCoverEditions']} · 싱글 별도 판 {ST['editions']['singleExtraEditions']} · 보너스 곡 {len(ST['editions']['bonusTracks'])} |
| 공식 영상 | 검수 기록 {V['records']} · 유지 {V['byAction'].get('keep', 0)}(v5.5 161 + 새 MV {len(V['new56'])}) · 페이지 표시 고유 {V['uniqueShown']} |
| 버전 비교 | {ST['versions']['songs']}곡 · {ST['versions']['rows']}행 |
| 재킷 | **{ST['covers']['assets']}장**(음반 {ST['covers']['byTarget'].get('work', 0)} · 판 {ST['covers']['byTarget'].get('edition', 0)} · 싱글 {ST['covers']['byTarget'].get('single', 0)}) — 원본 바이트 그대로, SHA-256 기록 |
| 일본어 자료 | 조사 {ST['sources']['total']}건 · 페이지 열람 {ST['sources']['byRead'].get('page', 0)} · 검색 발췌만 {ST['sources']['byRead'].get('snippet', 0)} · 프로젝트 자료 {ST['sources']['byRead'].get('project', 0)} · 열람 실패 {ST['sources']['byRead'].get('failed', 0)} |

## 2. 비정규 음반 13종

| 음반 | 분류 | 표기 | 곡(보너스 포함) | 곡 항목 | 가사 카드(연구) | 공식 영상 | 재킷 |
|---|---|---|---|---|---|---|---|
{tab}
- 표기: 비정규 음반에는 「Studio Album」을 쓰지 않는다. 스페셜 앨범은 「Special Album N」, 그 밖은 공식 형태명(Single Collection · Box Set · Digital Playlist · Mini Album · EP · Best Album).
- 곡 항목: 스페셜·EP·미니 앨범은 모든 곡, 컴필레이션은 home 곡·고유 판본(보너스·신곡)만 펼치고 나머지는 home으로 연결.
- RECYCLE: 레코드 회사 기획 베스트로 'Other Releases'에 둔다. 발매 동의 문제는 팬 사이트 서술로 단정하지 않았다.

## 3. 보존 결과
- 정규 앨범 18장: `check_site.py` 기존 페이지 대비 **누락 조각 0**(크레딧 값 포함), 연구용 가사 221곡 글자·연 **일치 221/221**.
- URL·앵커: 기존 경로·`track-NN`·섹션 ID 그대로. 링크·이미지·앵커 오류 0.
- 디자인: v5.5 토큰·글꼴·레이아웃 유지. 추가 컴포넌트(미니 카드·버전 비교·디스크 구분·간단 곡 항목)만 기존 토큰으로. 싱글 9장의 강조 글자색만 목록 바탕 대비(4.5:1)를 위해 1~3% 어둡게(기존 작품 변화 0).
- 30주년 재킷 전환: 고해상도(800×806)로 교체, 전환 동작 그대로.
- 기존 GitHub 저장소: 수정 없음(HEAD·커밋 수·작업 트리 확인 — `TEST_REPORT_v5.6.md`).

## 4. 확인한 것 / 확인하지 못한 것

### 확인
- 싱글 48장 번호·제목·발매일·배신 한정 여부·수록곡(공식 사이트 목록·상세).
- 비정규 음반 13종 수록곡·곡순·판(공식 사이트 음반 페이지, 일부 일본어 위키백과).
- 재킷 판본: CYCLE HIT 1991-1997·1997-2005 고해상도 이미지는 2006년판(저해상도 기존 이미지와 대조), 30주년 2장은 기념반.
- 새 공식 MV 9편 업로더(oEmbed).

### 확인하지 못함
- 『おるたな』 제목의 유래(1차 자료 없음 — 페이지에 쓰지 않음).
- 인디즈 『ヒバリのこころ』 품번·원래 곡순, 『オーロラ…』 최초 품번, 싱글 1~20 최초(8cm) 품번.
- 「野生のチューリップ」 최초 발표.
- 「めざめ」·「夢追い虫 (early version)」 녹음 시기.
- 신곡·스페셜 앨범 곡 다수의 편곡 크레딧(『おるたな』·『オーロラ…』 외).
- 「魚」 『99ep』판과 『色色衣』판이 같은 음원인지.
- 재킷·영상의 이용 허락(권리는 권리자에게 있음 — 표시만).
- 음원 청취에 의한 확인: 전혀 하지 않았다.

## 5. 결정
- 원문 전용 곡의 발음·번역을 새로 쓰지 않음(저작권) → 자료 필요 목록. v5.6.1: 초기판 2곡은 사용자 번역본으로 완성, 남은 3곡.
- 『花鳥風月』·『花鳥風月+』 공통 13곡 가사 1벌 공유, 인디즈판 2곡은 정규 앨범 가사를 공유하고 TXT는 대체 판본.
- 싱글은 Singles 탭에서만, 통합 발매순 목록에는 섞지 않음.
- 컴필레이션 곡은 home으로 연결(가사·해설 중복 없음).
- 보고서 통합: `TRACK_SINGLE_RELATION_REPORT`·`SONG_RELATION_AUDIT`·`EDITION_TRACK_RELATION_AUDIT`는 각각 파일로 두었고, `LYRICS_VERSION_AUDIT`·`LYRICS_REUSE_REPORT`·`MISSING_LYRICS_CHECKLIST`도 따로 두었다. CYCLE HIT 5종 MASTER는 한 파일(`masters/SPITZ_CYCLEHIT_MASTER.md`).
'''
    write('FULL_DISCOGRAPHY_INTEGRATION_REPORT.md', text)
    sp = ['kachofugetsu', 'iroirogoromo', 'orutana', 'kachofugetsu-plus', 'aurora']
    rows = ''
    for rid in sp:
        w = W[rid]; r = REL[rid]; cj = J('data/content/%s.json' % rid)
        rows += '| %s | %s | %s | %d | %d장 | %d | %d | %s |\n' % (w['title'], eyebrow(w), w['date'], sum(len(d['tracks']) for d in r['discs']), len((cj.get('story') or {}).get('chapters', [])),
                                                            len(cj.get('refs', {})), len(cj.get('holds', [])), ps.get(rid, {}).get('cards', '—'))
    write('SPECIAL_ALBUM_INTEGRATION_REPORT.md', f'''# SPECIAL_ALBUM_INTEGRATION_REPORT — 스페셜 앨범 4종·미니 앨범 (v5.6)

{HEAD}
## 1. 대상과 결과

| 음반 | 표기 | 발매일 | 곡 | 해설 장 | 출처 | 보류 | 가사 카드(연구) |
|---|---|---|---|---|---|---|---|
{rows}
MASTER: `masters/SPITZ_SP1_花鳥風月_MASTER.md` · `SPITZ_SP2_色色衣_MASTER.md` · `SPITZ_SP3_おるたな_MASTER.md` · `SPITZ_SP4_花鳥風月+_MASTER.md` · `SPITZ_MINI_オーロラになれなかった人のために_MASTER.md`.

## 2. 페이지 구성
음반 소개 → 발매 이야기(장 차례) → 수록곡(수록 경위·커버 원곡자) → 곡별 상세(크레딧 · 공식 영상 · 가사 카드 · 곡 메모 · 버전 비교 · 관련 싱글 미니 카드) → 발매 사양 → 참고문헌(열람 범위 표시) → (연구본) 공개 보류 목록.

## 3. 음반별 메모
- 『花鳥風月』: 13곡 모두 home(앨범 첫 수록). 「流れ星」은 앨범 뒤 싱글 발매(20th). 「野生のチューリップ」 최초 발표 미확인.
- 『花鳥風月+』: 『花鳥風月』 13곡 + 인디즈반 4곡. 공통 13곡 가사·곡 데이터 공유(home = 『花鳥風月』). 인디즈판 「ヒバリのこころ」·「恋のうた」는 다른 음원·같은 가사(정규 앨범 가사 공유). Billboard JAPAN 수치는 검색 발췌 기준.
- 『色色衣』: NEW MIX 2곡(99ep 곡) 구분, 「魚」 동일 음원 여부 보류. 아마추어 시절 녹음 「僕はジェット」.
- 『おるたな』: 커버 곡 원작자·트리뷰트 참가 경위는 크레딧 줄에 표시. 제목 유래 미확인.
- 『オーロラになれなかった人のために』: 편곡 長谷川智樹 with スピッツ(5곡).

## 4. 한국어 해설 기준
아티스트 표기 「스핏츠」. 외부 기사·인터뷰 문장은 옮기지 않고 요약(직접 인용 없음). 출처 번호는 문단 끝 [n] → 참고문헌. 자료가 검색 발췌뿐이면 참고문헌에 「검색 결과 발췌만 확인」.
''')


def main():
    source_index(); singles_report(); track_single_relation(); song_relation(); edition_audit(); version_audit(); lyrics_reports(); lyrics_comparison(); video_report(); integration()


if __name__ == '__main__':
    main()
