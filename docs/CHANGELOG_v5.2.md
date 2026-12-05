# CHANGELOG — SPHILATZ v5.2 (STEP 05A · 2026-12-05)

v5.1 대비 변경 사항이다. **디자인 수정**과 **콘텐츠 수정**을 나누어 적는다. 기존 GitHub 저장소와 Git 이력은 수정하지 않았다(HEAD `1760364`, 작업 트리 변경 0).

## 1. 콘텐츠

### 새로 v5로 이전한 페이지
| 페이지 | 경로 | 기존 내용 | 추가 내용 |
|---|---|---|---|
| 16th 『見っけ』 | `spitz/albums/mikke/index.html` | 전부 보존(누락 0) | 앨범 소개 보강, 제작 이야기 7장, 멤버들의 말 4, 제작 비화 8곡, 발매 프로모션(방송 표), 이어지는 이야기 |
| 17th 『ひみつスタジオ』 | `spitz/albums/himitsu-studio/index.html` | 전부 보존(누락 0) | 앨범 소개 보강, 제작 이야기 7장(녹음 순서 표), 멤버들의 말 4, 제작 비화 13곡, 발매 프로모션, 관련 작품(그림책), 이어지는 이야기 |

### 갱신한 페이지
| 페이지 | 변경 |
|---|---|
| 18th 『kettle』 | v5.1의 '제작 노트'(연구 초안, 연구본 전용)를 v5.2 콘텐츠로 교체. 앨범 소개 보강('발매까지' 표), 제작 이야기 9장(세로형 아트워크 포함), 멤버들의 말 4, 제작 비화 13곡, 발매 프로모션, 이어지는 이야기. 분류 표기는 **18th Studio Album**(Original 표기 0건) |
| 디스코그래피 | 16·17 카드가 로컬 v5 페이지로 연결(`pageStatus: "v5"`). 18은 기존과 같음 |
| 5 『空の飛び方』·6 『ハチミツ』 | 내용 변화 없음(v5.1 생성 결과와 HTML 동일) |
| 메인 | 변화 없음(데이터 연동 카드만 갱신) |

### 출처
- 각 장·곡 블록 끝 출처 줄(「출처 · [n] …」), 기존 참고문헌 끝에 「음반 해설 개정 출처 v5.2」(`#sources-v52`) 목록 추가. 새 출처는 기존 번호 다음부터 번호를 매기고, 기존 출처는 기존 번호를 그대로 가리킨다.
- 새 외부 링크는 이번 단계 또는 STEP 04에서 접속해 확인한 주소만 사용했다(kettle 19개, 見っけ 3개, ひみつスタジオ 1개). 방송·스트리밍 자료는 링크 없이 매체·날짜만 적었다.

### 연구 문서
- `SPITZ_18_kettle_MASTER.md`: 분류 'Studio Album' 통일, 2026 여름 이벤트 이름 정정(有明サンセット 2026·ロク漫祭·ロックロック Ver.28), junaida 확인, v5.2 개정 기록.
- `SPITZ_16_見っけ_MASTER.md`: 라디오 프로그램 시작 연도(2018년 1월) 정정 기록, N16c 대조 결과.
- 연구 노트 `16_T19_part1.md`: '2016~' → '2018년 1월~' 정정.
- `SPITZ_17_ひみつスタジオ_MASTER.md`: 변경 없음(v1.1 그대로).
- `SPITZ_VERIFICATION_CHECKLIST.md` v1.1, `PROJECT_STATE.md` §10 추가, `SPITZ_CONTENT_INTEGRATION_REPORT.md` 신규.

## 2. 디자인 (v5.1 체계 유지 — 새 컴포넌트만 추가)

`assets/v5/sphilatz.css` 끝에 'v5.2 — 장문 콘텐츠' 블록을 추가했다. 글꼴·색·간격 토큰과 기존 컴포넌트는 바꾸지 않았다.

| 컴포넌트 | 용도 |
|---|---|
| `.chapter-index` | 제작 이야기 차례(넓은 화면 2단) |
| `.story .chapter` | 장 사이 구분선과 여백 |
| `.src-line` | 블록 끝 출처 줄(작은 글씨, 번호는 참고문헌 링크) |
| `.story-figure`, `--portrait` | 본문 그림. 세로 그림은 넓은 화면에서 오른쪽 띄움(최대 260px), 600px 이하에서는 가운데(최대 240px) |
| `.song-story` | 곡 해설 아래 '제작 비화' 블록(기존 라벨 스타일 재사용) |
| `.series-steps`, `.series-step` | 이어지는 이야기 3단계(760px 이하 1열), 현재 음반 `aria-current` 강조 |
| `.hold-box` | 연구본 전용 '공개 보류 항목'(공개 빌드에는 생성되지 않음) |
| 인쇄 | 제작 이야기 차례 숨김 |

- 컴포넌트 시트(`design/components.html`)에 v5.2 예시 추가, 표기 'Design System v5.2'.
- 수정: v5.2 초안에서 `.section/.chapter/.song`에 준 `scroll-margin-top`이 `html{scroll-padding-top}`과 겹쳐 앵커 진입 위치가 약 124px 내려가던 문제 → 해당 규칙 삭제(기존 v5.1 동작으로 복귀).

## 3. 도구

| 파일 | 변경 |
|---|---|
| `tools/content_render.py` | **신규.** `data/content`·`data/series` → HTML(소개 보강, 제작 이야기, 제작 비화, 추가 섹션, 이어지는 이야기, 출처 목록, 연구본 보류 목록) |
| `tools/migrate_album.py` | content가 있으면 사용(없으면 v5.1 notes 경로 유지). 출처 번호를 기존 최대 번호 다음부터. 수록곡 제목 칸의 링크 뒤 표기(예: `Bonus track`) 보존 |
| `tools/release.py` | `content_render.py` 포함, `data/content`·`data/series` 복사(공개본은 `holds`·`hold:true` 제거), 콘텐츠 그림 복사, 연구 안내문 갱신 |
| `tools/verify_public.py` | 검사 추가: 연구 ID(`[T26V …]` 등), MASTER 참조, `class="hold-box"`, `"holds":` |
| `tools/check_site.py` | 기존 참고 번호가 링크로 바뀐 경우(`[6], [7]`)를 누락으로 세지 않도록 비교 보완 |
| `tools/test_site.py` | 16·17 페이지를 모든 폭·테마·글꼴 검사에 추가, 장문 콘텐츠·연결 검사 추가(TEST_REPORT §2). 해설이 길어져 목차 이동 검사의 대기 시간을 최대 4초로 |
| `tools/render_shell.py` | 컴포넌트 시트 v5.2 예시 |

## 4. 데이터

- `data/spitz-discography.json`: `mikke`, `himitsu-studio`의 `pageStatus` → `"v5"`.
- 신규 `data/content/{mikke,himitsu-studio,kettle}.json`, `data/series/jacket-first.json`.
- 신규 이미지 `assets/covers/spitz/studio-18-portrait.jpg`(사용자 제공 800×1081, 약 118KB).
- `data/notes/kettle.json`(v5.1 초안)은 연구본에 보관만 하고 페이지 생성에 쓰지 않는다.
