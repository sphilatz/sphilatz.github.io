# -*- coding: utf-8 -*-
"""v5.6 docs/ 갱신: COVER_ASSET_MAPPING(신규) · CHANGELOG_v5.6(신규) · DESIGN_SYSTEM·DISCOGRAPHY_STRUCTURE·EDITORIAL_GUIDE·PROJECT_STATE(v5.6 절 추가)
여러 번 실행해도 같은 절이 중복되지 않도록 표지(<!-- v5.6 -->)로 교체한다."""
import json, pathlib, re
HERE = pathlib.Path(__file__).resolve().parent.parent
DOC = HERE / 'docs'
J = lambda p: json.loads((HERE / p).read_text(encoding='utf-8'))
ST = J('_work56/stats56.json')
COV = J('data/covers/spitz-covers.json')
D = J('data/spitz-discography.json'); W = {w['id']: w for w in D['works']}
SL = {s['id']: s for s in J('data/singles/spitz.json')['singles']}
MARK = '<!-- v5.6 -->'


def put(name, section, top=False):
    p = DOC / name
    s = p.read_text(encoding='utf-8') if p.exists() else ''
    s = re.sub(re.escape(MARK) + r'.*?' + re.escape(MARK + ' end') + r'\n?', '', s, flags=re.S)
    block = MARK + '\n' + section.strip() + '\n' + MARK + ' end\n'
    if top:
        lines = s.split('\n', 1)
        s = lines[0] + '\n\n' + block + '\n' + (lines[1] if len(lines) > 1 else '')
    else:
        s = s.rstrip() + '\n\n' + block
    p.write_text(s, encoding='utf-8')
    print('갱신', name)


def mapping():
    rows = []
    for a in COV['assets']:
        tg = a['target']
        if tg['type'] == 'single':
            what = '%s Single 「%s」' % (SL[tg['id']]['no'], SL[tg['id']]['title'])
        elif tg['type'] == 'edition':
            what = '『%s』 %s' % (W[tg['id']]['title'], next(e['label'] for e in W[tg['id']]['editions'] if e['id'] == tg['edition']))
        else:
            what = '『%s』' % W[tg['id']]['title']
        rows.append('| `%s` | %s | %s | `%s` | %s | %d×%d | %s | `%s` · `%s` | %s |' % (
            a['key'], tg['type'], what, a['original'].split('/', 1)[1], a['format'], a['size'][0], a['size'][1], a['sha256'][:16] + '…',
            a['display']['hd'], a['display']['list'], a.get('oldResolution') or '신규'))
    text = f'''# COVER_ASSET_MAPPING — 고해상도 재킷 61장 매핑 (v5.6)

> 원본 관리 목록 `data/covers/spitz-covers.json`(공개·연구 공통) · 생성·재생성 `python3 tools/covers_build.py` · 원본 보관 `_private/cover_originals/v56/`(연구용 패키지).

## 1. 원칙
- 제공 원본 **60장(SPITZ_COVER_ASSETS_v5.6.zip) + 1장(추가 첨부 BOX 재킷) = 61장**. 파일명·비율·색을 바꾸지 않는다 — 자르기·확대·재압축 없음.
- 상세 페이지 상단(`hd/`) = **원본 바이트 그대로**(SHA-256 기록, 시험에서 해시 대조). 목록·카드(`list/`) = 긴 변 480px WEBP(품질 84) 변환본, 지연 로딩.
- 데이터(`cover`·`coverLarge`)가 `list/`·`hd/`를 가리키므로 다시 빌드해도 저해상도로 돌아가지 않는다. `covers_build.py`는 원본에서 매번 같은 결과를 만든다.
- 추가 BOX 재킷은 이름이 `.webp`였지만 실제 형식은 **JPEG(800×895)** 이라 원본 바이트 그대로 `hd/cyclehit-box-1991-2017.jpg`로 둔다(형식 변환 없음). 보관 이름은 받은 이름의 확장자만 실제 형식에 맞춘 「CYCLE HIT 1991-2017 Spitz Complete Single Collection.jpg」.
- 판본: 『CYCLE HIT 1991-1997』·『1997-2005』 고해상도 이미지는 **2006년판** 재킷과 같다(기존 저해상도와 평균제곱오차 대조). 2017 리마스터판 재킷은 고해상도가 없어 저해상도 그대로 두고 캡션에 표시.
- 권리: 61장 모두 **미확인**(아카이브 표시용 · 권리는 권리자에게 있음). 이용 허락을 임의로 기록하지 않는다.
- 싱글 01~20 재킷은 여러 판이 합쳐진 이미지가 있어 정사각형으로 자르지 않고 `contain`으로 보인다.

## 2. 집계
| 항목 | 값 |
|---|---|
| 재킷 | **{len(COV['assets'])}장** — 음반 {ST['covers']['byTarget'].get('work', 0)} · 30주년 기념반 {ST['covers']['byTarget'].get('edition', 0)} · 싱글 {ST['covers']['byTarget'].get('single', 0)} |
| `hd/` 합계 | {ST['covers']['hdBytes'] / 1048576:.1f} MB(원본 그대로) |
| 제공되지 않은 재킷 | {' · '.join(COV.get('notProvided', []))} |

## 3. 매핑

| 키 | 대상 | 작품 | 원본 파일(보관 경로 v56/ 아래) | 형식 | 크기 | SHA-256 | 표시 파일(hd · list) | 이전 해상도 |
|---|---|---|---|---|---|---|---|---|
''' + '\n'.join(rows) + '\n'
    (DOC / 'COVER_ASSET_MAPPING.md').write_text(text, encoding='utf-8')
    print('생성 COVER_ASSET_MAPPING.md')


def changelog():
    L = ST['lyrics']; V = ST['videos']; P = ST['pages']
    text = f'''# CHANGELOG v5.6 — STEP 06A.1 전체 디스코그래피 확장 (2026-12-05)

기존 GitHub 저장소와 이력은 수정하지 않았다. 디자인은 재설계하지 않고 v5.5 토큰·글꼴·레이아웃 위에 컴포넌트만 더했다.

## 추가
- **상세 페이지 61개** — 비정규 음반 13종(스페셜 4 · CYCLE HIT 5 · EP·미니 3 · RECYCLE 1) + 싱글 48장. 상세 페이지 합계 {P['detail']}(정규 18 포함), 디스코그래피의 모든 표시 작품이 로컬 페이지로 연결.
- **Singles 카테고리** 활성화(공식 번호 1~48, 배신 한정 6장). 형태 필터(전체 · CD 발매 · 배신 한정). 「All · 발매순 통합」에는 싱글을 섞지 않음.
- **공통 곡 데이터** `data/songs/spitz.json`(고유 곡 {ST['songs']['songs']} · 수록 항목 {ST['songs']['trackItems']}) — 곡 ID · 수록 위치 · 싱글 · home · 버전 · 가사 판본. 도구 `tools/songs_build.py`, 보충 `data/songs/spitz-overrides.json`.
- **비정규 음반 데이터** `data/releases/spitz/*.json`(디스크 · 곡순 · 판 · 보너스), **해설** `data/content/<id>.json` 13종(음반 소개 · 발매 이야기 · 곡 메모 · 보류 항목, 참고문헌마다 열람 범위 표시).
- **고해상도 재킷 61장**(`hd/` 원본 바이트 · `list/` 480px WEBP) — `data/covers/spitz-covers.json`, `tools/covers_build.py`. 5·6집 30주년 기념반 재킷도 고해상도로 교체(전환 동작 그대로).
- **페이지 생성기** `tools/release_render.py` — 정규 앨범과 같은 마크업. 디스크 구분(BOX), 초회반 보너스 CD 별도 목록·곡 항목, 발매 사양 표, 컴필레이션 곡은 home으로 연결.
- **관련 싱글·수록 음반 미니 카드**(64px 재킷, 양방향 링크)와 **발매 버전 비교**(자료로 확인된 차이만, {ST['versions']['songs']}곡 {ST['versions']['rows']}행) — 정규 앨범 18장 곡 항목에도 추가(기존 콘텐츠 뒤에 붙임).
- **가사**: 새 최종판 {L['newFinal']}곡 {L['newFinalLines']}줄(사용자 번역본), 원문판 {L['newSourceOnly']}곡(발음·번역은 일치 줄만), 공유 참조 {L['refs']}곡. 연구용 카드 — 새 음반 {L['cardsResearch'].get('albums-new', 0)} · 싱글 {L['cardsResearch'].get('singles', 0)}. 공개용 0(권한 미확인).
- **공식 MV {len(V['new56'])}편** 추가(spitzclips, oEmbed 업로더 확인), 후보 {V['rejected56']}건 제외.
- 연구 문서: MASTER 9개(13종 — CYCLE HIT 5종 통합), 출처 색인, 가사 검토·판본·재사용·자료 필요 목록, 싱글·곡 관계·판·버전·영상 감사, 통합 보고서(`docs/research/v56/`).

## 바뀐 것
- `tools/build.py`: 싱글을 Singles 작품으로 합치고 곡 수 집계를 데이터에 넣음. 강조 글자색 대비 기준에 목록 바탕(--bg)을 추가 → 싱글 9장의 강조색만 1~3% 어둡게(기존 작품 변화 0).
- `assets/v5/sphilatz.js`: 통계(음반 · 싱글 · 에디션 · 고유 곡 · 수록곡 항목 · 상세 페이지), 싱글 형태 필터, 이전·다음 이동을 모든 분류로 일반화(정규 앨범 동작 그대로).
- `assets/v5/sphilatz.css`: §12(미니 카드 · 버전 비교 · 디스크 제목 · 간단 곡 항목 · 원문 전용 표시) 추가.
- `tools/lyrics_render.py`: 발음·번역이 없는 줄은 빈 칸을 만들지 않음(정규 18장 출력 변화 없음).
- `tools/migrate_album.py`: 곡 항목 끝에 버전 비교·관련 싱글·다른 수록 음반, 30주년 재킷 전환이 고해상도를 사용.
- `tools/release.py`·`verify_public.py`·`check_site.py`·`test_site.py`·`cover_report.py`: 새 데이터·페이지·도구 반영. 새 음반은 기존 페이지가 없으므로 보존 대조에서 제외.

## 보존
- 정규 앨범 18장 기존 문장·표·링크·앵커·크레딧 누락 0, 가사 221곡 글자·연 일치 221/221(연구용).
- URL 구조 그대로(`spitz/albums/<slug>/` + 새 `spitz/singles/single-NN/`). 비활성 SHM-CD 컬렉션 데이터 보존.
- 받은 TXT 10개·재킷 원본 61장·ZIP 안내 문서 4개 원본 그대로 연구용에 보관. 삭제한 자료 없음.

## 하지 않은 것(한계)
- 원문 전용 5곡의 발음·번역 작성(저작권 — 자료 필요 목록으로).
- 새 가사 {L['newFinal']}곡의 번역 줄 단위 검토(실제 번역 수정 0건).
- v5.5 공식 영상 미확인 66곡 재조사, 비정규 음반 곡 Topic 음원 일괄 조사.
- 음원 청취 확인, 영상 실제 재생 확인, 재킷·영상·가사 이용 허락 확인.
'''
    (DOC / 'CHANGELOG_v5.6.md').write_text(text, encoding='utf-8')
    print('생성 CHANGELOG_v5.6.md')


def design():
    put('DESIGN_SYSTEM.md', '''## v5.6 추가 — 비정규 음반·싱글 상세 (STEP 06A.1, 2026-12-05)

재설계 없음. 기존 토큰(`--al-*`, `--muted`, `--line`, `--sp-*`, `--r-*`, `--fs-*`)만 써서 컴포넌트 5개를 더했다(`sphilatz.css` §12).

| 컴포넌트 | 클래스 | 규칙 |
|---|---|---|
| 관련 항목 미니 카드 | `.rel-row > .rel-block > .rel-list > li > a` | 재킷 **64px**(`.rel-cover`, `object-fit: contain` — 합성 재킷도 잘리지 않음) + 작은 메타(번호 · 날짜 · 역할) + 제목(일본어). 칸 최소 240px 자동 배열, 560px 이하 1열. 테두리 `--al-line`, 호버 `--al-surface` + 테두리 `--al-ink`. 인쇄 시 숨김 |
| 발매 버전 비교 | `details.versions` | 접힌 상태가 기본. 표는 `.data-table.stack`(좁은 화면에서 항목명 붙은 세로 배열). 아래에 「음원을 직접 들어 비교하지 않았다」 |
| 디스크·보너스 구분 | `.disc-title` · `.tracklist--bonus` | 디스크 제목 + 해당 음반 링크. 보너스 목록은 위 테두리 점선 |
| 간단 곡 항목 | `.song--compact` · `.song-link` | 가사·해설이 다른 곳(home)에 있는 곡: 번호·제목 크기를 줄이고 「가사·곡 해설 →」 링크 |
| 원문 전용 표시 | `.lyr-miss` | 가사 카드 머리의 「발음·번역 자료 없는 줄 N」(`--warn-ink`). 없는 발음·번역 칸은 만들지 않음 |
| 가사 버전 비교(v5.6.1) | `section.lyr-compare` | 제목 + 줄 수 요약, 초기판·정식판 링크 두 줄(`.lc-links`, 현재 항목은 「이 항목」), 위치·바뀐 점 요약표(`.data-table.stack`), 공통점 한 줄, 해석 단서. 연구본만 `.lc-research`(원문 대조 표 · 비교 문서 해석, 점선 구분, 인쇄 시 숨김). 곡 항목 끝(버전 비교 다음, 관련 싱글 앞) |

- 수록곡 목록에서 다른 페이지로 가는 곡은 시간 칸 대신 `→`(`.go`, `--al-ink`), 버전 표기는 `.ver`.
- 상세 상단 재킷은 비정규·싱글 모두 `is-contain`(비정사각 원본 보존). 재킷이 없는 음반(인디즈 『ヒバリのこころ』·RECYCLE)은 기존 대체 타일.
- 싱글 강조색: 디스코그래피 목록 바탕(`--bg`)에서도 4.6:1 이상이 되도록 `build.py`가 맞춘다(정규·비정규 작품은 변화 없음).
- 이전·다음: 같은 분류 안에서(정규 = 번호순, 그 밖 = 발매일순, 싱글 = 번호순). 스크립트가 없어도 빌드 때 넣은 링크가 동작.
- 곡 항목 순서(정규·비정규 공통): 번호 → 제목 → 곡 정보 → 공식 영상 → 가사 카드 → (home 링크) → 해설·제작 비화 → **버전 비교 → 가사 버전 비교 → 관련 싱글·수록 음반**.
''')


def structure():
    P = ST['pages']
    put('DISCOGRAPHY_STRUCTURE.md', f'''## 9. v5.6 — 전체 디스코그래피 (STEP 06A.1, 2026-12-05)

### 9.1 분류와 페이지
| 분류 | 작품 | 상세 페이지 | 표기(eyebrow) |
|---|---|---|---|
| Studio Albums | 18 | 18 | Studio Album N |
| Special Albums | 4 | 4 | Special Album N |
| CYCLE HIT | 5 | 5 | Single Collection · Box Set · Digital Playlist |
| EPs & Mini Albums | 3 | 3 | Mini Album · EP · Mini Album (Indies) |
| Other Releases | 1 | 1 | Best Album(레코드 회사 기획) |
| **Singles** | **48** | **48** | Nth Single |
| Reissues & Collections(비활성) | 1 | — | 데이터만 보존 |

상세 페이지 합계 {P['detail']}. 비정규 음반에는 「Studio Album」을 쓰지 않는다.

### 9.2 데이터 모델
| 층 | 파일 | 키 |
|---|---|---|
| Release | `data/spitz-discography.json`(목록·재킷·테마) + `data/releases/spitz/<id>.json`(디스크·곡순·판) | 작품 id |
| Edition | `releases[].editions[]`(품번·보너스) · `works[].editions[]`(재킷 전환) · `singles[].editions[]` | 판 label |
| Single | `data/singles/spitz.json` | `single-NN` |
| Song | `data/songs/spitz.json`(생성) + `spitz-overrides.json`(별칭·크레딧·버전·가사 판본) | 곡 ID |
| Track Appearance | `songs[].appearances[]` · `songs[].singles[]` | (작품, 앵커) |
| Recording / Mix | `appearances[].version` · `songs[].versions[]` | 버전 표기 |
| Lyrics / Translation Version | `data/lyrics/spitz/<file>.json`(연구용) `stanzas` · `alt.*` · `status: ref` | (파일, 앵커) |
| Artwork | `data/covers/spitz-covers.json` | 재킷 키 |
| Media | `data/videos/spitz.json` | (slug, 앵커) |

### 9.3 앵커
- 단일 디스크: `track-NN` · 여러 디스크(BOX): `dN-track-NN` · 초회반 보너스: `bonus-NN` · 싱글: `track-NN`.
- 정규 앨범 앵커는 그대로(곡 데이터는 읽기만).

### 9.4 home 규칙
곡의 가사·해설·영상은 home 한 곳에만 둔다. 우선순위 정규 > 스페셜 > EP·미니 > CYCLE HIT > 기타 > 싱글. BOX·플레이리스트·RECYCLE은 home 후보가 아니며, 『花鳥風月+』·인디즈·99ep은 후순위. 컴필레이션 페이지의 곡은 home으로 링크하고, 다른 판본(보너스 · 신곡)만 펼친다.
''')


def editorial():
    put('EDITORIAL_GUIDE.md', '''## 9. 비정규 음반·싱글 (v5.6)
- **분류 표기**: 비정규 음반에 「Studio Album」 금지. 공식 형태명(Special Album N · Single Collection · Box Set · Digital Playlist · Mini Album · EP · Best Album)을 쓴다.
- **곡 중복 금지**: 같은 곡의 가사·해설은 home 한 곳. 다른 음반은 링크(`가사·곡 해설 →`). 다른 녹음·다른 가사(데모·초기판·인디즈판·리믹스)만 그 음반에서 펼친다.
- **판 구분**: 초회반 보너스는 통상 곡 목록과 분리하고, 발매 사양 표에 그 판만 표시. BOX·리마스터 곡 수에 넣지 않는다.
- **버전 비교**: 공식 표기나 자료로 확인한 차이만. 표기가 없으면 같은 음원이라고 쓰지 않는다(보류). 청취 비교를 했다고 쓰지 않는다.
- **크레딧**: 다른 녹음(버전 표기가 있는 곡)에는 작사·작곡만 쓰고 「이 판의 편곡 표기는 확인하지 못함」. 커버 곡은 원곡자를 곡 정보에.
- **참고문헌**: 목록마다 열람 범위(페이지 열람 / 검색 결과 발췌만 / 사용자 프로젝트 자료)와 열람일. 발췌만 본 기사를 전문을 읽은 것처럼 쓰지 않는다.
- **인용**: 외부 기사·인터뷰 문장은 옮기지 않고 한국어로 요약(간접 인용). 직접 인용이 필요하면 짧게, 출처와 함께.
- **원문 전용 가사**: 발음·번역을 지어 쓰지 않는다. 카드에는 원문만, 머리에 「발음·번역 자료 없는 줄 N」.
- **가사 버전 비교(v5.6.1)**: 초기판·데모와 정식판의 가사 차이는 곡 항목의 「가사 버전 비교」에. 공개본은 가사 원문·번역 구절 없이 바뀐 위치와 성격만 자체 문장으로 요약(공개 권한 미확인), 원문 대조는 연구본에만. 해석은 편집자의 독해로 표시하고 멤버의 의도로 쓰지 않는다. 초기판·정식판·관련 싱글 세 곳에서 서로 링크.
- **싱글**: 공식 번호 기준 한 장 = 한 번호. 양A면·판은 하위 항목. 1~20번 품번은 「최초 발매(8cm CD) 품번과 같은지는 확인하지 못함」을 함께.
- **RECYCLE**: 레코드 회사 기획 베스트. 발매 동의 여부는 팬 사이트 서술로 단정하지 않는다.
''')


def state():
    p = DOC / 'PROJECT_STATE.md'
    s = p.read_text(encoding='utf-8')
    s = s.replace('- 현재 단계: **STEP 06A 완료 (v5.5).** 221곡 가사·발음·번역 줄 단위 교차 검토와 최종 판본, Spitz - Topic 공식 음원 109편 추가(공식 영상 161편·158곡), 224곡 곡별 크레딧 통일, 배포 안내서.',
                  '- 현재 단계: **STEP 06A.1 완료 (v5.6).** 비정규 음반 13종·싱글 48장 상세 페이지(상세 합계 79), 공통 곡 데이터(278곡), 고해상도 재킷 61장, 비정규 가사 53곡, 공식 MV 9편 추가 — 아래 「v5.6 요약」. (이전: STEP 06A v5.5 — 가사 교차 검토·Topic 음원·크레딧 통일)')
    s = s.replace('- 현재 단계: **STEP 06A 완료 (v5.5).**', '- 현재 단계: **STEP 06A.1 완료 (v5.6).** (이전 v5.5)') if 'STEP 06A.1 완료' not in s else s
    p.write_text(s, encoding='utf-8')
    L = ST['lyrics']
    put('PROJECT_STATE.md', f'''## v5.6 요약 (STEP 06A.1, 2026-12-05) — 이 절이 §1~§7보다 우선한다

| 항목 | 상태 |
|---|---|
| 상세 페이지 | **{ST['pages']['detail']}** = 정규 18 + 비정규 13 + 싱글 48 (HTML 전체 {ST['pages']['public']['html']}) |
| 디스코그래피 | 표시 음반 31 + 싱글 48, 모두 로컬 상세 연결. Singles 카테고리 활성 |
| 공통 곡 데이터 | 고유 곡 {ST['songs']['songs']} · 수록 항목 {ST['songs']['trackItems']} · 버전 비교 {ST['versions']['songs']}곡 |
| 가사(연구용) | 고유 가사 {L['uniqueLyricRecords']} · 공유 참조 {L['refs']} · 새 최종판 {L['newFinal']}곡(번역 미검토) · 초기판 {len(L['demoVersions'])}곡(v5.6.1, 가사 버전 비교 포함) · 원문판 {L['newSourceOnly']}곡(발음·번역 자료 필요) · 자료 없음 {L['songsMissingLyrics']}곡 |
| 공개용 가사 | 0곡(권한 미확인 — 변동 없음) |
| 재킷 | 고해상도 61장(원본 바이트) · 미제공 6종 |
| 공식 영상 | 유지 {ST['videos']['byAction'].get('keep', 0)}(v5.5 161 + MV 9) |
| 연구 문서 | `docs/research/v56/`(MASTER 9 · 보고서 13) |

**추가 결정(v5.6)**
- 비정규 음반에 「Studio Album」 금지, 공식 형태명 사용. 싱글은 Singles 탭에서만(통합 발매순 제외).
- 같은 곡의 가사·해설은 home 한 곳. 컴필레이션은 home 링크, 다른 판본만 펼침.
- 원문 전용 가사의 발음·번역은 지어 쓰지 않음(저작권) — 사용자 자료가 오면 `tools/lyrics_import56.py`로 반영.
- 재킷 원본은 자르기·확대·재압축 없이 `hd/`, 목록용만 WEBP 변환.

**추가 미해결(v5.6)**
| # | 항목 | 현재 처리 |
|---|---|---|
| 18 | 원문 전용 3곡(「ヘビーメロウ」·「歌ウサギ」·「1987→」) 발음·번역, 가사 없는 4곡 — 초기판 2곡은 v5.6.1에서 완료 | `research/v56/MISSING_LYRICS_CHECKLIST.md` |
| 19 | 새 가사 {L['newFinal']}곡 번역 줄 검토, 원음 확인 메모 pA {L['pronDecisions'].get('pA', 0)}건 | 미실시 — `NON_STUDIO_LYRICS_REVIEW_REPORT.md` |
| 20 | 『おるたな』 제목 유래, 인디즈 품번·곡순, 『オーロラ…』 최초 품번, 싱글 1~20 최초 품번, 「野生のチューリップ」 최초 발표, 「魚」 음원 동일 여부 | 미확인 — 페이지에 단정하지 않음 |
| 21 | 2017 리마스터판 재킷 2장 고해상도, 인디즈·RECYCLE·SHM-CD 재킷 | 미제공 |
| 22 | 비정규 음반 곡 Topic 음원·「歌ウサギ」「タイム・トラベル」 MV | 미조사 |
''', top=False)


def main(only=None):
    for f in (only or [mapping, changelog, design, structure, editorial, state]):
        f()


if __name__ == '__main__':
    main()
