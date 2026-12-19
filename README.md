# SPHILATZ MUSIC ARCHIVE

한국어로 기록하는 음악 아카이브 — https://sphilatz.github.io/

## Artists
- スピッツ (Spitz)
- Mr.Children — 구축 예정
- back number — 구축 예정
- あいみょん — 구축 예정

## 패키지 보는 법
압축을 풀고 `index.html`을 브라우저로 엽니다(서버 불필요).
- 메인 → `index.html`
- 스핏츠 디스코그래피 → `spitz/index.html`
- 정규 앨범 18장 → `spitz/albums/<음반>/index.html` (예: 18집 kettle → `spitz/albums/kettle/index.html`)
- 스페셜 앨범·CYCLE HIT·EP·미니 앨범·RECYCLE 13종 → `spitz/albums/<음반>/index.html` (예: `spitz/albums/kachofugetsu/index.html`)
- 싱글 48장 → `spitz/singles/single-NN/index.html` (예: 1st 「ヒバリのこころ」 → `spitz/singles/single-01/index.html`)
- 컴포넌트·글꼴 시험표(가사 카드 견본 포함) → `design/components.html`

곡별 가사 카드는 공개 권한이 확인된 곡만 표시합니다. 목록은 `data/lyrics-public.json`입니다.

## 글꼴
한국어 맑은 고딕 · 일본어 Meiryo · 영문/숫자 Verdana. 웹폰트를 내려받지 않고 기기에 설치된 글꼴을 씁니다.
설치되지 않은 기기(macOS·Linux·모바일)는 같은 계열의 고딕 글꼴로 대체됩니다. 글꼴 변경은 `assets/v5/sphilatz.css`의 "0. Font tokens"만 고칩니다.

## 구조
- `assets/v5/` 디자인 시스템(CSS·JS) · `assets/data/` 데이터 · `assets/covers/spitz/` 재킷
- `data/` 원본 JSON (수정 후 `python3 tools/build.py`)
  - `data/releases/spitz/` 비정규 음반 곡순·판 · `data/singles/spitz.json` 싱글 · `data/songs/spitz.json` 곡 데이터(`tools/songs_build.py`로 생성) · `data/covers/spitz-covers.json` 재킷 원본 목록(`tools/covers_build.py`)
  - 상세 페이지 생성: 정규 앨범 `tools/migrate_album.py`, 비정규 음반·싱글 `tools/release_render.py`
- `tools/` 생성·변환·검사 도구 (Python 표준 라이브러리. test_site.py는 Playwright, covers_build.py·cover_report.py는 Pillow 필요)

## 다중 아티스트 (v8.0)
- 아티스트 등록부 `data/artists.json` — `status: active`인 아티스트만 페이지를 만든다. 경로·이름공간 규칙은 `tools/artist_profile.py`.
- 새 아티스트는 `<artist>/` 아래에 페이지가 생기고, 테마 키는 `<artist>--<작품 ID>`, 해설·시리즈는 `data/content/<artist>/`·`data/series/<artist>/`.
  정규 앨범도 데이터(`data/releases/<artist>/<id>.json`)에서 만든다 — 옛 페이지 변환은 스핏츠 정규 앨범 18장 전용.
- 스핏츠는 호환 모드(`site.layout: legacy-v6`)로 v6.0.4와 같은 주소·마크업을 유지한다.
- 시험: `python3 tools/test_site.py` = 공통 시험(`test_common.py`) + 아티스트별 시험(`test_artist_<id>.py`).

## 공개 배포 전 확인
```
python3 tools/release.py --legacy <기존 저장소> --target public --out dist/public   # 공개용 파일만 생성 + 자동 검사
python3 tools/check_site.py <기존 저장소>                                         # 기존 콘텐츠·링크·앵커 보존 대조
python3 tools/verify_public.py <배포 저장소> --git                                 # 추적 파일·Git 이력까지 검사(보고만)
```

독립적인 개인 음악 아카이브이며 아티스트 및 소속사와 공식적인 관계가 없습니다.
