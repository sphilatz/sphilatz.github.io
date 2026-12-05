# MISSING_LYRICS_CHECKLIST — 가사·발음·번역 자료가 필요한 곡 (v5.6)

> SPHILATZ MUSIC ARCHIVE · STEP 06A.1 (v5.6) · 2026-12-05 · 연구용 문서(공개 패키지 제외). 숫자는 `_work56/stats56.json`(tools56/stats56.py)에서 계산한 값이다.

고유 곡 278곡 중 가사 레코드가 있는 곡 271곡, 연주곡·스캣 3곡, **가사 자료 없음 4곡**.

## A. 가사 자료가 전혀 없는 곡 (원문부터 필요)

| 곡 | home | 비고 |
|---|---|---|
| アケホノ | single-46 | 싱글에만 수록 |
| 悪役 | single-42 | 싱글에만 수록 |
| 猫ちぐら | single-43 | 배신 싱글 표제곡 — 『CYCLE HIT PLAYLIST』에 수록 |
| 祈りはきっと | single-46 | 싱글에만 수록 |

## B. 원문은 있고 발음·번역이 없는 곡

| 음반 | 앵커 | 곡 | 발음·번역이 연결된 줄 / 전체 | 필요한 자료 |
|---|---|---|---|---|
| CYCLE HIT 2006-2017 | track-13 | ヘビーメロウ | 0 / 20 | 전체 한글 발음·한국어 번역 |
| CYCLE HIT 2006-2017 | track-14 | 歌ウサギ | 0 / 24 | 전체 한글 발음·한국어 번역 |
| CYCLE HIT 2006-2017 | track-15 | 1987→ | 0 / 13 | 전체 한글 발음·한국어 번역 |

v5.6.1 완료: 「めざめ (空も飛べるはず)」·「夢追い虫 (early version)」 — 사용자 제공 3줄 1조 번역본으로 원문·발음·번역 전 줄 반영(초기판 레코드, 원문 전용 TXT는 `alt.jaOnly`로 보존).

## C. 번역 검토가 필요한 곡
새 최종판 48곡(926줄) 모두 번역 줄 단위 검토 전(`ko: not-reviewed`). 곡 목록은 `NON_STUDIO_LYRICS_REVIEW_REPORT.md` §3.

## D. 원음 확인이 필요한 발음 메모 (pA 14건)
결정 파일 `data/lyrics/review/spitz/{kachofugetsu,iroirogoromo,orutana,aurora}.txt`의 `pA` 항목. 음원을 들어 읽기를 확정해야 한다.

## 받는 방법
원문·발음·번역 3줄 1조 TXT(기존 번역본과 같은 형식)를 주면 `_private/lyrics_sources/spitz/v56/`에 넣고 `python3 tools/lyrics_import56.py`로 다시 만든다. 일치 줄 대조·발음 표기 통일이 자동 적용된다.
