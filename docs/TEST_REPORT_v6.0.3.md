# TEST_REPORT v6.0.3 (2026-12-05)

실행: `tools/release.py`로 공개·연구 패키지를 새로 만든 뒤 각 패키지 안에서 `tools/check_site.py`(링크·앵커·구조)와 `tools/test_site.py`(Playwright Chromium, 320~1600px × 라이트/다크, 기능·데이터 일치)를 돌렸다. 연구본은 `--lyrics-json`으로 가사 카드 결과도 기록.

| 패키지 | 총 | 통과 | 실패 | 건너뜀 | 기록 |
|---|---|---|---|---|---|
| 공개용 | 1795 | 1790 | 0 | 0 | 5 |
| 연구용 | 1817 | 1812 | 0 | 0 | 5 |

## check_site

- 공개용: 콘텐츠 보존 spitz                  누락 조각 0개  / 콘텐츠 보존 togemaru               누락 조각 0개  / 가사 원본 보존(기존 페이지 → 카드): 기존 가사 221곡 · 카드 표시 0곡 · 글자·연 일치 0곡 · 불일치 0곡 · 카드 없음 221곡(공개용은 권한 확인 전까지 정상) []
- 연구용: 콘텐츠 보존 spitz                  누락 조각 0개  / 콘텐츠 보존 togemaru               누락 조각 0개  / 가사 원본 보존(기존 페이지 → 카드): 기존 가사 221곡 · 카드 표시 221곡 · 글자·연 일치 221곡 · 불일치 0곡 · 카드 없음 0곡(공개용은 권한 확인 전까지 정상) []

## 공개 패키지 검사(verify_public)

- [현재 파일] 문제 0건

## v6.0~v6.0.3 라이브·영상 시험 항목(공개용)

- `PASS  집계 함수 = 데이터 계산                                                                                                                                   {'works': 31, 'singles': 48, 'videos': 21, 'pages': 100, 'songs': 278, 'trackItems': 550, 'editions': 4, 'tracks': 450, 'worksWithTracks': 31, 'archived': 1}`
- `PASS  싱글 48장: 고해상도 재킷 표시(이미지 로드)                                                                                                                       []`
- `PASS  고해상도 재킷 82장 = 원본 바이트(SHA-256 일치, 재압축 없음)                                                                                                         []`
- `PASS  v6.0 영상 작품 21종 = 공식 목록 20종(放浪隼 2판 1종) + 극장 공개 1종`
- `PASS  작품 ID 중복 없음(음반·싱글·영상)`
- `PASS  영상 페이지 21종 수록 항목 수 = 데이터(디스크별, CD 중복 녹음은 참조로만)                                                                                                   []`
- `PASS  세트리스트 전체 형식: 공연 머리 YYYY／MM／DD｜공연명(일 미확인은 YYYY／MM) · 곡 줄 [Live at 회장, 날짜] · MC는 Live at 없음                                                        []`
- `PASS  영상 페이지 본문에 내부 작업 문구 없음                                                                                                                           []`
- `PASS  확인 필요(보류) 항목: 공개본에 없음                                                                                                                            []`
- `PASS  공연 녹음 325건 — CD 재수록은 같은 녹음 참조(중복 생성 없음)                                                                                                          []`
- `PASS  공연 재사용: 2000.09.23 赤坂BLITZ → 『ジャンボリー・デラックス』·『放浪隼純情双六』                                                                                            {'jamboree-deluxe', 'hourou-hayabusa'}`
- `PASS  横浜サンセット2013: 공연 2013.09.14 · 극장 2015.03.21 · YouTube 2020.05.15 · 패키지 없음 · 23곡`
- `PASS  곡 ↔ 영상 양방향 연결(곡 172개 전부 · 영상 21종 곡 항목 전부)                                                                                                        []`
- `PASS  Live & Video 탭 21종 · MV 모음 6 · 공연 영화 2 (세부 분류 필터)                                                                                                (21, 6, 2)`
- `PASS  검색: 공연장 이름으로 영상 작품 찾기(赤レンガ → 横浜サンセット2013)                                                                                                        ['yokohama-sunset-2013']`
- `PASS  세트리스트 TXT 저장: 22곡 줄 · 공연 머리 2014／02／18｜…                                                                                                         SPHILATZ_jamboree-3_setlist.txt`
- `PASS  영상 재킷 21장: 원본 바이트 그대로·목록용 축소본 비율 유지(잘라 내지 않음)                                                                                                    []`
- `PASS  운영자 검증 공연일·공연장 11건 반영(근거에 운영자 검증 포함)                                                                                                             []`
- `PASS  바뀐 공연 ID의 옛 참조 없음(공연·녹음·수록 항목·LIVE CD 트랙)                                                                                                        []`
- `PASS  발매일(패키지) — 공연일·녹화일과 구분                                                                                                                           {'jamboree-3': '2015-07-01', 'festivarena-2014': '2016-01-01', 'samenai-2016': '2017-05-03', 'thirty30fifty50': '2017-12-27', 'new-mikke-2021': '2022-10-19', 'nekochigura-2020': '2022-10-19', 'go-go-scandinavia-8': '2023-02-22', 'yasashii-spitz-obihiro': '2024-06-19'}`
- `PASS  優しいスピッツ: 녹화 2021.10.26 · 방송 2022.01.29 · 극장 2023.06.02 · 패키지 2024.06.19(네 날짜 분리)`
- `PASS  ゲネプロ 음원: 관객 공연 아님·녹음일 없음·장소 小平市民文化会館`
- `PASS  세트리스트 복사·TXT: 특전 음원 CD 트랙 번호·ゲネプロ 특수 표기·운영자 검증 날짜                                                                                                []`
- `PASS  특전 음원 표시: LIVE CD 2 트랙 09·10(옛 앵커 cd-26·cd-27은 새 트랙 앵커 안에 유지, 전체 연속 번호는 보조)                                                                      [['cd2-09', '09', '日本武道館 · 2014.07.09 · CD에만 있는 녹음 · 전체 연속 26번째'], ['cd2-10', '10', '日本武道館 · 2014.07.09 · CD에만 있는 녹음 · 전체 연속 27번째']]`
- `PASS  GO!GO! vol.8 발매순 정렬(2024 帯広 다음, 2022 NEW MIKKE 앞) · 「발매일 미표기」 없음                                                                                 ['yasashii-spitz-obihiro', 'go-go-scandinavia-8', 'new-mikke-2021', 'nekochigura-2020']`
- `PASS  수정한 정보와 옛 미확인 문구 충돌 없음                                                                                                                           []`
- `PASS  「ドルフィン・ラブ」(영상 표기) = 『Crispy!』 「ドルフィン・ラヴ」 같은 곡 ID·양방향 링크                                                                                          ../../../spitz/albums/crispy/index.html#track-05 / ['../../../spitz/videos/soratovideo/index.html#v1-07']`
- `PASS  곡 레지스트리 278곡 유지(별칭으로 새 곡을 만들지 않음)`
- `PASS  LIVE CD 동봉 작품 8종 · 고유 CD 15장 · 디스크별 곡 수                                                                                                          {'jamboree-2009': [14, 9], 'togemaru-20102011': [9, 10], 'festivarena-2014': [17, 10], 'samenai-2016': [12, 12], 'thirty30fifty50': [16, 11], 'nekochigura-2020': [11, 9], 'new-mikke-2021': [16, 12], 'yasashii-spitz-obihiro': [15]}`
- `PASS  CD 트랙 183곡(보너스 6 · 입장 SE 2는 곡에서 제외)`
- `PASS  트랙 번호: 15장 모두 01부터 빈틈없음 · 醒めない·THIRTY CD 1은 입장 SE가 01(실물 CD 독립 트랙)                                                                               []`
- `PASS  공연 녹음 325건 유지 — CD 177곡은 영상 항목과 같은 녹음, 보너스 6곡만 CD 전용, SE는 녹음 기록 없음                                                                               []`
- `PASS  SE는 공연 곡 수에 넣지 않음(醒めない 24곡 · THIRTY 27곡 = 공식 곡 수)`
- `PASS  とげまる: CD 곡순 ≠ 영상 곡순(CD 1 = 初恋クレイジー부터 2010 공연 9곡 · CD 2 = 聞かせてよ부터 2011 공연 10곡)`
- `PASS  판별 디스크 구성: 2009 초회 DISC 1 DVD 1 ~ DISC 4 CD 2 · 통상 DVD 1장 · FESTIVARENA DX BD 3장/DX DVD 4장/통상 DVD 2장`
- `PASS  LIVE CD 화면: 디스크별 트랙 수 = 데이터(SE 포함) · CD가 2장이면 탭 1개만 열림                                                                                           []`
- `PASS  옛 앵커 호환(cd-26·cd-27·cd-28 → 새 트랙 앵커 안, disc-cd → LIVE CD 절, disc-cd1·cd2 = CD 패널)                                                                []`
- `PASS  LIVE CD 탭: #앵커(옛 앵커 포함)로 해당 CD 열기 · 클릭 · 방향키 이동                                                                                                  [['tab-cd1', False, True]]`
- `PASS  영상 디스크 분할 표시: FESTIVARENA DVD 2 = 14 スワン부터(통상반 DVD · 번호는 그대로)                                                                                    ['DVD 2', 'v1-14']`
- `PASS  LIVE CD 복사·TXT 형식: `NN 曲名 [Live at 会場, YYYY／MM／DD]`(디스크 안 번호) · 입장 SE는 `01 曲名（入場SE）`(Live at 없음) · ゲネプロ 특수 표기                                    []`
- `PASS  전체 LIVE CD 내보내기: CD 1·CD 2 머리로 구분, 번호는 디스크마다 01부터(전체 연속 번호 없음)                                                                                   []`
- `PASS  TXT 저장: CD별(SPHILATZ_<slug>_live-cd1.txt) · LIVE CD 전체 · 영상 목록 — 따로 내보내기                                                                         ['SPHILATZ_festivarena-2014_live-cd1.txt', 'SPHILATZ_festivarena-2014_live-cd.txt', 'SPHILATZ_festivarena-2014_video.txt']`
- `PASS  곡 카드(青い車): FESTIVARENA 보너스 = CD 트랙 직접 링크 「デラックスエディション · LIVE CD 2 · Track 10 · Bonus Track」 · NEW MIKKE = 영상 카드 + CD 1 Track 15 보조 링크(카드 중복 없음)  [['festivarena-2014/index.html#cd2-10', 'Live Video · 2014.07.09 · 日本武道館 · デラックスエディション · LIVE CD 2 · Track 10 · Bonus Track · 5:17', []], ['new-mikke-2021/index.html#v1-15', 'Live Video · 2021.06.19 · ぴあアリーナMM · 본편 15', ['new-mikke-2021/index.html#cd1-15 CD같은 녹음 · 初回限定盤 · LIVE CD 1 · Track 15 · 5:06']]]`
- `PASS  입장 SE(SUGINAMI MELODY)는 곡의 「라이브·영상 수록」 카드로 만들지 않음(연주 녹음이 아님)                                                                                     0`
- `PASS  LIVE CD로 바뀐 옛 미확인 문구 없음(디스크 번호 미확인·2CD 내용 미확인 등)                                                                                                 []`
- `PASS  디스크별 재생 시간 15건 = 트랙별 시간 합계(MM:SS)                                                                                                                []`
- `PASS  트랙 185개 전부 재생 시간(초 정수 · MM:SS 표시) · 전체 48370초                                                                                                    []`
- `PASS  운영자 입력 데이터(연구본 전용)는 공개본에 없음`
- `PASS  작품별 재생 시간 분리(본편 공연곡 + 보너스 + 입장 SE = 합계) · 보너스 6곡 · SE 2개`
- `PASS  입장 SE: 醒めない CD 1-01(1:38, 파일 태그 イントロ) · THIRTY CD 1-01(1:27, Opening SE) — 독립 트랙, 공연 녹음 아님`
- `PASS  외부 재생 시간 따로 보존(とげまる 40:39·44:26 / 猫ちぐら 50:21·40:30 / NEW MIKKE 66:59·53:21) — 소장 합계를 바꾸지 않음`
- `PASS  LIVE CD 공연 12건: 근거에 공식 부클릿 확인 추가 · 날짜·공연장 그대로(ゲネプロ 녹음일은 여전히 없음)`
- `PASS  LIVE CD 화면: CD 머리 「NN Tracks · MM:SS」 · 트랙별 재생 시간 185개 = 데이터                                                                                     []`
- `PASS  재생 시간 열: 오른쪽 끝 정렬(곡명 칸과 겹치지 않음)                                                                                                                  []`
- `PASS  모바일 320px: LIVE CD 재생 시간 열 화면 안 · 가로 넘침 없음                                                                                                       [0, True]`
- `PASS  모바일 390px: LIVE CD 재생 시간 열 화면 안 · 가로 넘침 없음                                                                                                       [0, True]`
- `PASS  옛 앵커 호환: 醒めない cd1-se → cd1-01 · cd1-o01 → cd1-02 · cd1-o12 → cd1-13 / THIRTY cd1-o16 → cd1-17 · cd-26 → cd2-10                                   ['cd1-01', 'cd1-02', 'cd1-13', 'cd1-01', 'cd1-02', 'cd1-17', 'cd2-10', 'cd2-11']`
- `PASS  재생 시간 포함 TXT(SPHILATZ_<slug>_live-cd_duration.txt): 곡 줄 + 탭 + MM:SS · 합계 줄 / 기본 목록에는 시간 없음                                                       SPHILATZ_samenai-2016_live-cd_duration.txt`
- `PASS  NEW MIKKE CD 2-12 ブービー 2:52 · CD 2 = 12 Tracks · 53:18                                                                                           ['2:52', '12 Tracks · 53:18']`
- `PASS  곡 카드: 醒めない·THIRTY CD 1 곡 28개가 새 트랙 번호(02~)·재생 시간으로 연결 · 카드 441장 그대로                                                                              []`
- `PASS  LIVE CD 근거 표기: 정식 발매 실물 음반 확인 · 원본 CD 직접 추출 · 공식 부클릿 확인(절 단위 한 번)`

## 실패 항목

- 공개용: 없음
- 연구용: 없음

## v6.0.3에서 더한 시험(v603)

- 데이터: 디스크별 재생 시간 15건 = 트랙 합계(기대값 15건 고정), 185트랙 전부 초 정수·MM:SS, 전체 48370초, 본편+보너스+SE = 합계, 입장 SE 2건(번호 01·길이·파일 태그·공연 녹음 없음), 외부 재생 시간 6건 보존·차이, LIVE CD 공연 12건 부클릿 근거·날짜 유지.
- 운영자 입력 대조(연구본): 입력 JSON과 184건 일치, 1건(NEW MIKKE CD 2-12)만 스크린샷 값으로 정정된 것을 확인. 공개본: 운영자 입력 자료가 없음을 확인.
- 화면: CD 머리 「NN Tracks · MM:SS」, 트랙별 재생 시간 185개 = 데이터, 재생 시간 열 오른쪽 끝 정렬·곡명과 겹치지 않음, 모바일 320·390px 화면 안·가로 넘침 없음, NEW MIKKE ブービー 2:52·CD 2 53:18.
- 옛 앵커: 醒めない cd1-se → cd1-01 · cd1-o01 → cd1-02 · cd1-o12 → cd1-13, THIRTY cd1-o16 → cd1-17 · cd-26 → cd2-10.
- 내보내기: 재생 시간 포함 TXT(파일 이름·탭+MM:SS·합계 줄), 기본 목록에는 시간 없음, 입장 SE 줄 `01 SUGINAMI MELODY（入場SE）`(Live at 없음).
- 곡 카드: 醒めない·THIRTY CD 1의 28곡 모두 새 트랙 번호(02~)·재생 시간 보조 링크, 카드 441장 그대로. 근거 표기는 절 단위.
- v602 시험 갱신: 번호 판정(15장 확정·SE 01), 내보내기 기대 줄(02 みなと · 01 SUGINAMI MELODY（入場SE）), 전체 LIVE CD 번호 상한 = 트랙 수, CD 머리 「17 Tracks · 74:14」, 옛 앵커 목록에 cd1-se·cd1-oNN.
- 데이터 재생성 동일성: `make_live60.py`를 다시 돌려 `data/live/spitz.json`이 바이트 단위로 같음.

## v6.0.3 작업 중 고친 것

- 입력 데이터 1건 정정(스크린샷 대조): NEW MIKKE CD 2-12 ブービー 4:52 → 2:52.
- 외부 재생 시간 메모 중복 표기(「외부 표기 44:26 … 외부 표기 44:26은」) 정리, 재생 시간 합계에서 0인 분류 생략.
- 최종 패키지는 시험한 빌드와 페이지·데이터·자산이 같음(문서 폴더 제외 SHA-256 비교).

## 기존 저장소

- HEAD 1760364 · 커밋 19개 · 작업 트리 변경 0건 (수정하지 않음)

## 시험하지 않은 것

- YouTube 영상 실제 재생(oEmbed 업로더 확인까지만) · 실제 Safari/Firefox · 화면 낭독기 실사용 · 클립보드 복사의 실제 붙여넣기(헤드리스에서는 권한 상태에 따라 실패 문구가 나올 수 있어 버튼 동작·TXT 저장만 확인)

원본 출력: `docs/research/v60/test_results_v603/`
