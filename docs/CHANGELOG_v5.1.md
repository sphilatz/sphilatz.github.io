# CHANGELOG — v5 → v5.1

- 날짜: 2026-12-04 (STEP 03.1)
- 범위: v5 시범 사이트 위에서 마감 작업. **재설계 없음.** 기존 GitHub 저장소는 수정하지 않았다.
- 표기: [디자인] 화면·스타일 / [기능] 동작 / [콘텐츠] 문구·데이터 사실 / [구조] 데이터·도구·배포 / [수정] 결함 수정

---

## 1. 글꼴 통일 [디자인]

| 항목 | v5 | v5.1 |
|---|---|---|
| 한국어 | Noto Sans KR(웹폰트) → Apple SD → Malgun | **Malgun Gothic** → Apple SD Gothic Neo → Noto Sans KR → Noto Sans CJK KR |
| 일본어 | Noto Sans JP(웹폰트) → Hiragino → Yu Gothic → Meiryo | **Meiryo** → Hiragino Sans → Yu Gothic → Noto Sans JP → Noto Sans CJK JP |
| 영문·숫자 | 한국어 글꼴이 함께 그림 | **Verdana** → Geneva → DejaVu Sans → Arial (문장 속은 `"SPZ Latin"` 별칭) |
| 장문·인용 | Noto Serif KR(명조) | 고딕 — 세리프 전면 제거 |
| 웹폰트 | Google Fonts 3계열 5굵기 | **없음** (`<link>` 제거, 요청 0건, 글꼴 파일 0개) |
| 굵기 | 400·500·700 | 400·700만 (500 → 400) |
| 기울임 | 사용 안 함 | 영문 부제·작품명만 (`em`, `cite`, 영문 `.sub`) |
| 일본어 자간 | `palt` | 제거 (`letter-spacing: 0`) |
| 크기 | 3xl 36–60 / 2xl 30–46 / xl 24 / lg 19 / read 17.5 | 3xl 32–54 / 2xl 28–42 / xl 23 / lg 18 / read 17 (Verdana·맑은 고딕의 큰 글자 폭 보정) |
| 글꼴 교체 방법 | 여러 규칙에 흩어짐 | CSS "0. Font tokens" 블록 한 곳 (`--font-ko/ja/en`, `@font-face local()`) |

- [구조] 일본어 구간 자동 표시: `migrate_album.py`의 `mark_ja()`가 「」『』 인용, 용어집 `data/ja-terms.json`, 가나·한자 구간을 `<span lang="ja">`로 감싼다. 화면 생성기(`render_shell.py`)도 같은 함수를 쓴다. 중첩 span 자동 정리.
- [구조] v5.1 후반: 한자만 있는 구간(예: 木村豊, 渋谷公会堂, 투어 도시명)도 일본어로 표시하도록 확장 — 시험에서 한자 미표시 36건 발견 → 0건.

## 2. 디스코그래피 [기능·콘텐츠·구조]

- [콘텐츠] **ヒバリのこころ** (1990.03, 인디 미니 앨범) 등록 → EPs & Mini Albums. 관계 `partly-in → 花鳥風月`.
- [콘텐츠] **RECYCLE Greatest Hits of SPITZ** (1999.12.15, POCH-1900, 13곡) 등록 → 신설 **Other Releases**. CYCLE HIT에 넣지 않음.
- [구조] 카테고리 `other` 추가(order 5). 숨김 카테고리는 6~8로 밀림.
- [기능] **배열 선택**: 카테고리별 / 발매순 통합(연대 머리글). 정렬(최신순/오래된순)·보기(재킷/목록)와 조합, 선택 기억.
- [기능] **현황 표시**: 등록 작품 31 · 에디션 4 · 검색 가능한 수록곡 240곡(20개 작품). "현재 표시 N / M개 작품".
- [구조] 집계 함수 `stats()` 하나로 통일(`window.SPHILATZ_STATS`), 시험은 JSON에서 같은 정의로 재계산해 비교.
- [디자인] 재킷 없는 작품 대체 타일(`.cover.is-empty`): 강조면 + 제목 + "재킷 준비 중". 메인 카테고리 미리보기에서는 색 면만.
- [구조] `titleKoStatus`(legacy/confirmed/review/none) 도입. 신규 작품 한국어 제목 5건은 `titleKoCandidate`로 옮기고 **화면에서 숨김**. 영문 제목은 음역하지 않음.
- [구조] `themeSource`(legacy 18/auto 10/manual 4) + `themeNote`. 色色衣·オーロラ… 자동 추출색을 육안 검토 후 수정.
- [구조] `officialList`, `datePrecision`, `sources`, `trackCountStatus` 필드 추가.
- [콘텐츠] CYCLE HIT PLAYLIST 곡 수 51 기록.

## 3. 공개/연구 분리 [구조]

- 신규 `tools/release.py --target public|research`: 공개용은 제작 노트 초안·`data/notes`·`docs`·`_private`·연구 도구를 넣지 않고, `allowPrivate:false` 설정을 생성. 생성 후 검사 자동 실행.
- 신규 `tools/verify_public.py`: 폴더 검사 + `--git`으로 추적 파일·`git grep`·전체 이력(경로와 내용) 검사. **보고만 하고 아무것도 지우지 않음.**
- [기능] `sphilatz.js`의 `?private` 가사 로더가 `allowPrivate`가 참일 때만 동작. 공개용 빌드에 가사 파일을 넣어도 요청 자체를 하지 않음(시험 확인).
- `migrate_album.py --no-notes`(공개용) 옵션.
- `_private/README.md`, `README.md` 문구: `.gitignore`는 보호 수단이 아님을 명시.

## 4. 기타

- [디자인] 테마 토큰 `--al-fill` 추가 — 강조면 위 글자 대비 4.5:1 보장(ヒバリのこころ 4.32 → 4.63). `build.py`의 대비 검사 대상에 포함.
- [디자인] 320px: 워드마크·내비 줄바꿈 금지, 374px 이하 간격 축소.
- [기능] `404.html` 추가(사이트 디자인, 루트 절대경로).
- [구조] 신규 `tools/cover_report.py` → `docs/COVER_ASSET_CHECKLIST.md` 자동 생성(실제 픽셀 크기 기준).
- [구조] `check_site.py`: 일본어 표시용 span을 지운 뒤 문장 보존 비교, 루트 절대경로 링크 처리.
- [구조] `test_site.py`: 320px, 웹폰트·세리프, 언어별 글꼴, 굵기 비율, 한자 lang, 넓은 글꼴 가정, 줄바꿈, CDP 실제 글꼴, 집계 일치, 발매순 통합, RECYCLE 위치, 대체 타일, 미확정 제목 비표시 시험 추가.

## 5. 결함 수정 [수정]

| 결함 | 원인 | 수정 |
|---|---|---|
| 메인 아티스트 목록이 비어 있음 (v5.1 작업 중 발생) | `artists.js`가 `sphilatz.js`보다 늦게 실행 | `render_shell.head()`가 데이터 스크립트를 앞에 넣도록 |
| 320px에서 "SPHILAT/Z", "スピッ/ツ" 줄바꿈 | 좁은 폭 + 줄바꿈 허용 | nowrap + 374px 이하 간격 축소, 시험 추가 |
| 재킷 없는 타일 글자가 메인 미리보기에서 넘침 | 70px 타일에 제목 표시 | 미리보기에서는 제목 숨김 |
| 대체 타일 글자가 일본어 글꼴을 쓰지 않음 | `font:` 단축 속성이 `:lang(ja)`을 덮음 | 크기·굵기만 지정 |
| 대체 타일 글자 대비 4.32 | 중간 명도 강조색 | `--al-fill` |
| 대체 타일 "재킷 준비 중" 글자가 흐림 | `opacity:.8`로 대비 저하 | 투명도 제거 |
| 콘텐츠 보존 검사 오탐(26·9·22건) | span 삽입으로 문장이 쪼개져 비교 | 비교 전 span 제거 → 0건 |

## 6. 바뀌지 않은 것

URL·앵커 ID, 기존 본문 문장(3개 페이지 누락 0), 공식 MV 수, 정보 표 정렬, Studio Album 표기, 곡 항목 순서, 출처 위치, 목차·이전/다음, 5·6집 30주년 전환, 테마 저장 키, 기존 `assets/site.css`·`site.js`·`assets/covers/NN.jpg`, 정규 앨범 한국어 제목(legacy).
