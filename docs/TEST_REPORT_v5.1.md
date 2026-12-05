# TEST_REPORT — v5.1

- 실행일: 2026-12-04
- 환경: Linux 컨테이너, Google Chrome for Testing 158.0.8127.88 (headless), Playwright 1.63.0 (Python 3.13), `file://`로 직접 열기(서버 없음)
- 설치 글꼴: DejaVu Sans, Liberation, Noto Sans CJK(KR/JP 등). **Verdana·Malgun Gothic·Meiryo는 설치되어 있지 않음** (`fc-list` 검색 결과 0)
- 실행 명령: `tools/test_site.py`, `tools/check_site.py`, `tools/build.py`, `tools/verify_public.py`, `tools/release.py`

---

## 1. 결과 요약

| 대상 | 명령 | 결과 |
|---|---|---|
| 작업본 (v51) | `test_site.py` | **191건 · 통과 185 · 실패 0 · 건너뜀 1 · 기록 5** (건너뜀 = 가사 파일 없음) |
| 공개용 빌드 | `test_site.py` | 191건 · 통과 185 · 실패 0 · 건너뜀 1 · 기록 5 |
| 연구용 빌드 + 추출한 가사 | `test_site.py` | 192건 · 통과 187 · 실패 0 · 건너뜀 0 · 기록 5 (가사 13곡 렌더링·발음 토글 통과) |
| 링크·이미지·앵커 | `check_site.py` | 오류 0 (작업본·공개용) |
| 콘텐츠 보존 (기존 대비) | `check_site.py <기존 저장소>` | kettle·空の飛び方·ハチミツ 누락 문장 0 |
| 변환기 | `migrate_album.py` | 3개 페이지 앵커 누락 0, MV 수 일치(3·3·4), 가사 블록 제거 13·11·11 |
| 테마 대비 (32작품) | `build.py` | 전 항목 4.5:1 이상. 최저: 강조글자 라이트 4.64 / 다크 4.60, 본문 라이트 13.58 / 다크 9.52, 강조면 위 글자 4.63 |
| 공개용 배포 검사 | `verify_public.py dist/public` | **문제 0건** |
| 연구용을 공개 검사에 넣었을 때(대조 시험) | `verify_public.py dist/research` | 15건 검출 (초안 섹션, data/notes, docs 6개, _private, allowPrivate:true, 연구 안내 등) — 검사기가 실제로 잡아냄 |
| 공개용 + 가사 파일 강제 투입 + `?private` | 별도 스크립트 | 가사 0개, `_private` 요청 0건 (연구용은 13개·요청 1건) |
| 기존 저장소 | `verify_public.py <repo> --git` | 현재 파일 31건, 추적 파일 동일, 이력 19커밋 중 18개에 배너·가사 — **보고만** (PROJECT_STATE §5) |

## 2. 시험 항목 (test_site.py)

| 묶음 | 건수 | 내용 |
|---|---|---|
| 레이아웃 | 84 | 페이지 6 × 폭 7(**320**·360·390·768·1024·1280·1600) × 라이트/다크: 스크립트 오류 0, 가로 넘침 0, 테마 적용 |
| 웹폰트·세리프 | 6 | 페이지별 글꼴 파일·Google Fonts 요청 0, 계산된 `font-family`에 serif/명조 계열 0 |
| 언어별 글꼴 지정 | 6 | `lang=ja` 요소 → Meiryo가 스택에 있음, `lang=ko` → Malgun이 스택에 있음 (요소 단위 전수) |
| 한자 lang 표시 | 6 | 한자가 든 글자 중 `lang="ja"` 밖에 있는 것 0 (수정 전 36건) |
| 굵기 비율 | 6 | 본문 글자 중 700 비율 ≤ 30% — 메인 22%, 디스코그래피 18%, 컴포넌트 20%, 음반 5~9% |
| 넓은 글꼴 가정 | 12 | 320·360px에서 영문·칩·버튼에 자간 +0.06em을 강제한 뒤 넘침·잘림 0 |
| 줄바꿈 | 12 | 320·360px에서 워드마크·내비·칩·버튼이 두 줄이 되지 않음 (대조 시험: nowrap을 끄면 "SPHILATZ", "スピッツ" 검출) |
| 기능 | 54 | 아래 |
| 기록(CDP) | 5 | 실제로 쓰인 글꼴 (§3) |

**기능 시험 54건 (53 통과 · 1 건너뜀):** 테마 전환·페이지 간 유지 / 아티스트 4팀·2팀 비노출 / 개인 열람용 문구 없음 / 홈 선반 18장 / 카테고리 칩 이름·숫자 = 데이터 / `stats()` = JSON 재계산 / 현황 숫자 / "현재 표시 31 / 31" / 숨김 카테고리 비노출 / 카테고리별 필터 5종 / **RECYCLE이 CYCLE HIT에 없음** / Other Releases = RECYCLE / 해시 진입 / 대체 타일 2개 / **미확정 한국어 제목 비표시** / 발매순 통합: 섹션 1·연대 4개 이상·31개 / 날짜 내림차순 / 목록 행 31 / 배열 선택 기억 / 수록곡 검색 / 공백·대소문자 무시 검색 / 결과 없음 안내 / 정렬 / 목록 보기 / 카드 기념반 전환 / 링크 없는 카드 / kettle 카드 로컬 링크 / 앵커 track-01~13 / 기존 섹션 ID 6개 / 정보 표 정렬 / Studio Album 표기 / MV 3개·클릭 로드 / 공개본 가사 0 / 목차 현재 위치 / 외부 앵커 진입 위치 / 이전 음반 링크 / 다음 없음 / (비공개 가사 — 작업본·공개용은 건너뜀) / 5집·6집 30주년 전환 / 스킵 링크 / 카드 글자 대비 라이트 4.68·다크 4.83

## 3. 글꼴 — 검증한 것과 하지 못한 것

**이 환경에서 실제로 쓰인 글꼴** (Chrome DevTools Protocol `CSS.getPlatformFontsForNode`):

| 견본 | 실제 글꼴(글리프 수) | 해석 |
|---|---|---|
| 한국어 문장 | Noto Sans CJK KR 23, DejaVu Sans 1 | 맑은 고딕이 없어 대체 글꼴. 마침표 1개는 "SPZ Latin" 별칭 → Verdana 대신 DejaVu Sans |
| 일본어 | Noto Sans CJK JP 20, DejaVu Sans 2 | Meiryo가 없어 대체. 가운뎃점(·)은 라틴 별칭 |
| 영문·숫자 | DejaVu Sans 40, Noto Sans CJK KR 8 | 라틴 글자는 전부 DejaVu(=Verdana 자리). 8개는 공백 — 의도대로 한국어 글꼴 폭 |
| 혼합 문장 | KR 15 · DejaVu 21 | 세 갈래가 한 문장 안에서 분리됨 |
| 워드마크 | DejaVu Sans 20, KR 1 | |

→ **확인된 것:** 글꼴 선택 구조(언어별 스택, 라틴·가나 별칭, 공백 제외, lang 분기)가 의도대로 작동한다. 웹폰트·세리프가 섞이지 않는다.

→ **확인하지 못한 것 (검증했다고 주장하지 않음):**
- Windows에서 **맑은 고딕·Meiryo·Verdana가 실제로 그려진 화면** — 이 환경에 세 글꼴이 없다. DejaVu Sans는 Verdana와 같은 설계 계열(Bitstream Vera 기반)이라 글자 폭이 비슷하지만 같지 않다. 그래서 +0.06em 자간을 강제한 "넓은 글꼴 가정" 시험으로 여유를 확인했다.
- `local("Verdana Bold")` 등 굵기·기울임 이름이 Windows·macOS에서 실제로 맞물리는지 — 대체 경로(`font-family`의 일반 이름)가 있어 실패해도 표시는 되지만, 별칭 경로가 쓰이는지는 실기기에서 확인 필요.
- macOS(Verdana 설치·Meiryo 미설치 → Hiragino), iOS·Android(셋 다 미설치 → 시스템 고딕)의 실제 모습.
- 맑은 고딕·Meiryo의 인공 기울임 모양.

권장 확인: Windows 11 Chrome·Edge에서 `design/components.html`의 글꼴 시험표를 열고 DevTools → Elements → Computed → "Rendered Fonts"에서 세 글꼴 이름을 확인.

## 4. 이번에 발견하고 고친 문제

| # | 발견 경로 | 문제 | 조치 |
|---|---|---|---|
| 1 | 시험 실패 | 메인 아티스트 목록이 비어 있음 (스크립트 순서) | 생성기 수정, 시험 통과 |
| 2 | 화면 확인 | 320px 헤더 "SPHILAT/Z" 줄바꿈 | CSS 수정 + 줄바꿈 시험 추가(대조 시험으로 검출력 확인) |
| 3 | 화면 확인 | 메인 카테고리 미리보기의 대체 타일 글자 넘침 | 미리보기에서 제목 숨김 |
| 4 | 대비 보고서 | ヒバリのこころ 대체 타일 글자 대비 4.32 | `--al-fill` 토큰, 검사 대상에 포함 |
| 5 | 시험 기록 | 한자 36건이 `lang="ja"` 밖 (인명·지명·공연장) | `mark_ja` 확장 |
| 6 | 시험 추가 | 대체 타일 글자가 `:lang(ja)` 글꼴을 쓰지 않음 | `font` 단축 속성 제거 |
| 7 | 검사기 | 콘텐츠 보존 검사 오탐(span 삽입) | 비교 전 span 제거 |
| 8 | 검사기 | 404.html 루트 절대경로를 깨진 링크로 판정 | 루트 기준 해석 |
| 9 | 시험 | 배열 기억 시험이 1회 실패 (새 탭의 스크립트 실행 전에 읽음) | 상태가 반영될 때까지 대기하도록 시험 수정, 이후 4회 연속 통과. 코드 결함 아님(별도 8회 반복 재현 시험 모두 정상) |
| 10 | 화면 확인 | 대체 타일의 "재킷 준비 중"이 투명도 때문에 대비 저하 | 투명도 제거 |
| 11 | 기존 저장소 검사 | crispy 참고문헌에 "개인 열람용 가사 원문" 문장 | 콘텐츠라 수정하지 않고 기록 (PROJECT_STATE §6) |

## 5. 검증하지 못한 항목

- 위 §3의 실제 글꼴 렌더링 (Windows·macOS·모바일)
- iOS Safari·Android Chrome 실기기, 스크린리더 낭독
- GitHub Pages에 올린 상태(https)에서의 동작 — 모두 `file://`로 시험. 404.html은 서버에서만 동작하므로 화면 시험 대상에서 제외(링크 검사만)
- YouTube 실제 재생·썸네일 (이 환경에서 YouTube 이미지 차단 → 음반 색 그라데이션 대체 표시만 확인)
- 외부 링크(공식 사이트·자료 출처) 연결 상태
- RECYCLE 제목 표기 변형, ヒバリのこころ 곡 수 — 실물 미확인
- 재킷 이미지 사용 권리
- 나머지 15개 음반 페이지 변환 결과 (이번 범위 밖, 변환하지 않음)

## 6. 다시 실행하는 법

```
python3 tools/build.py                                   # 대비 4.5 미만이면 종료 코드 1
python3 tools/check_site.py <기존 저장소>
python3 tools/test_site.py --chrome <크롬 경로>           # pip install playwright
python3 tools/release.py --legacy <기존 저장소> --target public --out dist/public
python3 tools/verify_public.py <배포 저장소> --git
```
