# CHANGELOG v6.0.2 — STEP 07.2 (2026-12-05)

LIVE CD를 실물 디스크 단위로 재현했다. 디자인·페이지 100개·URL·앵커·가사·운영자 검증 날짜는 그대로 두고, 데이터 구조와 생성 도구에서 고쳤다(HTML만 손댄 곳 없음).

## 데이터

- `videos[].cds`: LIVE CD 동봉 8종·고유 CD 15장·곡 183(보너스 6) + 입장 SE 2. 디스크마다 01부터인 실제 번호(醒めない·THIRTY CD 1은 SE 충돌로 번호 미확정·곡순만).
- 같은 녹음은 영상 항목의 공연 녹음 기록 공유(177곡) — 공연 녹음 325건 그대로. 옛 `kind: cd` 디스크(sameAs·sameFilter·extra) 삭제.
- `editions[].discs`: 판별 물리 디스크 구성 20판(인쇄 번호를 확인 못 한 판은 논리 순서로 표시). `discs[].splits`: FESTIVARENA DVD 분할.
- とげまる 20102011 CD 곡순 정정 — v6.0.1까지 영상 순서로 걸러 보여 주던 CD 1·2를 실제 CD 순서(初恋クレイジー부터 / 聞かせてよ부터)로.
- FESTIVARENA 특전 영상 「マル秘定点観測資料映像」(약 10분), THIRTY Deluxe 두 번째 영상 디스크 = 특전 다큐멘터리 「THE HISTORY 1987→」, 醒めない 「ハチの針」 = 여러 공연 부트레그 영상(CD 곡 아님), 醒めない 통상 DVD 품번 UPBH-1431 확인.
- 출처 30건 추가(전체 84): UMJ 상품 페이지 8·뉴스, UMS 2, 공식 사이트 뉴스, 楽天 3, 일본어 위키 4, 음악 나탈리 2, TOWER 2, HMV, BOOKOFF, BARKS, rockinon, Amazon, 駿河屋, OTOTOY, 운영자 자료.

## 화면

- 영상 상세 페이지 LIVE CD 절(탭·수록 판·물리 위치·근거 속성별·충돌·SE·Bonus Track), 판별 디스크 구성 카드, 영상 목록의 CD 같은 녹음 링크·실물 위치·DVD 분할 표시, 기본 정보 LIVE CD 줄.
- 곡 페이지 「라이브·영상 수록」: 공연 녹음 1건 = 카드 1장, CD 위치 보조 링크(176장), CD 전용 보너스는 CD 트랙으로 바로 이동(6장). 카드 수 441장 그대로.

## 내보내기

- CD별 복사·TXT, LIVE CD 전체 복사·TXT(`[LIVE CD n]` 머리), 영상 목록 복사·TXT 추가. 기존 세트리스트 전체 형식은 영상 + LIVE CD(디스크별 실제 번호)로 확장.

## 코드

- `_work60/tools60/make_live60.py`(CDSPEC·PKG·build_cds·apply_pkg), `tools/live_render.py`(LIVE CD 절·판별 구성·내보내기·곡 카드), `assets/v5/sphilatz.js`(탭·범용 복사/TXT), `assets/v5/sphilatz.css`(v6.0.2 블록), `tools/test_site.py`(v602 시험, v60·v601 시험을 새 구조로), `tools/release.py`(README 한 줄).
- 문서: `docs/research/v60/LIVE_CD_MASTER.md` · `LIVE_CD_DISC_TRACK_AUDIT.md` · `LIVE_CD_SOURCE_INDEX.md` · `LIVE_CD_INTEGRATION_REPORT.md` · `LIVE_CD_UNVERIFIED_CHECKLIST.md`, 기존 문서 9종에 v6.0.2 절.

기존 GitHub 저장소와 Git 이력은 수정하지 않았다.
