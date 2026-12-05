# SPHILATZ MUSIC ARCHIVE — Design System v5.1 "Sleeve" (v5.5까지 갱신)

- 확정일: 2026-12-04 (STEP 03.1)
- 기준: C안 Sleeve(색감·재킷·음반 테마·메인) + A안 Liner Notes(장문 편집) + B안 Catalogue(정보 구조·검색·표)
- v5 → v5.1 변경: **언어별 글꼴 통일**(명조·웹폰트 제거), 굵기 4종으로 제한, 강조면 대비 토큰 추가, 320px 대응
- 구현 파일: `assets/v5/sphilatz.css`, `assets/v5/themes.css`(자동 생성), `assets/v5/sphilatz.js`
- 살아 있는 견본: `design/components.html` (글꼴 시험표 포함)

---

## 1. 원칙

| 원칙 | 적용 |
|---|---|
| 재킷이 색을 정한다 (C) | 음반 페이지의 배경·강조·선 색은 그 음반의 테마 토큰에서 나온다. 사이트 공통 색은 회색조 + 짙은 자두색 1개. |
| 글은 조용하게 (A) | 장문(제작 노트·곡 해설)은 한 줄 최대 700px, 17px / 줄간격 1.85. 카드 상자에 가두지 않는다. 서체 대비 대신 크기·간격·여백으로 위계를 만든다. |
| 정보는 표로 (B) | 사양·투어·트랙은 의미 구조를 갖춘 표. 숫자는 고정폭, 모바일에서는 행을 "라벨: 값"으로 쌓는다. |
| 절제 | 제목 최대 54px, 굵게는 제목·이름·현재 상태에만. 움직임은 재킷 4px 떠오름 하나. `prefers-reduced-motion`에서 모두 끔. |
| 대비 보장 | 음반 색을 글자에 쓸 때는 `--al-ink`, 면에 글자를 얹을 때는 `--al-fill`(둘 다 4.5:1 이상 자동 보정). 원색 `--al`은 광원·그라데이션에만. |

## 2. 타이포그래피

### 2.1 글꼴 (v5.1 확정 — 사용자 지정)

| 언어 | 기본 글꼴 | 대체(설치되지 않은 환경) | 지정 방법 |
|---|---|---|---|
| 한국어 | **Malgun Gothic (맑은 고딕)** | Apple SD Gothic Neo → Noto Sans KR → Noto Sans CJK KR → sans-serif | 사이트 기본 `--font-ko` (`<html lang="ko">`) |
| 일본어 | **Meiryo (メイリオ)** | Hiragino Sans → Hiragino Kaku Gothic ProN → Yu Gothic → Noto Sans JP → Noto Sans CJK JP | `lang="ja"` + `:lang(ja)` → `--font-ja` |
| 영문·숫자 | **Verdana** | Geneva → DejaVu Sans → Arial | 별칭 `"SPZ Latin"`(문장 속) + `lang="en"` → `--font-en` |

- **세리프(명조) 없음.** 모든 스택이 고딕 계열이며 끝도 `sans-serif`다.
- **웹폰트 없음.** Google Fonts 요청 0건, 저장소에 글꼴 파일 0개. 각 글꼴은 사용자 기기에 설치된 것만 쓰고 `local()`로 가리킨다(배포 권리 문제 없음).
- Noto Sans KR·JP는 대체 목록에만 있으며 기본 글꼴보다 앞에 오지 않는다.

**어떻게 한 문장 안에서 세 글꼴이 섞이는가**

```
"SPZ Latin" (@font-face, local Verdana…)  unicode-range: 영문·숫자·라틴 기호  — 공백(U+0020·U+00A0) 제외
"SPZ Kana"  (@font-face, local Meiryo…)   unicode-range: 히라가나·가타카나·반각 가나
--font-ko : "SPZ Latin", "SPZ Kana", "Malgun Gothic", …
--font-ja : "SPZ Latin", "Meiryo", …
--font-en : "Verdana", "Geneva", "DejaVu Sans", Arial, sans-serif
```

1. 한국어 문장 속 `2026`, `kettle`, `UPCH-2302`는 "SPZ Latin" 범위에 들어 Verdana로 그려진다.
2. 공백은 범위에서 뺐다. Verdana의 띄어쓰기 폭(약 0.35em)이 한글 어절 사이에 끼면 문장이 벌어져 보이기 때문에 공백은 맑은 고딕의 폭을 쓴다.
3. 가나는 lang 표시가 빠져도 "SPZ Kana"가 Meiryo로 잡는다.
4. **한자는 글자만으로 한국어·일본어를 구분할 수 없으므로 마크업으로 정한다.** 변환기(`tools/migrate_album.py`의 `mark_ja`)와 화면 생성기가 일본어 구간을 `<span lang="ja">`로 감싼다. 「」『』 인용, 용어집(`data/ja-terms.json`) 고유명사, 그 밖의 가나·한자 구간이 대상이다. 데이터에서 그리는 카드 제목은 JS의 `langAttr()`가 같은 규칙으로 lang을 붙인다.
5. 한국어 한자 표기가 꼭 필요한 문장이 생기면 그 부분에 `lang="ko"`를 직접 단다(현재 0건).

**글꼴을 바꾸는 방법:** `sphilatz.css` 맨 위의 "0. Font tokens" 블록(`@font-face`의 `local()` 목록과 `--font-ko/ja/en`)만 고친다. HTML·JS는 건드리지 않는다.

### 2.2 굵기·기울임

| 스타일 | 쓰는 곳 |
|---|---|
| Regular 400 | 본문, 표, 메타, 버튼, 칩, 곡 번호 |
| **Bold 700** | 페이지·섹션·소제목, 카드 제목, 워드마크, 인용구, 배지 |
| *Italic 400* | 영문 부제·작품명(`em`, `cite`, `.card .sub[lang="en"]`) |
| ***Bold Italic 700*** | 정의만 해 두고 현재 사용처 없음 |

- 500·600 등 중간 굵기는 쓰지 않는다(맑은 고딕·Meiryo·Verdana 모두 Regular/Bold 두 굵기만 갖고 있어 중간 값은 브라우저가 임의로 대체한다).
- 맑은 고딕·Meiryo에는 기울임꼴이 없어 한글·일본어를 기울이면 브라우저가 인공으로 비튼다. 기울임은 영문에만 쓴다.
- 굵은 글자 비율은 페이지 본문 글자의 30% 이하를 기준으로 시험한다(`test_site.py`, 현재 최대 약 20%대 — 시험 보고서 참조).

### 2.3 크기

| 토큰 | 값 | 용도 |
|---|---|---|
| `--fs-3xl` | clamp(32–54px) | 음반 제목, 메인 대표 음반 |
| `--fs-2xl` | clamp(28–42px) | 아티스트 제목 |
| `--fs-xl` | 23px | 섹션 제목 |
| `--fs-lg` | 18px | 소제목 |
| `--fs-read` | 17px / 1.85 | 장문 본문 (리드 문단은 clamp 17–19px / 1.8) |
| `--fs-body` | 16px / 1.7 | 일반 본문 |
| `--fs-md` / `--fs-sm` | 15 / 14px | 표, UI |
| `--fs-xs` | 13px | 메타·출처 (최소 크기) |

v5보다 제목 크기를 한 단계 낮췄다. Verdana·맑은 고딕은 같은 크기에서 Noto보다 글자 폭과 x-높이가 커서 같은 px이면 더 크게 보이기 때문이다.

### 2.4 혼용 규칙
- 한국어: `word-break: keep-all` (어절 단위 줄바꿈)
- 일본어: `word-break: normal; line-break: strict; letter-spacing: 0` (v5의 `palt` 비례 자간은 Meiryo에서 효과가 달라 제거)
- 제목: `overflow-wrap: anywhere` — 긴 영문 제목(예: `RECYCLE Greatest Hits of SPITZ`, `CYCLE HIT PLAYLIST 2025→1991`)이 좁은 화면에서 넘치지 않게
- 대문자 변환·넓은 자간 아이브로 금지. 날짜·시간·품번은 `tabular-nums`, 줄바꿈 금지
- 헤더 워드마크·내비게이션·칩은 `white-space: nowrap` (320px에서 "SPHILAT/Z" 끊김 수정)

## 3. 색

### 3.1 사이트 공통 토큰

| 토큰 | 라이트 | 다크 | 용도 |
|---|---|---|---|
| `--bg` | `#F6F4F7` | `#111013` | 음반 테마가 없는 페이지 배경 |
| `--surface` | `#FFFFFF` | `#1A181D` | 입력창·카드 바탕 |
| `--text` | `#1C1A1E` | `#F1EDF3` | 본문 |
| `--muted` | `#5E5863` | `#ABA3B0` | 보조 글자 |
| `--line` / `--line-strong` | `#E3DEE6` / `#C9C2CD` | `#2E2A32` / `#47404D` | 구분선 |
| `--brand` | `#3E3346` | `#E8E1EC` | 워드마크·포커스 |
| `--warn-bg` / `--warn-ink` | `#FFF0CF` / `#6B4500` | `#3A2C0F` / `#F5CF84` | 연구 초안·검증 필요 표시 |

### 3.2 음반 테마 토큰 (`[data-album="<id>"]`)

`data/<artist>-discography.json`의 `theme: {accent, soft, on?}`에서 `tools/build.py`가 계산한다.

| 토큰 | 계산 | 쓰임 |
|---|---|---|
| `--al` | 원본 accent | 히어로 광원, MV 바탕 그라데이션 |
| `--al-soft` | 원본 soft | 재킷 로딩 바탕 |
| `--al-bg` / `--al-surface` | 흰색·먹색과 soft/accent 혼합 | 페이지·카드 배경 |
| `--al-ink` | accent를 검정(라이트)·흰색(다크) 쪽으로 옮겨 배경 대비 4.6:1 이상이 되는 첫 색 | 강조 글자, 제목 |
| `--al-on` | 원본 on·흰색·먹색 중 accent 대비가 가장 큰 색 | 강조면 위 글자 |
| **`--al-fill`** (v5.1) | accent 그대로, 단 `--al-on` 대비 4.6:1 미만이면 반대쪽으로 보정 | 재킷 없는 작품의 대체 타일 바탕 |
| `--al-line` | bg와 accent 혼합 | 구분선 |

**테마 색의 출처 (`themeSource`)**

| 값 | 뜻 | 현재 수 |
|---|---|---|
| `legacy` | 기존 사이트 음반 페이지의 색을 그대로 계승 | 18 (정규 앨범) |
| `auto` | 재킷 이미지에서 자동 추출(주요 색 군집 → 채도·명도 기준 선택) | 10 |
| `manual` | 자동 추출을 눈으로 검토한 뒤 사람이 고친 색, 또는 재킷이 없어 직접 정한 색. `themeNote`에 사유 기록 | 4 (色色衣, オーロラ…, ヒバリのこころ, RECYCLE) |

- 수정 절차: JSON의 `theme`을 고치고 `themeSource: "manual"`, `themeNote`에 이유를 적은 뒤 `python3 tools/build.py`. 대비 4.5:1 미만이 하나라도 있으면 종료 코드 1로 멈춘다.
- 현재 32개 작품 측정 최저값: 강조 글자/배경 라이트 **4.64**, 다크 **4.60**, 본문/배경 라이트 13.58, 다크 9.52, 강조면 위 글자 **4.63**.

## 4. 간격·격자·모서리

- 간격: 4 · 8 · 12 · 16 · 24 · 32 · 48 · 72px (`--sp-1`~`--sp-8`)
- 콘텐츠 최대 폭 1200px, 장문 700px, 좌우 여백 clamp(16–40px)
- 모서리: 6(작은 재킷) · 10(재킷·입력) · 16(대표 재킷·카드) · pill(칩·버튼)
- 반응형 분기: 374 · 520 · 560 · 600 · 760 · 860 · 960px (내용 기준). 시험 폭: 320·360·390·768·1024·1280·1600px

## 5. 컴포넌트

| 컴포넌트 | 클래스 | 메모 |
|---|---|---|
| 헤더 | `.site-header .brand .site-nav .icon-btn` | 반투명 고정, 현재 위치 `aria-current="page"`. 560px↓ 부제·테마 글자 숨김, 374px↓ 간격 축소 |
| 음반 히어로 | `.album-hero .info-table` | 정보 표: 항목 열 가운데, 값 열 왼쪽 |
| 재킷 전환 | `[data-cover-switch] [data-cover-src]` | 오리지널 / 30th Anniversary 칩 (5·6집) |
| 섹션 목차 | `.toc` | 상단 고정, 현재 섹션 `aria-current="location"` |
| 장문 | `.prose .lead .side-notes .pullquote .voices .verify` | 인용구는 고딕 700 |
| 수록곡 | `.tracklist` | 작사·작곡·편곡이 있으면 제목 아래 `.credit` |
| 곡 섹션 | `.song` | 순서(v5.4): 번호·제목 → 곡 정보(메타·`.song-credit`) → 공식 영상 → 가사 카드 → 해설 → 제작 비화 → 참조 번호 |
| 공식 영상 | `.mv-item > .mv[data-yt] + .mv-info`, 복수면 `.mv-group` | 클릭 시 로드, JS 없으면 YouTube 링크. 유형별 표기·정보 줄(v5.4) |
| 가사 카드 | `section.lyrics[data-lyrics-card]` | 원문·발음·번역 묶음, 표시 항목 토글·접기(v5.4). 공개 빌드는 권한 확인 곡만 |
| 이전·다음 | `.pager` | 데이터로 계산, 재킷 없는 작품은 대체 타일 |
| **디스코그래피 현황** (v5.1) | `.disco-stats` | 등록 작품 · 에디션 · 검색 가능한 수록곡(작품 수) |
| 카테고리 칩 | `.chip-row .chip .count` | 숫자는 데이터에서 계산, 해시(#other)로 진입 |
| **배열·정렬·보기** (v5.1) | `.disco-bar .opts .seg` | 카테고리별 / 발매순 통합 · 최신순 / 오래된순 · 재킷 / 목록. 선택은 브라우저에 기억 |
| **연대 구분** (v5.1) | `.era`, `.list tr.era-row` | 발매순 통합 보기에서 1990s·2000s… |
| 음반 카드 | `.card` | 유형·제목·한국어 제목(확정분만)·발매일·관계·에디션 칩 |
| **재킷 없는 작품** (v5.1) | `.cover.is-empty` | `--al-fill` 바탕 + 제목 + "재킷 준비 중". 메인 카테고리 미리보기에서는 색 면만 |
| 메인 | `.feature .cats .shelf .artists` | 카테고리 5종, 아티스트 4팀 |
| 배지 | `.badge .badge--line .badge--draft` | 영상 유형(MV·Live·음원·Lyric·영상 — 곡마다 유형별 1개), 연구 초안(연구용 빌드에서만) |

## 6. 상호작용·접근성

- 키보드: 스킵 링크(첫 Tab), `:focus-visible` 2px 윤곽, 버튼 최소 높이 34–44px
- 상태 전달: 토글 `aria-pressed`, 목차 `aria-current="location"`, 결과 수 `aria-live="polite"`
- 언어: 일본어 구간 `lang="ja"`, 영문 부제 `lang="en"` → 화면낭독기 발음·글꼴 선택에 함께 쓰인다
- 테마: `<head>` 인라인 스크립트가 첫 페인트 전에 `data-theme` 결정(깜박임 없음), 저장 키 `sphilatz-theme`
- 이미지: `width/height` 지정, 목록 `loading="lazy"`, 재킷 없는 타일은 `role="img"` + "재킷 이미지 준비 중"

## 7. 사용 금지

세리프·명조 글꼴, 웹폰트 링크, 글꼴 파일 커밋, 500·600 굵기, 한글·일본어 기울임, 대문자·넓은 자간 아이브로, 54px 초과 제목, 장문을 카드 상자에 넣기, `--al`을 글자색이나 글자 바탕에 쓰기, 본문 중간 출처 URL, 자동 재생 영상, 재킷 위 글자 겹치기.

---

## v5.2 추가 — 장문 해설 컴포넌트 (STEP 05A, 2026-12-05)

v5.1의 토큰·글꼴·색 체계는 그대로 두고, 긴 음반 해설을 나누어 읽기 위한 요소만 더했다. 예시는 `design/components.html` 'v5.2 · 장문 해설 컴포넌트'.

| 요소 | 규칙 |
|---|---|
| 제작 이야기 `#story` | 섹션 머리 + 리드 + 차례(`.chapter-index`, 넓은 화면 2단) + 장(`section.chapter`, h3). 한 장에 한 주제, 문단 3~5문장 |
| 출처 줄 `.src-line` | 장·곡 블록 끝에 한 줄. 「출처 · [n] 짧은 이름」. 번호는 참고문헌 항목으로 연결 |
| 그림 `.story-figure` | 가로 그림은 본문 폭. 세로 그림(`--portrait`)은 넓은 화면에서 오른쪽 띄움(최대 260px), 600px 이하 가운데(최대 240px). 캡션에는 확인된 사실만 |
| 멤버들의 말 | 기존 `.voices` 재사용. '발언 요약 · 원문 인용 아님' 표기 |
| 곡별 제작 비화 `.song-story` | 기존 곡 해설 아래. 라벨 '제작 비화'. 자료가 적은 곡은 만들지 않음 |
| 이어지는 이야기 `.series-steps` | 여러 음반에 걸친 흐름. 단계 목록은 공유, 설명 문단은 음반별. 현재 음반은 `aria-current="true"` |
| 공개 보류 상자 `.hold-box` | 연구본 전용. 공개 빌드에서는 생성 자체를 하지 않는다(CSS로 숨기지 않음) |

굵은 글씨는 목록 항목의 이름(이벤트명 등)과 소제목에만 쓴다. 기울임은 쓰지 않았다.

---

## v5.3 추가·조정 (STEP 05B, 2026-12-05)

v5.2 디자인(Sleeve 색감·장문 편집·정보 구조, 맑은 고딕/Meiryo/Verdana, 음반별 테마, 라이트·다크)은 그대로다. 정규 앨범 18장 모두 같은 템플릿을 쓴다.

| 요소 | v5.3 규칙 |
|---|---|
| 참조 번호 `.fn-group .fn` | 장·곡 블록의 마지막 문단 끝에 `[n][m]` 위첨자 번호만 붙인다. 출처 이름은 하단 참고문헌에만 쓰고, 번호 위에 마우스를 올리면 짧은 이름이 보인다(`title`). v5.2의 블록별 출처 줄(`.src-line`)은 문단이 없는 블록에서만 쓴다 |
| 참고문헌 | 기존 목록(1~10집은 번호 앵커 `ref-N`을 새로 붙임) 뒤에 「음반 해설 참고 자료」(`#sources-more`)를 같은 번호 체계로 이어 붙인다. 내부 버전명은 쓰지 않는다 |
| 이어지는 이야기 `#connections` | 음반이 속한 시리즈를 모두 보여 준다(`.series` 블록). 시기 단위 단계(예: 공동 프로듀서)는 단계 안에 해당 음반 범위를 적고, 현재 음반의 단계만 강조한다 |
| 공식 영상 `.mv` | 유형별 표기(`data-type`: mv·audio·lyric·live → 공식 MV·공식 음원·공식 Lyric Video·공식 라이브 영상). 버튼 문구·`aria-label`·곡 머리글 메타·수록곡 목록 배지가 같은 표기를 쓴다. 기존 영상 캡션은 영상 바로 아래 `.mv-cap`으로 옮긴다 |
| 영상이 없는 곡 | 빈 플레이어·준비 중 문구·안내 상자를 만들지 않는다. 곡 제목 → (영상) → 가사 영역 → 해설 순서는 그대로 |
| 가사 영역 `.lyrics-slot` | (v5.4에서 폐지 → 가사 카드 `section.lyrics`) 자리는 유지하되 내용이 없으면 보이지 않는다(`:empty`) |
| 상세 상단 재킷 | 「상세 고해상도」 파일(590~800px, 원본 비율 유지)을 쓰고, 카드·목록은 480px 파일을 쓴다 |

### 편집 규칙(디자인과 함께 지키는 것)
- 아티스트 한국어 표기: **스핏츠**(일본어 スピッツ, 영어 Spitz). 외부 자료 제목·직접 인용·원본 파일명은 바꾸지 않는다.
- 공식 영상: 아티스트 공식 채널·공식 레이블 채널(채널 ID 기준)에서 직접 올린 영상만(v5.4). 자세한 기준은 `EDITORIAL_GUIDE.md` §5.

---

## v5.4 추가 — 가사 카드·복수 공식 영상 (STEP 05C, 2026-12-05)

디자인(Sleeve 색감·편집 구조·글꼴·음반별 테마·라이트/다크)은 바꾸지 않았다. 아래 두 공통 컴포넌트를 추가·확장했다. 다른 아티스트(Mr.Children·back number·あいみょん)도 같은 마크업·클래스·데이터 형식을 쓴다.

### 가사 카드 `section.lyrics[data-lyrics-card]` — `tools/lyrics_render.py`

```
section.lyrics#lyrics-track-NN  (aria-labelledby → h4)
├─ .lyrics-head            카드 머리: 음반 바탕(--al-bg)
│  ├─ h4.lyrics-title      "가사" + 안내(일본어 원문 · 한글 발음 · 한국어 번역) + 화면 낭독용 곡명(lang="ja")
│  └─ .lyrics-tools[hidden]  스크립트가 켜질 때만 보임
│     ├─ .seg.lyrics-layers  [원문][발음][번역] — aria-pressed, 마지막 하나는 aria-disabled
│     └─ button.lyrics-fold  접기/펼치기 — aria-expanded, aria-controls
└─ .lyrics-body            카드 몸: 음반 면(--al-surface)
   └─ .stanza (연)          연 사이 점선(--al-line)
      └─ p.ln (줄 묶음)
         ├─ span.o[lang=ja]  원문  17px/1.8  Meiryo 계열(--font-ja) · 본문색   (모바일 16px)
         ├─ span.r           발음  xs/1.6    맑은 고딕(--font-ko) · --muted
         └─ span.k           번역  md/1.7    맑은 고딕(--font-ko) · --al-ink
```

| 항목 | 규칙 |
|---|---|
| 크기 | 본문 읽기 폭(`--w-read`) 안. 테두리 `--al-line` 1px, 모서리 `--r-md`. 상자 안에 장문 해설을 넣지 않는다 |
| 글꼴 | 원문 Meiryo, 발음·번역 맑은 고딕. 라틴 문자·숫자는 기존 "SPZ Latin"(Verdana) 우선 규칙을 그대로 따른다 |
| 후리가나 | 데이터 `{漢字|かんじ}` → `<ruby>…<rp>(</rp><rt>…</rt><rp>)</rp></ruby>`, `rt` 0.5em · `--muted`. 자료에 없으면 넣지 않는다 |
| 줄바꿈 | 원문 `line-break:strict`, 발음·번역 `word-break:keep-all`, 모두 `overflow-wrap:anywhere` — 320px에서도 가로 넘침 없음 |
| 표시 항목 | `<html>`의 `lyr-hide-o / lyr-hide-r / lyr-hide-k` 클래스 하나로 **모든 카드·모든 페이지**에 적용. 저장: `localStorage['sphilatz-lyrics'] = {o,r,k}`. 머리글 인라인 스크립트가 첫 페인트 전에 적용(깜빡임 없음). 다른 탭과 `storage` 이벤트로 동기화 |
| 기본값 | 세 항목 모두 표시, 모든 카드 펼침. 저장값이 깨졌거나 모두 꺼져 있으면 원문을 표시 |
| 최소 한 항목 | 마지막으로 남은 항목 버튼은 `aria-disabled="true"`, 누르면 "최소 한 항목은 표시됩니다." 안내(aria-live) |
| 접기 | 카드마다 따로(저장하지 않음). 인쇄 시 접힌 카드도 펼침, 조작 버튼 숨김 |
| 스크립트 없음 | 조작 버튼은 `hidden` 그대로, 가사는 세 항목 모두 펼쳐진 상태 |
| 대비 | 원문·발음·번역·안내문·버튼 모두 음반 18장 × 라이트/다크에서 4.5:1 이상(시험 최저 4.51). 이를 위해 `tools/build.py`가 `--al-ink`를 음반 바탕(`--al-bg`)뿐 아니라 카드 면(`--al-surface`)에도 4.6:1 이상이 되게 계산한다(다크 테마 강조 글자색이 1~2% 밝아짐) |
| 공개 범위 | 카드 HTML은 빌드 때 만든다. 공개용 빌드는 `data/lyrics-public.json`에 있는 곡만 카드를 만들고, 나머지 곡은 카드 자체가 없다(숨김 처리 아님) |
| 견본 | `design/components.html`의 카드는 지어낸 견본 문장(후리가나 포함)이다. 실제 가사가 아니다 |

### 공식 영상(복수·유형별) — `tools/migrate_album.py`

```
.song-body
├─ .mv-group[aria-label="공식 영상 N편"]   ← 영상이 2개 이상일 때만
│  └─ .mv-item[data-type]  (MV → Live → 음원 → Lyric → 기타, 같은 유형은 order 순)
│     ├─ .mv[data-yt][data-type][data-label][data-play]   썸네일 → 클릭 시 iframe
│     ├─ p.mv-info   유형(굵게, --al-ink) · 공연명 · 공연일 · 공연장 · 버전 · 출처: 채널명   (확인된 값만)
│     └─ p.mv-cap    기존 페이지 캡션(유형 이름과 같은 글자는 생략)
└─ (영상이 하나면 .mv-item만, 없으면 영상 영역 없음)
```

- 정보 줄 구분점은 `.mv-info > span + span::before`(직계 자식만 — 일본어 표시용 안쪽 span에는 점이 붙지 않음).
- 수록곡 목록 `.badges`: 곡에 있는 영상 유형마다 배지 하나(MV · Live · 음원 · Lyric · 영상).
- 곡 머리글 메타: 영상 유형 이름을 ' / '로 나열(예: 공식 MV / 공식 라이브 영상).
- 작사·작곡 `.song-head .song-credit`: 메타 줄 아래, `--fs-xs` · `--muted`. (v5.5에서 형식 통일 — 아래 v5.5 절)

## v5.5 조정 — 곡 정보 줄·공식 음원·판본 속성 (STEP 06A, 2026-12-05)

**디자인 재설계 없음.** 색·글꼴·간격·격자·컴포넌트 구조·라이트/다크·반응형은 v5.4 그대로다. CSS·JS 파일은 바뀌지 않았다. 바뀐 것은 생성되는 마크업의 문구·속성 세 가지뿐이다.

### 곡 정보 줄(크레딧) `.song-head .song-credit` — `tools/migrate_album.py` · `data/credits/spitz.json`

| 항목 | 규칙 |
|---|---|
| 위치 | 곡 제목·메타 줄 아래 한 곳. 정규 앨범 224곡 모두 같은 자리(v5.4까지는 116곡만, 형식 9가지) |
| 형식 | `작사·작곡 {이름} · 편곡 {이름} & {이름}` — 작사와 작곡이 같으면 「작사·작곡」 하나, 다르면 `작사 {이름} · 작곡 {이름}`. 오케스트레이션 등 추가 역할은 같은 방식으로 뒤에 잇는다 |
| 이름 | 원어 표기 `<span lang="ja">`(Meiryo 계열로 표시). 여러 명은 ` & ` |
| 연주곡·스캣 | 작사 칸을 두지 않음(`작곡 … · 편곡 …`), 연주곡 표기는 곡 정보에 그대로 |
| 스타일 | 기존 그대로 `--fs-xs` · `--muted` · `margin-top:2px`. 새 클래스·토큰 없음 |
| 값이 없을 때 | 출처에 없는 역할은 쓰지 않는다(빈 칸·'미상' 표시 없음). 현재 224곡 모두 세 역할이 확인됨 |

### 공식 음원 정보 줄 — Spitz - Topic

```
.mv-item[data-type="audio"]
├─ .mv[data-yt][data-type="audio"][data-label="공식 음원"][data-play="공식 음원 재생"]
└─ p.mv-info  <span.mv-kind>공식 음원</span> · <span>앨범 수록판</span> · <span.mv-src>출처: Spitz - Topic</span>
```

- 기존 `.mv-item` 컴포넌트를 그대로 쓴다(썸네일 → 클릭 시 iframe, JS 없으면 YouTube 링크). 유형 순서는 `videoTypes.order`: MV 1 → 라이브 2 → 음원 3 → Lyric 4 → 기타 5.
- 수록곡 목록 배지 `음원`, 곡 머리글 메타 `공식 음원` — v5.4에 정의만 있던 유형을 실제로 사용.
- Topic 음원은 MV·라이브가 없는 곡에만 들어가므로 한 곡의 `.mv-group`이 길어지지 않는다(곡당 최대: MV + 라이브).

### 가사 카드 판본 속성

- `section.lyrics[data-lyrics-card][data-edition="final"]` — 카드가 어떤 판본을 표시하는지 기록(`final` / `site` / `txt`). 화면 표시·스타일에는 영향 없음(CSS·JS 선택자로 쓰지 않음). 페이지 원본만 보고도 어떤 판본인지 알 수 있게 하는 표시다. 카드 내용 자체는 `test_site.py`가 데이터의 기본 판본(`stanzas`)과 줄 단위로 대조한다.
- 공개용 빌드에는 카드가 없으므로 이 속성도 없다.

### 확인한 것
- 18장 × 라이트/다크 대비, 320~1600px 가로 넘침, 키보드 조작, 영상 유형 순서, 크레딧 224곡 표시 — `TEST_REPORT_v5.5.md`.

<!-- v5.6 -->
## v5.6 추가 — 비정규 음반·싱글 상세 (STEP 06A.1, 2026-12-05)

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
<!-- v5.6 --> end

<!-- v6.0 --> start
## v6.0 — 라이브·영상
- 영상 상세 페이지는 음반·싱글과 같은 껍데기(`release_render.page_shell`)를 쓴다: 히어로(재킷·기본 정보 표) → 목차 → 개요 → 판 구성(`data-table stack`) → 수록 내용 → 공연 정보 → 공개·상영과 공식 영상 → 관련 작품(미니 카드) → (연구본) 확인 필요 항목 → 참고문헌.
- 새 컴포넌트는 최소로: `.vdisc`(디스크 묶음·제목 줄에 종류 배지·수록 판·러닝타임), `.vlist`(번호 3.2em + 제목·작은 메타 줄, `:target` 강조), `.setlist-tools`(btn 2개 + 상태 문구 `role=status`), `.setlist-full`(접힌 전체 형식, 최대 420px 스크롤), `.concert-list`, `.rel-live`(곡 항목의 접기 블록 — 기존 `.versions` 모양).
- 수록 항목 표기: 앙코르 = `tag`(EN1·EC1), 비노래 항목 = `tag`(MC·오프샷·TV 광고·메이킹), 레지스트리 밖 제목 = `tag`(음반 미수록 제목). 공연 정보는 본편이 한 공연이면 머리에 한 번, 여러 공연이면 곡마다 작은 메타 줄.
- 재킷: 세로·가로 비율 그대로 contain(카드·미니 카드·히어로). 테마색은 재킷 대표색 자동 → build.py 대비 보정(밝은/어두운 테마 모두 4.5 이상).
- 날짜 표기: 화면은 `YYYY.MM.DD`, 세트리스트 복사·TXT는 `YYYY／MM／DD`(전각 슬래시). 발매일·공연일·극장 공개·온라인 상영·YouTube 공개·방송은 서로 다른 칸.
<!-- v6.0 --> end

<!-- v6.0.2 --> start
## v6.0.2 — LIVE CD 컴포넌트
- `.cd-tabs`(role=tablist, 스크립트가 켤 때만 보임) + `.cd-panel`(role=tabpanel): CD가 2장 이상일 때 탭, 1장이면 패널만. 스크립트가 없으면 모든 패널이 차례로 보인다. 방향키·Home·End로 탭 이동, 주소의 #앵커가 숨은 패널 안을 가리키면 그 탭을 연다.
- `.cd-meta`(수록 판·공연·트랙·재생 시간·근거 5줄), `.cd-warn`(번호 미확정·자료 충돌 — 왼쪽 강조선), `.vlist.cdlist`(영상 목록과 같은 줄 구조), `.tag--bonus`(Bonus Track).
- `.pkg-grid` / `.pkg`: 판별 디스크 구성 카드(DISC n — 매체 — 내용 링크). `.disc-where`: 영상 디스크의 판별 실물 위치. `.vsplit`: 영상 디스크 분할 자리(DVD 2 시작) — 번호는 그대로.
- `.rel-item` + `.rel-sub`: 곡 카드 아래 CD 위치 보조 링크(점선, 「CD」 표지). `.anchor-alias`: 옛 앵커(`#cd-26`, `#disc-cd`)를 새 위치 안에 남기는 빈 요소.
- 내보내기 버튼: `[data-copy-target]`·`[data-txt-target][data-txt-name]`이 가리키는 `<pre>` 글을 그대로 복사·저장(영상 목록·LIVE CD 전체·CD별). 인쇄 시 탭은 숨기고 모든 CD 패널을 보인다.
<!-- v6.0.2 --> end

<!-- v6.0.3 --> start
## v6.0.3 — LIVE CD 재생 시간
- `.cdlist li`: 3열 그리드(번호 · 곡 · 재생 시간). `.dur` = 고정폭 숫자(tabular-nums), 오른쪽 정렬, 줄바꿈 없음 — 모바일(≤560px)도 같은 3열, 글자만 작게.
- CD 탭·패널 머리 작은 글씨 「13 Tracks · 51:57」, 절 머리 배지 「2장 · 25 Tracks · 1:43:43」(1시간 이상은 H:MM:SS).
- `.cd-evidence`: 절 단위 근거 한 줄(굵은 「근거」 + 회색 본문). `li.is-se`: 입장 SE 줄은 곡명을 회색으로.
- 「재생 시간 포함 복사·TXT」 버튼은 LIVE CD 절 끝, 파일 이름용 목록 버튼과 분리.
<!-- v6.0.3 --> end
