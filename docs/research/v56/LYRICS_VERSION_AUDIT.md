# LYRICS_VERSION_AUDIT — 가사 판본 (v5.6)

> SPHILATZ MUSIC ARCHIVE · STEP 06A.1 (v5.6) · 2026-12-05 · 연구용 문서(공개 패키지 제외). 숫자는 `_work56/stats56.json`(tools56/stats56.py)에서 계산한 값이다.

## 1. 판본 층
| 층 | 데이터 | 설명 |
|---|---|---|
| 표시본 `stanzas` | `edition: final` | 정규 18장: v5.5 교차 검토 최종 통합판. 새 음반: 번역본 TXT + 발음 표기 통일 + 결정 파일 |
| 표시본 `stanzas` | `edition: source` | 원문 전용(「ヘビーメロウ」·「歌ウサギ」·「1987→」) |
| `alt.jaOnly` / `alt.txt` | 초기판 2곡(v5.6.1) | 원문 전용 TXT 원본과 3줄 1조 번역본 원본을 모두 보존. 표시본은 번역본 + 발음 표기 통일 |
| `alt.site` / `alt.txt` | 정규 18장 | 기존 홈페이지 판본·첨부 TXT 판본 원본 보존 |
| `alt.txt` | 새 음반 | TXT 원본(발음 통일 전) 보존 |
| `alt.kachofugetsu-plus` | 1집 track-12, 2집 track-10 | 인디즈판 TXT(같은 원문) — 대체 판본 |

## 2. 다른 가사 판본(lyricsVersions)

| 곡 | 판본 | 위치 | 표시 판 | 데이터 | 페이지 |
|---|---|---|---|---|---|
| 空も飛べるはず | めざめ (데모) | cyclehit-1991-1997#bonus-01 | final | 원문 17줄 · 정식판 발음·번역과 같은 줄 12 · 새 줄 5 | 「가사 버전 비교」 — 초기판 ↔ 정식판 양방향 링크 |
| 夢追い虫 | early version | cyclehit-1997-2005#bonus-01 | final | 원문 17줄 · 정식판 발음·번역과 같은 줄 16 · 새 줄 1 | 「가사 버전 비교」 — 초기판 ↔ 정식판 양방향 링크 |

가사 차이 비교 전체는 `LYRICS_VERSION_COMPARISON.md`. 데모·초기판의 녹음 차이는 확인하지 않았다(청취 없음). 정식판 가사 데이터(『空の飛び方』 「空も飛べるはず」·『色色衣』 「夢追い虫」)는 바꾸지 않았다.

## 3. 같은 원문을 공유하는 판(대체 판본 보관)

| 파일 | 앵커 | 곡 | 보관 판본 |
|---|---|---|---|
| namae-wo-tsukete-yaru | track-10 | 恋のうた | site, txt, kachofugetsu-plus |
| spitz | track-12 | ヒバリのこころ | site, txt, kachofugetsu-plus |

## 4. 정규 앨범 최종판 불변 확인
정규 앨범 18장 가사 데이터의 표시본(`stanzas`)은 이번 작업 전후 0줄 변경(가져오기 도구가 비교 확인). 바뀐 것은 `alt.kachofugetsu-plus` 추가 2곡뿐.
