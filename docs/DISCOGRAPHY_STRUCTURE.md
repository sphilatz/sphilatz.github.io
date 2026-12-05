# SPHILATZ — 디스코그래피 분류 및 확장 체계 (v5.1 작성 · v5.3 갱신)

- 확정일: 2026-12-04 (STEP 03.1)
- 원본 데이터: `data/spitz-discography.json` → `python3 tools/build.py` → `assets/data/spitz-discography.js`
- v5 → v5.1: 「ヒバリのこころ」·「RECYCLE Greatest Hits of SPITZ」 등록, **Other Releases** 카테고리 신설, 카테고리별/발매순 통합 보기, 집계 정의 통일, 한국어 제목 검수 상태 도입

---

## 1. 숫자 정의 (화면·문서·시험이 같은 값을 쓴다)

모든 숫자는 JS의 `stats()` 한 함수(화면)와 같은 정의로 `tools/test_site.py`가 JSON에서 다시 계산해 비교한다.

| 이름 | 정의 | 현재 값 | 화면 위치 |
|---|---|---|---|
| **등록 작품** | 표시 중인 카테고리(`enabled: true`)에 속한 작품 수 | **31** | 디스코그래피 상단 현황, All 칩 |
| **현재 표시** | 지금 선택한 카테고리·검색어에 맞는 작품 수 / 그 범위의 전체 수 | 31 / 31 (초기) | 목록 위 "현재 표시 N / M개 작품" |
| **에디션** | 등록 작품에 딸린 에디션(기념반·리마스터) 수. 작품 수에 더하지 않는다 | **4** | 현황 |
| **검색 가능한 수록곡** | 등록 작품의 `tracks` 배열 길이 합계(작품 간 중복 곡도 각각 셈) | **240곡** | 현황 |
| 수록곡 데이터가 있는 작품 | `tracks`가 비어 있지 않은 등록 작품 수 | **20** | 현황 괄호 |
| 보관(숨김) 작품 | 숨김 카테고리에 있는 작품 수 | 1 (SHM-CD 컬렉션) | 화면에 표시하지 않음 |

카테고리별 등록 작품: Studio Albums **18** · Special Albums **4** · CYCLE HIT **5** · EPs & Mini Albums **3** · Other Releases **1** (합계 31).

수록곡 240곡 = 정규 18장 224곡 + 99ep 3곡 + RECYCLE 13곡. 스페셜·CYCLE HIT·인디 미니 앨범은 아직 곡 목록을 넣지 않았다(PLAYLIST는 `trackCount: 51`만 기록). 곡 목록을 넣으면 숫자가 자동으로 바뀐다.

## 2. 작품(Work) · 에디션(Edition) · 관계(Relation)

**별도 제목으로 독립 발매되고 수록 구성이 다르면 작품, 같은 제목의 재발매·기념판이면 에디션.**

| 사례 | 처리 |
|---|---|
| 空の飛び方 / ハチミツ 30th Anniversary Edition | 5·6집의 에디션 (정규 앨범과 중복 분류하지 않음) |
| CYCLE HIT 1991-1997 · 1997-2005 의 2017 리마스터 | 2006년 원판의 에디션 |
| 花鳥風月+ (2021) | 별도 작품 + `expanded-from: 花鳥風月` |
| CYCLE HIT 1991-2017 BOX | 별도 작품 + `contains` |
| **ヒバリのこころ (1990, 인디)** | 별도 작품 + **`partly-in: 花鳥風月`** (1999년판에 2곡, 2021년 「花鳥風月+」에 전곡) |
| **RECYCLE Greatest Hits of SPITZ (1999)** | 별도 작품. 관계 없음 — CYCLE HIT 시리즈의 에디션이나 전신이 아님 |

관계 유형: `expanded-from`(확장판) · `contains`(묶음) · `partly-in`(일부 곡이 다른 작품에 재수록). 카드에는 "확장판 · 원본 『花鳥風月』", "수록곡 일부 → 『花鳥風月』 등" 같은 한 줄로 표시된다.

## 3. 카테고리

| order | id | 표시 이름 | 한국어 | 상태 | 등록 작품 |
|---|---|---|---|---|---|
| 1 | `studio` | Studio Albums | 정규 앨범 | 표시 | 18 |
| 2 | `special` | Special Albums | 스페셜 앨범 | 표시 | 4 |
| 3 | `cyclehit` | CYCLE HIT | 싱글 컬렉션 | 표시 (スピッツ 전용 `artistSpecific`) | 5 |
| 4 | `ep` | EPs & Mini Albums | EP·미니 앨범 | 표시 | 3 |
| 5 | **`other`** | **Other Releases** | **기타 발매** | **표시 (v5.1 신설)** | 1 |
| 6 | `singles` | Singles | 싱글 | 숨김 | 0 |
| 7 | `live-video` | Live & Video | 라이브·영상 | 숨김 | 0 |
| 8 | `collection` | Reissues & Collections | 재발매·컬렉션 | 숨김 | 1 |

### 3.1 신규 작품 배치 판단

**ヒバリのこころ → EPs & Mini Albums**
- 1990년 3월 인디 레이블 ミストラル(Mistral)에서 낸 메이저 데뷔 전 유일한 미니 앨범이며 초회 생산분만 유통되었다(pia·UtaTen 2021년 기사).
- 형태가 미니 앨범이므로 같은 성격의 「オーロラになれなかった人のために」「99ep」와 같은 칸에 둔다. 카드 유형은 `Mini Album (Indies)`로 구분한다.
- 공식 사이트 디스코그래피 목록에는 없다 → `officialList: false`.
- 같은 제목의 1991년 메이저 데뷔 싱글 「ヒバリのこころ」와 다른 작품이다(id `hibari-no-kokoro-indies`). 싱글 카테고리를 열면 별도로 등록한다.
- 날짜는 월까지만 알려져 있어 `date: "1990-03"`, `datePrecision: "month"`로 둔다(화면 표기 1990.03).

**RECYCLE Greatest Hits of SPITZ → Other Releases (신설)**
- 1999년 12월 15일 발매, 품번 POCH-1900, 싱글 13곡 수록 베스트 앨범(BOOKOFF·netoff 상품 정보, generasia).
- CYCLE HIT(2006~)는 공식적으로 '싱글 컬렉션' 시리즈이며 RECYCLE은 그 시리즈에 속하지 않는다 → **CYCLE HIT에 넣지 않는다**(시험 항목으로 고정).
- 스페셜 앨범(커플링·미수록곡 모음)과도 성격이 다르고, 공식 목록에 없으므로 기존 4개 분류 어디에도 맞지 않는다. 그래서 "공식 사이트 디스코그래피 목록에 없는 발매물"을 위한 **Other Releases**를 만들었다.
- Billboard JAPAN 상품 페이지는 제목을 "RECYCLE Greatest Hits of ZTIPS"로 표기한다. 실물 표기 차이인지 데이터 오기인지 확인하지 못했으므로 데이터 제목은 다수 자료의 표기를 따르고 `note`에 기록했다.
- 발매 경위(밴드 의사 등)에 관한 이야기는 근거를 확인하지 못해 싣지 않았다.

### 3.2 카테고리를 늘리거나 숨기는 법
- `enabled: false`는 칩·목록·메인·집계 어디에도 나오지 않는다. 데이터를 넣고 `true`로 바꾸면 자동으로 생긴다.
- 다른 아티스트는 `data/<artist>-discography.json`에 자기 카테고리를 둔다. CYCLE HIT 같은 고유 시리즈를 공통 분류로 강제하지 않는다.

## 4. 보기 방식 (v5.1)

| 조작 | 선택지 | 동작 |
|---|---|---|
| 카테고리 칩 | All · 5개 카테고리 | 칩 옆 숫자 = 등록 작품 수. 주소 해시(`#other`)로 바로 진입 |
| **배열** | **카테고리별** / **발매순 통합** | 카테고리별: 카테고리마다 제목·설명과 함께 묶음. 발매순 통합: 카테고리 구분 없이 하나의 목록, 1990s·2000s… 연대 머리글 |
| 정렬 | 최신순 / 오래된순 | 두 배열 모두에 적용 |
| 보기 | 재킷 / 목록 | 목록은 표(썸네일·제목·유형·발매일·곡 수), 발매순 통합에서는 연대 행 포함 |
| 검색 | 앨범명(일·한·영)·유형·연도·품번·에디션명·수록곡명 | 띄어쓰기·대소문자·「」 무시, 여러 단어는 모두 일치 |

배열·정렬·보기 선택은 브라우저(`localStorage`: `sphilatz-disco-arrange/sort/view`)에 기억한다. 저장이 막힌 환경에서는 기본값(카테고리별·최신순·재킷)으로 동작한다.

## 5. 한국어 제목 정책 (v5.1)

| `titleKoStatus` | 뜻 | 화면 | 현재 |
|---|---|---|---|
| `legacy` | 기존 사이트에 이미 쓰던 한국어 제목 | 표시 | 18 (정규 앨범) |
| `confirmed` | 운영자가 검수해 확정 | 표시 | 0 |
| `review` | 편집 번역 후보가 있으나 미확정. 후보는 `titleKoCandidate`에만 두고 **표시하지 않음** | 비표시 | 5 |
| `none` | 한국어 제목을 두지 않음(영문·고유 표기 그대로) | 비표시 | 9 |

- 영문 제목은 음역하지 않는다(예: `CYCLE HIT`, `99ep`, `RECYCLE …`는 `none`).
- **검토 목록**

| 작품 | 원제 | 상태 | 후보 / 기존 값 | 검토할 점 |
|---|---|---|---|---|
| 花鳥風月 | 花鳥風月 | review | 화조풍월 | 사자성어 독음 표기로 둘지 |
| 色色衣 | 色色衣 | review | 이로이로고로모 | 음역 vs 의미 번역 |
| おるたな | おるたな | review | 오루타나 | 'alternative'의 줄임 — 음역 유지 여부 |
| 花鳥風月+ | 花鳥風月+ | review | 화조풍월 플러스 | 花鳥風月 결정에 따름 |
| オーロラになれなかった人のために | 〃 | review | 오로라가 되지 못한 사람을 위해 | 번역 문장 확정 |
| kettle | kettle | legacy | 케틀 | **영문 음역 금지 규칙과 충돌** — 유지할지 결정 필요 |
| Crispy! | Crispy! | legacy | 크리스피! | 같은 이유로 결정 필요 |
| ハヤブサ / スーベニア / さざなみCD / とげまる | | legacy | 하야부사 / 수베니어 / 사자나미 CD / 토게마루 | 일본어 음역 — 기존 표기 유지(변경 없음), 참고로만 기록 |

기존 표기(`legacy`)는 콘텐츠이므로 이번 단계에서 바꾸지 않았다.

## 6. 데이터 스키마 (요약)

```jsonc
{
  "id": "recycle-greatest-hits",      // URL 슬러그. 바꾸지 않는다
  "category": "other", "seq": 1, "type": "Best Album",
  "title": "RECYCLE Greatest Hits of SPITZ",
  "titleKo": null, "titleKoStatus": "none", "titleKoCandidate": null,
  "date": "1999-12-15", "datePrecision": "day",      // "month"면 YYYY-MM
  "cover": null,                                      // 없으면 대체 타일
  "coverFit": "contain",                              // 비정사각 실물만
  "theme": {"accent": "#5C6670", "soft": "#E2E5E8"}, "themeSource": "manual", "themeNote": "…",
  "page": null, "pageStatus": null,                   // v5 | legacy | null
  "catalog": "POCH-1900", "label": "Polydor",
  "tracks": ["君が思い出になる前に", "…"], "trackCount": 13,
  "editions": [], "relations": [], "officialList": false, "note": "…"
}
```

### 새 음반 추가 절차
1. 재킷을 `assets/covers/<artist>/<id>.jpg`(정사각, 원본 1200px 권장)로 저장. 없으면 `cover: null`
2. `works`에 항목 추가 — `titleKoStatus`는 `review` 또는 `none`으로 시작
3. `python3 tools/build.py` (대비 4.5:1 미만이면 중단)
4. `python3 tools/cover_report.py --legacy <기존 저장소>`로 재킷 점검표 갱신
5. `python3 tools/test_site.py` — 칩·현황 숫자는 데이터에서 자동 계산되므로 시험 코드를 고칠 필요 없음

## 7. 사실 확인 기록

| 항목 | 근거 | 상태 |
|---|---|---|
| 비정규 음반 15종 제목·발매일·유형 | 공식 사이트 목록 스크린샷(사용자 제공) | 확인 |
| BOX 구성, CYCLE HIT = 싱글 컬렉션 | Tower Records·UtaTen 2017 | 확인 |
| 花鳥風月+ = 1999년판 + 『ヒバリのこころ』 수록곡 추가 | Billboard JAPAN, pia·UtaTen 2021 | 확인 |
| ヒバリのこころ: 1990년 3월, ミストラル, 초회 생산분만 유통, 花鳥風月에 2곡 → 花鳥風月+에 전곡 | pia·UtaTen 2021 | 확인 |
| ヒバリのこころ 수록곡 수 6곡 | 이전 단계 조사 기록 | 곡 목록 미입력 — 재확인 권장 |
| RECYCLE: 1999.12.15, POCH-1900, 13곡 | BOOKOFF·netoff 상품 정보, generasia(곡 목록 11곡으로 누락 있음) | 확인 |
| RECYCLE 제목 표기 "ZTIPS" 변형 | Billboard JAPAN 상품 페이지 | **미확인** — 실물 확인 필요 |
| CYCLE HIT PLAYLIST 2025→1991: 51곡 | Oricon 2026.03 | 확인 |
| 신규 작품 한국어 제목 | 편집 번역 후보 | 검수 필요(§5) |
| 신규 작품 재킷 | 공식 화면 캡처(약 230px), 2작품은 없음 | 교체 필요 — `COVER_ASSET_CHECKLIST.md` |

## 8. 상세 페이지 연결 상태 (v5.3, 2026-12-05)

| 구분 | 작품 수 | `pageStatus` | 상세 페이지 |
|---|---|---|---|
| Studio Albums | 18 | 전부 `v5` | `spitz/albums/<id>/index.html` — 로컬 v5 페이지 |
| Special Albums · CYCLE HIT · EPs & Mini Albums · Other Releases | 13 | `null` | 아직 없음(카드에 링크 없음, 기존 준비 상태 유지) |
| 숨김(Reissues & Collections) | 1 | `null` | — |

- 카드·발매순 목록·검색 결과·이전/다음·이어지는 이야기·자바스크립트 없는 목록(noscript)이 모두 같은 규칙을 쓴다: `pageStatus: "v5"`이면 상대 경로, 아니면 `site-config.js`의 `legacyBase`(배포 시 `''`).
- 정규 앨범 상세 상단은 `coverLarge`(590~800px), 카드·목록은 `cover`(480px).
- 카테고리별·발매순 통합·검색·정렬·재킷/목록 보기·에디션 전환은 변경 없음.

### 공통 데이터 (v5.3 신설)
| 파일 | 내용 |
|---|---|
| `data/artists.json` | 아티스트 이름(일·영·한), 한국어 표기 확정 여부, **공식 YouTube 채널 ID**, 제외 채널. `build.py`가 `assets/data/artists.js` 생성(공개용 필드만) |
| `data/videos/<artist>.json` | 곡별 영상 검수 기록(채널·채널 ID·유형·처리·근거). 공개 패키지에는 유지 영상만 |
| `data/content/<slug>.json` | 음반 해설(앨범 소개 보강·제작 이야기·곡별 제작 비화·추가 섹션·참고 자료·보류 항목) — 8개 음반 |
| `data/series/<id>.json` | 음반 간 연결(단계·소속 음반) — `producers`(18장), `jacket-first`(16~18) |
| `data/legacy-text-rules.json` | 기존 문구의 공개용 정리 규칙 |

<!-- v5.6 -->
## 9. v5.6 — 전체 디스코그래피 (STEP 06A.1, 2026-12-05)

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

상세 페이지 합계 79. 비정규 음반에는 「Studio Album」을 쓰지 않는다.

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
<!-- v5.6 --> end

<!-- v6.0 --> start
## 10. 라이브·영상 데이터 (v6.0)
원본 `data/live/<artist>.json` 한 곳. build.py가 `live_render.works()`로 `live-video` 카테고리 작품을 만든다(싱글과 같은 방식, ID 충돌 시 빌드 중단).
- **subtypes**: live(Live Videos) · live-comp(Live Compilations) · mv(Music Video Collections) · film(Concert Films) · fc(Fan Club Exclusives)
- **concerts[]** (Concert): id `c<날짜>-<회장>` · date(일 단위, 모르면 월 또는 null) · venue · event/tour · kind(concert·rehearsal·session·fanclub·unknown) · basis(대표 근거: official·operator·external) · evidence[](복수 근거) · officialAnnounced · operatorVerified · recordingType(ゲネプロ 등) · place · setlist{status: full-confirmed·video-contents·program, count, note} · sources
- **performances[]** (Live Performance): id `<공연>--<곡 ID>` · concert · song(곡 ID 또는 null) · appearsIn[{video, disc, no, via?}] — `via`는 같은 작품의 CD가 영상 디스크의 같은 녹음을 다시 싣는다는 뜻(새 녹음을 만들지 않음)
- **videos[]** (Video Release): slug · officialNo[] · title/fullTitle · subtype · date(첫 패키지 발매일, 없으면 null + dateNote/sortDate) · editions[](id·label·date·formats·catalog·content·note·fc) · discs[](Disc: id·label·kind(video·bonus-video·cd·film)·editions·runtime·sameAs·items[]) · screenings[](theatrical·online·youtube·broadcast + date/until) · media[](트레일러 등 Official Media 상태) · related[] · overview[[문장, 출처]] · holds[](연구본만) · sources[] · cover/coverLarge/theme
- **items[]** (Track Appearance): no · label · title · kind(song·mv·mc·offshot·spot·making) · song · version · concert · perf · encore · officialVideo · note
  - v6.0.1: discTrack(실제 CD 트랙 번호) · seq(전체 연속 번호) · bonus(특전 음원) · titleNote(표기 차이 설명). `no`는 내부 번호(앵커 기준)로 유지. CD 디스크: discCount · discNumbersKnown · numberNote
  - 영상 작품·판: dateBasis(operator면 운영자 검증 발매일)
- 곡·가사 ID는 `data/songs`·`data/lyrics`와 공유한다. 투어(Tour)는 공연의 `tour` 문자열로 둔다 — 투어 단위 페이지가 필요해지면 concerts의 tour 값으로 묶어 만든다(다른 아티스트도 같은 구조).
- 공개본은 holds를 뺀 사본. 재킷은 `data/covers`의 `target.type=video`.
<!-- v6.0 --> end

<!-- v6.0.2 --> start
## 11. LIVE CD (v6.0.2)
- `videos[].cds[]`: `id`(cd1…) · `mediaType` CD · `mediaNo` · `label`(LIVE CD n / CD) · `editions` · `numbering`(confirmed/order-only) · `numberNote` · `trackCount`(미확정이면 null + `trackCountNote`) · `songCount` · `seCount` · `bonusCount` · `runtime` · `runtimeNote` · `evidence{contents,numbers,runtime}` · `sources` · `note` · `tracks[]`.
- `tracks[]`: `id`(앵커) · `trackId` · `no` · `discTrack` · `order` · `label` · `kind`(song/se) · `title` · `song` · `version` · `concert` · `perf` · `ref`(영상 같은 녹음 앵커) · `seq` · `bonus` · `encore` · `legacy`(옛 앵커) · SE는 `independentTrack: null`·`note`.
- `videos[].cdSet`: `count` · `editions` · `editionLabel` · `note` · `trackTotal`/`trackTotalNote` · `songTotal` · `bonusTotal` · `seTotal` · `officialCount` · `runtimeNote` · `conflicts` · `digital` · `sources`.
- `editions[].discs[]`: `pos` · `printed` · `media` · `mediaNo` · `content`(영상 디스크 ID·CD ID, 범위 `v1:01-13`) + `discBasis`(official/operator/external/logical) · `discNote` · `discSources`.
- `videos[].discs[].splits[]`: `before`(이 번호부터) · `label` · `editions` · `evidence` · `sources` · `note`.
- `performances[].appearsIn[]`의 CD 위치: `{video, media: "CD", disc, no, track, via, viaNo}` — via가 있으면 영상 항목과 같은 녹음.
- 최상위 `evidenceCodes`: official 공식 자료 확인 · physical 실물 음반 자료 확인 · operator 운영자 검증 · cross 외부 자료 교차 확인 · single 단일 외부 자료 확인 · none 미확인.
<!-- v6.0.2 --> end

<!-- v6.0.3 --> start
## 12. LIVE CD 재생 시간·실물 근거 (v6.0.3)
- 트랙: `duration`(초 정수) · `durationText`(MM:SS) · `durationFix{input, note}`(구조화 입력을 스크린샷 값으로 정정한 경우) · `fileTitle`(소장 파일 표기가 다를 때) · SE `independentTrack`·`titleSource` · `legacyTrackIds`.
- CD: `numbering`(15장 모두 confirmed) · `verifiedEdition` · `durationTotal` · `runtime`(MM:SS) · `runtimeBasis` · `durationMain`·`durationBonus`·`durationSE` · `runtimeExternal`·`runtimeExternalSources`·`runtimeDiff`(초) · `evidence`(실물) · `externalEvidence`(외부 대조).
- `cdSet`: `verifiedEdition` · `durationTotal` · `runtime`(H:MM:SS) · 분류별 합계 · `resolved` · `runtimeExternal`(판매처 나열 표기).
- `evidenceCodes`: physical 정식 발매 실물 음반 확인 · rip 원본 CD 직접 추출 데이터 · booklet 공식 부클릿 확인 · operator 운영자 직접 검증 · official · cross · single · none. 공연 `evidence`에도 booklet.
<!-- v6.0.3 --> end
