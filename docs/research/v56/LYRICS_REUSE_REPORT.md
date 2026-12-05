# LYRICS_REUSE_REPORT — 가사 재사용(중복 없는 공유) (v5.6)

> SPHILATZ MUSIC ARCHIVE · STEP 06A.1 (v5.6) · 2026-12-05 · 연구용 문서(공개 패키지 제외). 숫자는 `_work56/stats56.json`(tools56/stats56.py)에서 계산한 값이다.

## 1. 원칙
같은 가사는 **한 벌만** 둔다. 다른 음반의 같은 곡은 `status: ref`로 원본(파일·앵커)을 가리키고, 페이지는 빌드 때 원본을 읽어 카드를 만든다. 원본을 고치면 모든 페이지가 함께 바뀐다.

## 2. 집계

| 항목 | 값 |
|---|---|
| 고유 가사 레코드 | **274** (정규 221 + 새 최종판 48 + 초기판 2 + 원문판 3) |
| 참조(ref) | **15** |
| 연구용 빌드 카드 표시 | 정규 221 · 새 음반 68 · 싱글 85 · 견본 1 |
| 재사용 표시(참조 카드 + 싱글 카드) | 100 |
| 컴필레이션(CYCLE HIT·BOX·플레이리스트·RECYCLE) | 가사 카드 없이 home 곡 항목으로 링크(새 판본 곡 제외) |

## 3. 참조 목록

| 파일 | 앵커 | → 원본 |
|---|---|---|
| kachofugetsu-plus | track-01 | kachofugetsu#track-01 |
| kachofugetsu-plus | track-02 | kachofugetsu#track-02 |
| kachofugetsu-plus | track-03 | kachofugetsu#track-03 |
| kachofugetsu-plus | track-04 | kachofugetsu#track-04 |
| kachofugetsu-plus | track-05 | kachofugetsu#track-05 |
| kachofugetsu-plus | track-06 | kachofugetsu#track-06 |
| kachofugetsu-plus | track-07 | kachofugetsu#track-07 |
| kachofugetsu-plus | track-08 | kachofugetsu#track-08 |
| kachofugetsu-plus | track-09 | kachofugetsu#track-09 |
| kachofugetsu-plus | track-10 | kachofugetsu#track-10 |
| kachofugetsu-plus | track-11 | kachofugetsu#track-11 |
| kachofugetsu-plus | track-12 | spitz#track-12 |
| kachofugetsu-plus | track-13 | kachofugetsu#track-13 |
| kachofugetsu-plus | track-15 | namae-wo-tsukete-yaru#track-10 |
| kachofugetsu-plus | track-16 | kachofugetsu#track-12 |

## 4. 싱글 페이지
싱글 곡 중 버전 표기가 없고 home이 음반인 곡은 연구용 빌드에서 home 가사를 같은 데이터로 다시 보여 준다(카드 ID `lyrics-single-NN-track-NN`). 버전 표기가 있는 곡(라이브·리믹스 등)은 가사 카드를 붙이지 않고 home 링크만 둔다.
