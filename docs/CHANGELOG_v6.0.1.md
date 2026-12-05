# CHANGELOG v6.0.1 — STEP 07.1 (2026-12-05)

v6.0의 디자인·콘텐츠·URL·앵커를 그대로 두고, 날짜·공연장·특전 음원 번호·곡 연결만 데이터와 빌드 구조에서 고쳤다(HTML 문구만 고친 곳 없음). 기존 GitHub 저장소와 Git 이력은 수정하지 않았다.

## 데이터
- 근거 모델: 공연 기록에 `evidence`(공식 자료·운영자 검증·외부 자료, 복수), `officialAnnounced`, `operatorVerified` 추가. 대표 근거 `basis`의 `user` → `operator`.
- 운영자 검증 반영: FESTIVARENA 특전 2곡 2014.07.09 日本武道館, GO!GO! vol.8 발매 2023.02.22·수록 2022.11.13 ぴあアリーナMM, 帯広 녹화 2021.10.26, 横浜·JAMBOREE 3·醒めない·THIRTY·NEW MIKKE·猫ちぐら 근거 보강, ジャンボリー・デラックス 곡별 공연 11건 운영자 검증으로 갱신.
- 공연 ID 3건 변경(모든 참조 갱신): c-festivarena-bonus → c2014-07-09-budokan, c-gogo8 → c2022-11-13-pia-arena-mm, c2021-10-obihiro → c2021-10-26-obihiro.
- 특전 음원 CD 트랙 번호(`discTrack`)·전체 연속 번호(`seq`)·특전 여부(`bonus`) 분리. 디스크 번호는 미확인으로 둠.
- ゲネプロ 음원: `recordingType: ホール公演ゲネプロ音源`, 관객 공연 아님, 녹음일 없음 유지.
- 곡 별칭: 「ドルフィン・ラブ」 → 『Crispy!』 「ドルフィン・ラヴ」(곡 ID ドルフィンラヴ). 곡 레지스트리 278곡 그대로.
- 출처 `operator_v601` 추가, 공식 영상 페이지 3곳 재열람 기록.

## 화면·내보내기
- `tools/live_render.py`: 근거 표기(기본 정보·공연 정보·TXT), 세션 「녹화일·녹화 장소」, ゲネプロ 특수 표기(`11 花と虫（ホール公演ゲネプロ音源）「Live at 小平市民文化会館, SPITZ JAMBOREE TOUR 2019-2020 “MIKKE”」`), 특전곡 CD 트랙 번호, CD 전용 특전 음원을 곡 미니 카드에 포함.
- 디스코그래피: GO!GO! vol.8 발매일 표시·정렬, 「발매일 미표기」 제거.

## 수치(변경 후)
- 영상 21 · 판 45 · 공연 기록 35(날짜 있음 33) · 운영자 검증 포함 공연 28(그중 공식 자료 없이 운영자 검증 16) · 공연 녹음 325 · 곡 연결 녹음 323 · 레지스트리 밖 제목 3
- 곡 미니 카드: 곡 172개 · 블록 254개

## 코드
- `tools/live_render.py`, `tools/test_site.py`(v601 시험), `data/live/spitz.json`, `data/songs/spitz-overrides.json`, 연구용 `docs/research/v60/tools60/make_live60.py`(재생성해도 같은 결과 — 시험으로 확인).
