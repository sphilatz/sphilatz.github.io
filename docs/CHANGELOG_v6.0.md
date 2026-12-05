# CHANGELOG v6.0 — STEP 07 (2026-12-05)

기존 v5.6.1의 디자인·콘텐츠·URL·앵커를 유지하고 라이브·영상 영역을 더했다. 기존 GitHub 저장소와 Git 이력은 수정하지 않았다(HEAD 1760364 · 19커밋 · 작업 트리 깨끗함).

## 가사 (§2·§3)
- 잔여 7곡 가사 카드: CYCLE HIT 2006-2017 13~15(ヘビーメロウ·歌ウサギ·1987→), 싱글 42 悪役, 43 猫ちぐら, 46 祈りはきっと·アケホノ — 135줄·41연, 원문·연 구분 일치, 발음·번역 빠진 줄 0. 애매한 읽기 9곳은 원음 확인 메모로만 남김.
- 가사 커버리지 278/278(가사 275곡 + 연주곡/스캣 3곡), 별도 버전 2/2. 공개본 가사 0(변경 없음).
- 비정규 곡 번역 검토 48곡·926줄: 수정 6건(7줄), 보류 7건. 수정 전 번역은 alt.txt에 보존.

## 라이브·영상 (§4~§18)
- `data/live/spitz.json` 신설: 영상 작품 21종(라이브 영상 10·라이브 모음 2·MV 모음 6·공연 영화 2·팬클럽 한정 1), 판 45종, 공연 기록 35건, 공연 녹음 325건, 수록 항목 465개.
- 디스코그래피 `Live & Video` 카테고리 활성화: 세부 분류 필터, 검색(공연명·공연장 포함), 정렬·보기 전환, 「발매순 통합」 제외, 수록 현황에 「영상」.
- 영상 상세 페이지 21개(`spitz/videos/<slug>/`): 발매일·극장 공개·온라인 상영·YouTube 공개·방송·공연일을 따로 표기, 판 구성, 디스크별 수록 내용, 공연 정보, 세트리스트 복사·TXT 저장(§12 형식), 공개·상영과 공식 영상, 관련 작품, 참고문헌.
- 곡 항목 「라이브·영상 수록」(접기·미니 카드) — 곡 169개, 블록 251개. 영상 ↔ 곡 양방향 링크.
- 재킷 21장(원본 바이트 그대로 + 목록용 축소본), 테마색 자동 계산. 재킷 자산 61 → 82.
- 공식 라이브 클립 4건을 영상 작품 항목과 연결, 2건의 비어 있던 공연일·회장 보강.
- NEW MIKKE THE MOVIE(2021 극장·온라인 상영) 기록 추가.

## 코드
- 새 파일: `tools/live_render.py`. 변경: `build.py`(영상 작품 병합·ID 충돌 검사), `release_render.py`(Ctx.live_block, 영상 페이지 생성), `migrate_album.py`(정규 앨범 곡 항목에 live_block), `covers_build.py`(target.type=video), `release.py`(data/live 공개본 holds 제거·재킷 복사·연구 안내), `verify_public.py`(SELF), `test_site.py`(v60 시험), `assets/v5/sphilatz.js`(분류 필터·통계·세트리스트 복사/TXT), `assets/v5/sphilatz.css`(v6.0 블록).
- 데이터: `data/live/spitz.json`(신규), `data/covers/spitz-covers.json`(+21), `data/spitz-discography.json`(live-video enabled·설명·subtypes), `data/videos/spitz.json`(클립 2건 공연 정보), `data/lyrics/spitz/*`(7곡 추가·번역 수정), `data/lyrics/review/spitz/*.ko60.txt`(결정 파일).

## 하지 못한 것
- 트레일러·横浜 YouTube 공개본 영상 ID, 이전 단계 미확인 66곡 공식 영상·비정규 곡 Topic 음원 재조사.
- JAMBOREE 1·2 녹음 공연, GO!GO! vol.8 수록 공연·발매일, 帯広 녹화일(일), 放浪隼 2003/2013 디스크 구성 차이, 일부 품번 표기.
- 유료·지면 인터뷰 열람.
