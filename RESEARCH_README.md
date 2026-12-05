# SPHILATZ — 연구·개발용 패키지

이 패키지는 **공개 저장소에 올리지 않는다.** 비공개 저장소나 로컬 폴더에서 관리한다.

- 공개 사이트에 올릴 파일은 `python3 tools/release.py --target public` 으로 따로 만든다.
- `data/content/` : 음반 해설 원본(11~18집 + v5.6 비정규 음반 13종) — 보류 항목 `holds` 포함. 공개본에는 제거된 사본이 실린다
- `data/releases/spitz/` · `data/singles/spitz.json` · `data/songs/spitz.json` : 비정규 음반 13종·싱글 48장·공통 곡 데이터(v5.6). 곡 ID 하나에 수록 위치·싱글·버전·가사 판본이 모인다
- `data/covers/spitz-covers.json` · `_private/cover_originals/` : 고해상도 재킷 82장(v6.0 영상 재킷 21장 포함) 관리 목록(원본 해시·출처·권리 확인 상태)과 원본 파일. `tools/covers_build.py`가 원본 바이트를 그대로 `assets/covers/spitz/hd/`에 두고 목록용 WEBP를 만든다
- `data/series/` : 음반 사이 연결(프로듀서 계보·재킷 먼저)
- `data/videos/spitz.json` : 공식 영상 검수 전체 기록(유지·제거·확인 불가). 공개본에는 유지 항목만 실린다
- `data/artists.json` : 아티스트별 한국어 표기·공식 채널 ID(확인 근거 포함)
- `data/legacy-text-rules.json` : 기존 페이지 문구를 공개용으로 정리하는 규칙
- `data/notes/` : v5.1 제작 노트 초안 (보관용. v5.2부터 페이지 생성에 쓰지 않음)
- `docs/` : 디자인·구조·상태·시험·편집 지침 문서
- `docs/research/` : 16·17·18집 MASTER, 비교 분석, 출처 색인, 검증 체크리스트, 콘텐츠 통합 보고서, 영상 검수표, 문구 정리 내역, 작업 노트
- 페이지의 「공개 보류 항목」 상자와 맨 아래 「공개 보류 목록」은 이 연구본에만 생성된다
- **가사 카드**: 정규 앨범 18장의 가사가 있는 221곡 모두에 **최종 통합판**(일본어 원문·한글 발음·한국어 번역)이 바로 표시된다. 압축을 풀고 `index.html`을 열면 된다(별도 추출·주소 뒤 `?private` 불필요)
- v5.6: 비정규 음반(스페셜 앨범·미니 앨범·CYCLE HIT 신곡·보너스)에 가사 카드가 추가됐다. 원문만 있는 곡은 원문만 표시하고 카드 머리에 「발음·번역 자료 없는 줄」 수를 적는다
- `data/lyrics/spitz/` : 가사 카드 데이터 — `stanzas`(최종 통합판, 표시), `alt.site`(기존 홈페이지 판본 원본), `alt.txt`(첨부 TXT 판본 원본), `review`(줄별 검토 출처·유형). `tools/lyrics_import.py`로 생성
- `data/lyrics/review/spitz/` : 줄 단위 교차 검토 결정 파일(앨범별). 형식은 `tools/lyrics_review.py` 머리말
- `_private/lyrics_sources/spitz/` : 사용자가 제공한 앨범별 가사 파일 원본(수정하지 않음)
- `docs/research/v56/` : v5.6 비정규 음반 MASTER 9개(`masters/`), 통합·출처·가사·싱글·곡 관계·판·버전·영상 보고서, 조사 노트(`working/`), 작업 스크립트(`tools56/`), 시험 결과(`test_results/`)
- `data/lyrics-public.json` : 공개 권한이 확인된 곡 목록(현재 비어 있음). 여기에 올린 곡만 공개용 빌드에 가사 카드가 들어간다
- v6.0 `data/live/spitz.json` : 라이브·영상 작품 21종(판 45종)·공연 35건·공연 녹음 기록 — 공연·녹음·영상 작품·디스크·수록 항목을 나눠 기록. 연구 보류(holds)는 연구본에만. 영상 상세 페이지 `spitz/videos/<slug>/`, 생성 `tools/live_render.py`
- v6.0.2 LIVE CD : 동봉 작품 8종·고유 CD 15장을 실물 디스크 단위로(`videos[].cds` — 디스크마다 01부터, 확정 못 한 번호는 null), 판별 물리 디스크 순서는 `editions[].discs`. 영상과 같은 녹음은 같은 공연 녹음 기록을 가리킨다
- v6.0.3 LIVE CD : 운영자 직접 검증 1차 자료(소장 정식 발매 CD 원본 추출·공식 부클릿)로 185트랙 번호·재생 시간 확정. 입력 원본(스크린샷·JSON·CSV)은 `_private/research_inputs/v603/`
- v6.0.4 재킷 : 신규 2장(인디 ヒバリのこころ·RECYCLE)·교체 4장(CYCLE HIT 2작품 2006·2017판), 자산 86장. 원본은 `_private/cover_originals/v604/`
- v6.0 `docs/research/v60/` : 라이브·영상 MASTER·출처 색인·세트리스트 감사·판 감사·가사 완성·번역 검토 보고서, 조사 노트, 작업 스크립트
- v6.0 `_private/research_inputs/v60/` : STEP 07 입력 자료(공식 디스코그래피·개인 목록 스크린샷 — 공개 사이트 이미지로 쓰지 않음)
