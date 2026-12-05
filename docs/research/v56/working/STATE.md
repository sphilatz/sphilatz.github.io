# STEP 06A.1 (v5.6) 작업 상태 — 컨텍스트 압축 시 이 파일부터 읽는다
작업 폴더: /home/claude/v56 (v5.5 복사본). 입력: /home/claude/in56 (covers_zip 60장 + extra/BOX jpg 1장, txt 10종).
도구(작업용): /home/claude/v56/tools56/ (parse_txt56.py, overlap56.py). 산출 중간물: /home/claude/v56/_work56/

## 결정
- 대상 31개(정규18+스페셜4+CYCLE HIT5+EP·미니3+RECYCLE1). SHM-CD 컬렉션은 기존대로 비활성 보존.
- 원문 전용 TXT 5종(めざめ·夢追い虫 early·ヘビーメロウ·歌ウサギ·1987→): 발음·번역을 새로 '창작'하지 않는다(저작권 — 가사 전문의 음역/번역 생성 금지). 사용자 제공 데이터와 줄이 일치하는 부분만 코드로 연결, 나머지는 '자료 필요'로 MISSING_LYRICS_CHECKLIST에 기록. 사용자가 발음·번역 TXT를 주면 자동 반영되게 파이프라인 구성.
- 花鳥風月 TXT와 花鳥風月+ TXT 공통 13곡은 3필드 완전 동일 → 가사 데이터 1벌 공유.
- 恋のうた(花鳥風月+ 인디판)·ヒバリのこころ(인디판): 원문이 정규판과 동일 → Lyrics ID 공유, 기존 최종판 우선, 새 TXT는 대체 판본(교차 검토 대상).
- 夢追い虫 early: 色色衣 TXT 줄을 이어붙여 대부분 대응(1~2줄 차이). めざめ: 空も飛べるはず 12/17줄 일치, 5줄 다름.
- 번역 전수 줄 검토는 범위상 미실시 가능성 → 실제 검토 범위만 '검토 완료'로 집계.
- 추가 BOX 재킷은 실제 JPEG(800x895)이다(사용자 표기 .webp). 원본 바이트 그대로 사용.

## 진행
- [x] Phase A: 작업 폴더, 재킷 ZIP 해제(64파일=60이미지+4문서), TXT 파싱(_work56/txt56.json), 중복 분석
- [ ] Phase B: 조사 (출처 색인 _work56/research/sources.jsonl, 음반별 노트 _work56/research/<id>.md)
- [x] Phase B-1 공식 자료: 싱글 48장 목록·상세(research/singles_official_list.json, singles_detail.tsv), 앨범 13종 공식 페이지(official_releases.md)
- [x] Phase B-2 jawiki·매체: notes_cyclehit.md, notes_special.md, notes_other.md (RECYCLE·aurora·99ep·ヒバリ), 출처 색인 research/sources.jsonl
- 미확인 기록: おるたな 제목 유래(1차 자료 못 찾음), 花鳥風月+ jawiki(url_not_found), 인디 ヒバリのこころ 품번·곡순, aurora 최초 품번, 싱글 1~20 최초(8cm) 품번(공식 사이트는 POCH-19xx 표기)
- [ ] Phase B-3 영상: 비정규 곡 MV/Topic 조사
- [x] Phase B-3 영상(부분): 신규 MV 9편 확인(research/videos56.tsv — 流れ星·夢追い虫·スターゲイザー·メモリーズ·テクテク·スピカ·愛のしるし·ヘビーメロウ·1987→), 제외 4건. 미조사: 歌ウサギ·タイム・トラベル MV 여부, 특별반 Topic 음원 일괄, めざめ·early 공식 음원.
- [x] Phase C-1 데이터: data/singles/spitz.json(48) · data/releases/spitz/*.json(13) · tools/songs_build.py → data/songs/spitz.json(279곡) · overrides
- [x] Phase C-2 가사: tools/lyrics_import56.py → data/lyrics/spitz/{kachofugetsu,kachofugetsu-plus,iroirogoromo,orutana,aurora,cyclehit-*}.json, 결정 파일 data/lyrics/review/spitz/{kachofugetsu,iroirogoromo,orutana,aurora}.txt. 정규 앨범 spitz/track-12·namae/track-10에 alt.kachofugetsu-plus 추가(최종판 불변 확인). 번역 줄 검토는 미실시(발음만 불일치 줄 전수 확인). 원문 전용 5곡은 발음·번역 창작 안 함.
- 교차검토 2곡(ヒバリのこころ·恋のうた): 발음 차이 0(표기 통일 후), 번역 21줄 표현 차이 — 의미 차이 없음 → 기존 최종판 유지.
- 정규 앨범 최종판에 받침 있는 요음 21자(챤·춋·쥰 등) 남아 있음 — 이번에 고치지 않음(보류 기록).
- [x] 재킷 61장: data/covers/spitz-covers.json + tools/covers_build.py (hd=원본 바이트, list=480px WEBP), 원본은 _private/cover_originals/v56. CYCLE HIT 1991-1997·1997-2005 HD는 2006판(이미지 대조), 2017판 재킷은 저해상도 유지.
- [x] 싱글 테마 자동 추출, build.py가 싱글을 Singles 작품으로 병합(songCount/trackItems), JS: 싱글 형태 필터·통합 발매순에서 싱글 제외·통계 분리.
- [x] 해설 데이터 초안: tools56/content56_a.py(花鳥風月·花鳥風月+·色色衣), content56_b.py(나머지 10종) — 사실 점검 1회 반영
- [x] songs overrides: 크레딧(おるたな 14·CYCLE HIT 수록 4·신곡 3·aurora 편곡 5), 버전 비교 15곡, lyricsVersions(めざめ·early)
- [x] data/videos 신규 MV 9편(origin step06a1), data/content 13종(tools56/content56_export.py — 참고문헌에 열람 범위 명시)
- [x] tools/release_render.py(음반 13 + 싱글 48, 가사 카드 자리표시 → mark_ja 뒤 삽입, 버전 비교·관련 싱글·수록 음반 미니 카드), migrate_album 정규 18장에도 같은 블록(COMPILATION_SKIP: BOX·플레이리스트), CSS §12, JS 페이저 분류별 일반화, build.py 목록 바탕 대비(싱글 9장 강조색 미세 조정 — 기존 작품 변화 0)
- [x] release.py 통합(새 데이터·재킷·도구 목록, 연구본 _private/cover_originals), verify_public SELF 추가, check_site 새 음반 보존 대조 제외, test_site 기대값 갱신 + v56() 시험
- 빌드: /home/claude/scripts56/full.sh → /tmp/d56/{public,research}, 검사: /home/claude/scripts56/tests.sh → /tmp/d56/*.txt
- [x] 시험: 공개 1581/0 실패(최종 빌드 재시험 포함), 연구 1601/0 실패, check_site 오류 0·18장 누락 0·가사 221/221, verify 공개 0·연구 대조 461
- [x] 문서: docs/research/v56(MASTER 9 · 보고서 13 · working · tools56 · test_results), docs/(CHANGELOG·TEST_REPORT·COVER_ASSET_MAPPING 신규, DESIGN_SYSTEM·DISCOGRAPHY_STRUCTURE·EDITORIAL_GUIDE·PROJECT_STATE·COVER_ASSET_CHECKLIST·README 갱신)
- [x] 레거시 저장소: HEAD 1760364 · 19커밋 · 변경 0
- [x] zip: /home/claude/final56/SPHILATZ_v5.6_{public,research}.zip (공개 316파일 · 연구 569파일, 압축 검증·공개 검사 0) → deliver 폴더 전달
- [x] v5.6.1: 초기판 2곡 3줄 1조 반영(lyrics_import56 JAO_TRI), 가사 버전 비교 6곳(공개 요약·연구 원문 대조), 시험 공개 1582/0 · 연구 1604/0, 문서 갱신
