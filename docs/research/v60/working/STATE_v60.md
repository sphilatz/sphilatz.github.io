# STEP 07 (v6.0) 작업 상태 — 컨텍스트 압축 시 이 파일부터 읽는다
작업 폴더: /home/claude/v60 (v5.6.1 = /home/claude/v56 복사본). 입력: /home/claude/in60/zip (STEP07 ZIP 압축 해제, 50파일).
빌드 스크립트: /home/claude/scripts60/ (full.sh, tests.sh) — 출력 /tmp/d60/{public,research}
레거시 저장소: /home/claude/repo/sphilatz.github.io (수정 금지, HEAD 1760364 · 19커밋)
원칙: 가사 본문은 채팅·보고서에 옮기지 않음. Projects 도구 쓰기 금지. 공개용엔 가사·번역 전문 없음(lyrics-public.json 비어 있음).

## 진행
- [x] Phase 0: 입력 ZIP 확인(재킷 21 · 공식 목록 스크린샷 6 · 개인 폴더 1 · 개인 트랙 목록 6(1장 중복) · 가사 번역본 7 · 원문 4 · 관리 문서 5), v60 작업 트리 생성
- [ ] Phase A: 잔여 가사 7곡 → 확보율 재산출 → 비정규 48곡 번역 검토
- [ ] Phase B: 영상 작품 연구(공식 목록 대조, 일본어 자료, 에디션)
- [ ] Phase C: 세트리스트·라이브 녹음 데이터
- [ ] Phase D: 사이트 구현(Live & Video, 상세 페이지, 재킷 21, Related Live, 세트리스트 복사·TXT)
- [ ] Phase E: 공식 영상 보강
- [ ] Phase F: 검증·패키징·문서
- [x] A1 잔여 가사 7곡: lyrics_import56.py 확장(JAO_TRI heavy/usagi/1987, SINGLE_TRI → data/lyrics/spitz/single-42/43/46.json, AUDIO60 원음 확인 메모 9건). 원문 135행·41연 = 사용자 원문 TXT와 줄·연 일치(sourceMatch·stanzaMatch 모두 True). 참조 독음 불일치 14줄 검토 — 표기 관례/참조 오독, 애매 독음은 audioCheck로 기록(변경 없음)
- [x] A3 번역 검토: 48곡 926행 전수 줄 단위 검토 → data/lyrics/review/spitz/{kachofugetsu,kachofugetsu-plus,iroirogoromo,orutana,aurora}.ko60.txt. kE 5건(반복 전파 7줄) · kH 7건. review.ko='line-reviewed-v6.0', 교정 전은 alt.txt. 夢追い虫 정식판 10행은 early 일관성 위해 유지(kH)
- [x] B 조사(대부분): 공식 영상 목록 21건·개별 페이지 요약 → _work60/research/official_videos.md, 개인 세트리스트 → personal_setlists.md, 출처 색인 → sources60.jsonl (추가 예정: generasia 晴れの日はプカプカプー, livefans GO!GO! vol.8 투어 그룹)
- [ ] C 데이터: tools60/make_live60.py → data/live/spitz.json (다음 작업)
- [x] C 데이터: _work60/tools60/make_live60.py → data/live/spitz.json (영상 21·판 45·공연 35·공연 녹음 325·항목 465). 재킷 21장 data/covers 등록(video-<slug>), covers_build가 data/live에 경로 기록, 테마는 재킷 대표색 자동
- [x] D 화면: tools/live_render.py(영상 페이지·works()·곡 미니 카드), build.py 병합, release_render·migrate_album에 live_block, JS(세부 분류·통계·발매순 제외·세트리스트 복사/TXT), CSS v6.0 블록, release.py(data/live 공개본 holds 제거), verify_public SELF, test_site v60()
- [x] E 일부: 공식 라이브 클립 4건 연결(기존 검수 기록), 醒めない·THIRTY 클립 공연일/회장 보강, NEW MIKKE THE MOVIE 극장·온라인 상영 추가(bbj_104475). 트레일러·横浜 YouTube 영상 ID 미확인. 비정규곡 Topic 음원 66건 재조사는 이번에 못 함
- [ ] F: 시험(공개 진행 중) → 연구 시험 → 문서(docs/research/v60) → ZIP
- [x] F 문서: docs/research/v60/*.md 13종(docs60.py), docs/CHANGELOG_v6.0.md, PROJECT_STATE·DESIGN_SYSTEM·DISCOGRAPHY_STRUCTURE·EDITORIAL_GUIDE v6.0 절. 남은 것: 시험 결과 확인 → TEST_REPORT_v6.0 → 재빌드 → ZIP
