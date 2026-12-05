# SONG_RELATION_AUDIT — 공통 곡 데이터 점검 (v5.6)

> SPHILATZ MUSIC ARCHIVE · STEP 06A.1 (v5.6) · 2026-12-05 · 연구용 문서(공개 패키지 제외). 숫자는 `_work56/stats56.json`(tools56/stats56.py)에서 계산한 값이다.

## 1. 데이터 모델
`data/songs/spitz.json`(생성: `tools/songs_build.py`) — 곡 하나에 다음이 모인다.

| 층 | 어디에 | 내용 |
|---|---|---|
| Song | `songs[].id` · `title` | 곡 ID(정규화 제목). 같은 곡은 한 레코드 |
| Track Appearance | `songs[].appearances[]` | 음반·디스크·트랙(앵커)·판·버전 표기·발매일. 보너스는 `bonus-NN`, BOX는 `dN-track-NN` |
| Single 수록 | `songs[].singles[]` | 싱글 번호·트랙·역할(표제·양A·C/W)·버전 표기·배신 여부 |
| Home | `songs[].home` | 가사·해설·영상을 두는 대표 위치 하나. 우선순위 정규 > 스페셜 > EP > CYCLE HIT > 기타 > 싱글(BOX·플레이리스트·RECYCLE은 home 후보 제외, 『花鳥風月+』·인디즈·99ep은 후순위) |
| Recording / Mix | `songs[].versions[]`(overrides) · `appearances[].version` | 자료로 확인한 버전 차이만 비교표에. 버전 표기 없는 곳은 같은 음원이라고 **단정하지 않는다** |
| Lyrics Version | `songs[].lyricsVersions[]` · `data/lyrics/spitz/*.json` | 다른 가사 판본(めざめ·夢追い虫 early). 같은 가사는 한 벌만 두고 다른 음반은 `ref`로 가리킨다 |
| Translation Version | 가사 레코드의 `alt.txt`·`alt.site`·`alt.kachofugetsu-plus` | 표시본(`stanzas`)과 다른 번역·발음 판본을 보관 |
| Release / Edition | `data/releases/spitz/*.json` · `data/spitz-discography.json` editions | 판별 품번·보너스·재킷 |
| Artwork | `data/covers/spitz-covers.json` | 재킷 61장 원본 관리 |
| Media | `data/videos/spitz.json` | 공식 영상(곡 home 앵커에 연결) |

## 2. 집계

| 항목 | 값 |
|---|---|
| 고유 곡 | **278곡** |
| 음반 수록 항목(appearances, 보너스·BOX·플레이리스트 포함) | 452 |
| 싱글 수록 항목 | 98 |
| 수록곡 항목 합계 | **550** |
| 버전 표기 기준 녹음 구분 | 306 (곡 ID × 버전 표기 조합. 같은 표기 안의 실제 음원 차이는 모름) |
| 버전 표기가 2가지 이상인 곡 | 24곡 |
| home 종류 | 음반 274 · 싱글 4 |
| 크레딧 보충(overrides) | 26곡 — 『おるたな』 14곡(커버 원작자 포함), CYCLE HIT 수록 4곡, 신곡 3곡, 『オーロラ…』 5곡(편곡 長谷川智樹 with スピッツ) |

## 3. 별칭(같은 곡으로 묶은 다른 제목)

| 표기 | 곡 | 버전 |
|---|---|---|
| めざめ | 空も飛べるはず | めざめ (데모) |
| 夢追い虫 (early version) | 夢追い虫 | early version |
| メモリーズ・カスタム | メモリーズ | メモリーズ・カスタム (재편곡) |
| 14番目の月(おるたな Mix) | 14番目の月 | おるたな Mix |
| 惑星(ほし)のかけら | 惑星のかけら | — |

## 4. 수록 위치가 많은 곡 (상위 25)

| 곡 | 음반 수록 | 싱글 | home |
|---|---|---|---|
| ヒバリのこころ | 6 | 1 | spitz#track-12 |
| 空も飛べるはず | 6 | 1 | sora-no-tobikata#track-03 |
| 君が思い出になる前に | 5 | 1 | crispy#track-04 |
| 夢じゃない | 5 | 1 | crispy#track-06 |
| スパイダー | 5 | 1 | sora-no-tobikata#track-02 |
| 青い車 | 5 | 1 | sora-no-tobikata#track-10 |
| 涙がキラリ☆ | 5 | 1 | hachimitsu#track-02 |
| ロビンソン | 5 | 1 | hachimitsu#track-08 |
| 渚 | 5 | 1 | indigo-chiheisen#track-04 |
| チェリー | 5 | 1 | indigo-chiheisen#track-12 |
| 冷たい頬 | 5 | 1 | fake-fur#track-03 |
| 運命の人 | 5 | 1 | fake-fur#track-04 |
| 楓 | 5 | 1 | fake-fur#track-06 |
| スカーレット | 5 | 1 | fake-fur#track-11 |
| メモリーズ | 5 | 1 | hayabusa#track-11 |
| シロクマ | 4 | 2 | togemaru#track-03 |
| つぐみ | 4 | 2 | togemaru#track-05 |
| 流れ星 | 5 | 1 | kachofugetsu#track-01 |
| 夢追い虫 | 5 | 1 | iroirogoromo#track-13 |
| 夏の魔物 | 4 | 1 | spitz#track-10 |
| 魔女旅に出る | 4 | 1 | namae-wo-tsukete-yaru#track-11 |
| 惑星のかけら | 4 | 1 | hoshi-no-kakera#track-01 |
| 日なたの窓に憧れて | 4 | 1 | hoshi-no-kakera#track-09 |
| 裸のままで | 4 | 1 | crispy#track-03 |
| 愛のことば | 4 | 1 | hachimitsu#track-05 |

## 5. 점검 결과
- 같은 곡이 다른 ID로 갈라진 사례: 작업 중 「めざめ」가 별도 곡으로 잡힌 것을 발견해 「空も飛べるはず」의 데모 판본으로 고쳤다(릴리스 데이터의 `song` 값 수정). 그 밖에 제목 정규화 충돌은 별칭 5건으로 처리.
- 「ヒバリのこころ」 인디즈판(1990)과 메이저 데뷔 싱글(1991)은 **같은 곡 ID**(같은 곡), 다른 음원으로 구분 — 인디즈 미니 앨범 페이지와 1st 싱글 페이지는 별개다.
- 「魚」: 『99ep』와 『色色衣』 모두 버전 표기 없음 → 같은 곡 ID, 같은 음원이라고 단정하지 않음(보류, `TRACK_VERSION_AUDIT.md`).
- 정규 앨범 18장의 곡 앵커·크레딧·가사 데이터는 그대로이며, 곡 데이터는 앵커를 **읽기만** 한다.
