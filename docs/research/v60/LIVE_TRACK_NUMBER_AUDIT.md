# LIVE_TRACK_NUMBER_AUDIT — LIVE CD 디스크별 트랙 번호 (v6.0.1)

구분해 관리하는 번호: **Disc Number**(몇 번째 CD) · **Disc Track Number**(그 CD 안의 번호, `discTrack`) · **전체 연속 번호**(작품 전체 수록곡 순서, `seq`) · **내부 번호**(`no`, 앵커 `cd-NN`의 기준 — 바꾸지 않음) · **영상 본편 트랙 번호**(영상 디스크의 `no`) · **특전 여부**(`bonus`).

v6.0은 특전 음원을 본편 다음 연속 번호(26·27 등)로 표시했다. v6.0.1은 화면·복사·TXT 모두 실제 CD 트랙 번호(운영자 검증)를 쓰고, 연속 번호는 보조 표기로만 남긴다.

| 작품 | 곡 | 녹음 | Disc | Disc Track | 전체 연속 | 내부 no / 앵커 | 특전 |
|---|---|---|---|---|---|---|---|
| THE GREAT JAMBOREE 2014 "FESTIVARENA" 日本武道館 | 不思議 | 2014／07／09 日本武道館 | 미확인 | 09 | 26 | 26 / `cd-26` | 예 |
| THE GREAT JAMBOREE 2014 "FESTIVARENA" 日本武道館 | 青い車 | 2014／07／09 日本武道館 | 미확인 | 10 | 27 | 27 / `cd-27` | 예 |
| SPITZ 30th ANNIVERSARY TOUR "THIRTY30FIFTY50" | ハチの針 | 2017／08／23 横浜アリーナ | 미확인 | 10 | 26 | 26 / `cd-26` | 예 |
| SPITZ 30th ANNIVERSARY TOUR "THIRTY30FIFTY50" | 恋のうた | 2017／08／23 横浜アリーナ | 미확인 | 11 | 27 | 27 / `cd-27` | 예 |
| SPITZ JAMBOREE TOUR 2021 "NEW MIKKE" | 花と虫 | 녹음일 미확인 小平市民文化会館 | 미확인 | 11 | 27 | 27 / `cd-27` | 예 |
| SPITZ JAMBOREE TOUR 2021 "NEW MIKKE" | ブービー | 녹음일 미확인 小平市民文化会館 | 미확인 | 12 | 28 | 28 / `cd-28` | 예 |

## 디스크 구성 확인

- 공식 영상 페이지(video-15·17·19, 2026-12-05 재열람): LIVE CD를 디스크 구분 없이 한 목록으로 적고, 특전곡에는 트랙 번호가 없다(FESTIVARENA 「別日収録·합계 27곡」, THIRTY 「2017.8.23 at 横浜アリーナ」, NEW MIKKE 「ホール公演ゲネプロ音源 ＠小平市民文化会館」).
- 판매처·데이터베이스 검색으로도 디스크별 곡 목록을 찾지 못했다.
- 그래서 특전곡의 CD 트랙 번호는 운영자 검증 값으로 보존하고, **디스크 번호와 본편 곡들의 CD 트랙 번호는 만들지 않았다**. 본편 곡은 영상 본편 번호(01~)로만 표시하며 CD 번호로 표시하지 않는다.
- 영상 디스크 번호(본편 01~, 앙코르 EN 표기)는 공식 표기 그대로다.

## 시험

- 화면: FESTIVARENA `#cd-26`·`#cd-27`이 「09」「10」으로 표시되고 보조 줄에 「전체 연속 26/27번째 · 디스크 번호 미확인」.
- 복사·TXT: `09 不思議 [Live at 日本武道館, 2014／07／09]` 등 6줄이 운영자 제공 형식과 같다(TEST_REPORT_v6.0.1).

<!-- v6.0.2 --> start
## v6.0.2 — 디스크별 실제 번호

v6.0.1의 「CD 트랙 번호(운영자 검증) · 디스크 번호 미확인」을 디스크 단위로 바꿨다.

| 작품 | 곡 | v6.0.1 | v6.0.2 | 전체 연속(보조) |
|---|---|---|---|---|
| festivarena-2014 | 不思議 | CD 트랙 09 · 디스크 미확인 | LIVE CD 2 Track 09 | 26 |
| festivarena-2014 | 青い車 | CD 트랙 10 · 디스크 미확인 | LIVE CD 2 Track 10 | 27 |
| thirty30fifty50 | ハチの針 | CD 트랙 10 · 디스크 미확인 | LIVE CD 2 Track 10 | 26 |
| thirty30fifty50 | 恋のうた | CD 트랙 11 · 디스크 미확인 | LIVE CD 2 Track 11 | 27 |
| new-mikke-2021 | 花と虫 | CD 트랙 11 · 디스크 미확인 | LIVE CD 2 Track 11 | 27 |
| new-mikke-2021 | ブービー | CD 트랙 12 · 디스크 미확인 | LIVE CD 2 Track 12 | 28 |

- 이제 모든 LIVE CD 곡에 디스크 번호가 붙는다(15장). 디스크 안 번호는 13장 확정, 醒めない·THIRTY CD 1은 입장 SE 충돌로 곡순만.
- 관리하는 번호(서로 섞지 않음): Package Disc Number(`editions[].discs[].pos`/`printed`) · Media Type · Media-specific Disc Number(`cds[].mediaNo`) · Disc Track Number(`discTrack`) · 전체 연속 번호(`seq`) · Track ID(`trackId`) · 영상 본편 번호(영상 항목 `no`/`label`) · 앙코르 번호(`encore`).
- 실제 공연 순서는 영상·CD 수록 순서와 따로 다루며 이번 자료로 확정하지 않았다.
<!-- v6.0.2 --> end

<!-- v6.0.3 --> start
## v6.0.3 — SE 포함 실제 번호 확정

- 15장 모두 디스크마다 01부터 실제 번호 확정. 醒めない·THIRTY CD 1은 입장 SE가 01이고 곡은 02부터(v6.0.2의 괄호 곡순 (1)~(n)을 대체).
- 전체 연속 번호(`seq`)는 곡만 센다(SE 제외) — FESTIVARENA·THIRTY 보너스 「전체 연속 26·27」 그대로.
- 옛 앵커 `cd1-se`·`cd1-oNN`은 새 트랙(`cd1-01`·`cd1-(NN+1)`) 안에 남겼다. 전체 대응표는 `LIVE_CD_DISC_TRACK_AUDIT.md` 4절.
<!-- v6.0.3 --> end
