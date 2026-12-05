# docs/research/v60 — STEP 07 (v6.0) 연구 자료

- v6.0.1 보고서: LIVE_DATE_CORRECTION_REPORT(운영자 검증 정보 반영 전후) · LIVE_TRACK_NUMBER_AUDIT(LIVE CD 번호 분리)
- 보고서: LIVE_VIDEO_MASTER · LIVE_VIDEO_SOURCE_INDEX · VIDEO_DISCOGRAPHY_REPORT · CONCERT_SETLIST_AUDIT · LIVE_RECORDING_RELATION_REPORT · VIDEO_EDITION_AUDIT · LIVE_VIDEO_INTEGRATION_REPORT · LIVE_VIDEO_COVER_CHECKLIST · LIVE_MEDIA_AUDIT(=YOUTUBE_VIDEO_AUDIT) · NON_STUDIO_LYRICS_REVIEW_REPORT · LYRICS_COMPLETION_REPORT · MISSING_LYRICS_CHECKLIST
- `stats60.json`: 보고서 숫자의 단일 출처(`tools60/stats60.py`가 데이터·빌드 결과에서 계산)
- `working/`: 공식 영상 페이지 조사 노트(official_videos.md), 운영자 소장 목록 추출(personal_setlists.md), 출처 색인 원본(sources60.jsonl), 작업 상태(STATE_v60.md)
- `tools60/`: make_live60.py(라이브 데이터 생성) · stats60.py · docs60.py · testreport60.py
- `test_results/`(v6.0) · `test_results_v601/`(v6.0.1): check_site·test_site 원본 출력(공개·연구)
- 공개 패키지에는 이 폴더가 들어가지 않는다. 가사 본문은 어느 보고서에도 없다.

<!-- v6.0.2 --> start
## v6.0.2 (STEP 07.2) 추가 문서
- `LIVE_CD_MASTER.md` — LIVE CD 15장 디스크별 원장(Track ID·Song ID·Performance ID·영상 같은 녹음·공연·보너스·SE)
- `LIVE_CD_DISC_TRACK_AUDIT.md` — 분할·번호·SE 판정, 옛 앵커 대응, 판별 물리 디스크 구성
- `LIVE_CD_SOURCE_INDEX.md` — 새 출처 30건과 실제 열람 방식(본문·검색 발췌·열지 못함)
- `LIVE_CD_INTEGRATION_REPORT.md` — 데이터 구조·화면·내보내기·곡 카드·보존
- `LIVE_CD_UNVERIFIED_CHECKLIST.md` — 확인 못 한 항목
- 기존 문서 5종(VIDEO_EDITION_AUDIT·LIVE_TRACK_NUMBER_AUDIT·LIVE_RECORDING_RELATION_REPORT·CONCERT_SETLIST_AUDIT·LIVE_VIDEO_MASTER) 끝에 v6.0.2 절
- 도구: `tools60/make_live60.py`(CDSPEC·PKG), `tools60/docs602.py`, `tools60/testreport602.py` · 시험 결과 `test_results_v602/`
<!-- v6.0.2 --> end

<!-- v6.0.3 --> start
## v6.0.3 (STEP 07.3) 문서
- 새 문서: `LIVE_CD_OPERATOR_VERIFICATION_REPORT.md`(운영자 1차 자료의 성격·대조·정정·판본) · `LIVE_CD_DURATION_AUDIT.md`(트랙 185·CD 15·외부 표기 차이)
- 다시 쓴 문서: `LIVE_CD_MASTER` · `LIVE_CD_DISC_TRACK_AUDIT` · `LIVE_CD_SOURCE_INDEX` · `LIVE_CD_INTEGRATION_REPORT` · `LIVE_CD_UNVERIFIED_CHECKLIST`(v6.0.3 기준)
- v6.0.3 절: VIDEO_EDITION_AUDIT · LIVE_TRACK_NUMBER_AUDIT · LIVE_RECORDING_RELATION_REPORT · CONCERT_SETLIST_AUDIT · LIVE_VIDEO_MASTER
- 입력 원본: `_private/research_inputs/v603/`(스크린샷 15·JSON·CSV·README·지시서·대조 기록) · 도구 `tools60/docs603.py`·`testreport603.py` · 시험 결과 `test_results_v603/`
<!-- v6.0.3 --> end
