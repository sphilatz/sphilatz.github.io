# CHANGELOG v5.6.1 — 초기판 가사 2곡 완성·가사 버전 비교 (2026-12-05)

STEP 06A.1 보완. 기존 GitHub 저장소와 이력은 수정하지 않았다. 디자인 재설계 없음.

## 입력(사용자 제공, 원본 그대로 보관)
- `めざめ__空も飛べるはず__번역본.txt`, `夢追い虫__early_version__번역본.txt` → `_private/lyrics_sources/spitz/v56/`(연구용)
- `SPITZ_DEMO_LYRICS_COMPARISON.md` → `docs/research/v56/inputs/`, `_private/research_inputs/v56/`(연구용)
- v5.6의 원문 전용 TXT 2개는 지우지 않았고, 가사 데이터에도 `alt.jaOnly`로 남는다.

## 가사
- `tools/lyrics_import56.py`: 3줄 1조 단일 곡 TXT 읽기(`parse_tri_single` — 조 사이 빈 줄 1, 연 사이 빈 줄 2) 추가. `JAO_TRI`에 파일이 있으면 원문 전용 처리 대신 이 파일을 쓴다.
  - 원문이 원문 전용 TXT와 줄·순서까지 같은지 대조해 `review.sourceMatch`에 기록(두 곡 모두 일치).
  - 정식판과 같은 원문 줄의 발음·번역이 v5.6 최종판과 같은지 대조(`sharedWithOfficial`), 다른 줄은 `sameJaDifferentPronKo`에 기록(두 곡 모두 0).
  - 다른 곡의 가사 데이터는 바뀌지 않았다(가져오기 전후 비교).
- 결과: 「めざめ」 17줄(정식판과 같은 줄 12 · 새 줄 5), 「夢追い虫 (early version)」 17줄(같은 줄 16 · 새 줄 1). 두 카드 모두 원문·발음·번역 전 줄 표시, `edition: final`.
- 새 6줄 발음을 참조 독음과 대조: 5줄 일치, 1줄은 「言う」→「이우」 사이트 관례로 유지.
- 정식판 데이터(『空の飛び方』 「空も飛べるはず」, 『色色衣』 「夢追い虫」)는 그대로다. 초기판은 별도 레코드(`lyricsVersion` mezame · early)로 관리한다.

## 가사 버전 비교
- 새 영역 「가사 버전 비교」(`section.lyr-compare`)를 6곳에 넣었다.
  - 『CYCLE HIT 1991-1997』 보너스 「めざめ」 · 『空の飛び方』 TRACK 3 · 8th 싱글
  - 『CYCLE HIT 1997-2005』 보너스 「夢追い虫 (early version)」 · 『色色衣』 TRACK 13 · 24th 싱글
- 영역마다 초기판과 정식판으로 가는 링크를 두어 양방향으로 연결했다.
- 공개용: 가사 원문·번역 구절 없이, 바뀐 위치와 성격을 이 아카이브가 직접 쓴 요약표로 보여 준다(`data/songs/spitz-overrides.json` `lyricsCompare`). 공통으로 남은 점과 「해석은 편집자의 독해이며 멤버의 제작 의도가 아니다」 단서를 함께 둔다.
- 연구용: 위에 더해 원문 대조 표와 비교 문서의 해석을 「연구본 전용」 상자로 덧붙인다(`data/lyrics/compare/spitz.json` — 연구용에만 포함).
- 비교 문서의 변경 위치·개수는 가사 데이터를 구절 단위로 대조해 확인했고, 두 곡 모두 일치했다. 「夢追い虫」 정식판 줄 수(문서 20행)는 사이트 데이터에서 같은 원문이 29줄로 나뉘어 있을 뿐, 대조 결과는 같다.
- 발매 버전 비교표의 「めざめ」·「early version」 행에 「가사 버전 비교 참조」를 덧붙였다.

## 문서
- 새 문서: `research/v56/LYRICS_VERSION_COMPARISON.md`.
- 갱신: `NON_STUDIO_LYRICS_REVIEW_REPORT.md`, `LYRICS_VERSION_AUDIT.md`, `LYRICS_REUSE_REPORT.md`, `MISSING_LYRICS_CHECKLIST.md`(원문 전용 남은 곡 3), `FULL_DISCOGRAPHY_INTEGRATION_REPORT.md`, `DESIGN_SYSTEM.md`, `EDITORIAL_GUIDE.md`, `PROJECT_STATE.md`.

## 시험
`test_site.py`에 추가한 항목:
- 6곳 비교 영역의 존재, 링크 유효성, 요약표 2행 이상.
- 공개본 요약표 안에 일본어가 없고 연구본 상자도 없는지.
- 연구본 초기판 카드 2개가 세 줄 모두 완성되었는지.

공개 패키지 전체에서 비교용 원문 구절 13개를 문자열 검사해 0건을 확인했다. 결과는 `TEST_REPORT_v5.6.1.md`.
