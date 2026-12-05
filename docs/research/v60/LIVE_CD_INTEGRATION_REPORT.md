# LIVE_CD_INTEGRATION_REPORT (v6.0.3, 2026-12-05)

v6.0.2에서 만든 LIVE CD 구조(`videos[].cds`, 판별 `editions[].discs`)를 그대로 두고, 운영자 직접 검증 1차 자료로 번호·재생 시간·근거를 보정했다.

## 1. 데이터(v6.0.3)

- 트랙: `duration`(초 정수) · `durationText`(MM:SS) · SE `independentTrack: true`·`fileTitle`·`titleSource` · 옛 ID `legacyTrackIds` · 옛 앵커 `legacy` · 정정 기록 `durationFix`.
- CD: `numbering` 15장 모두 `confirmed`, `trackCount` 확정, `durationTotal`·`runtime`(합계)·`runtimeBasis`·`durationMain`·`durationBonus`·`durationSE`, 외부 시간 `runtimeExternal`·`runtimeDiff`, `verifiedEdition`(실물 확인 판), `evidence`(실물 근거)·`externalEvidence`(v6.0.2 외부 근거 보존).
- 묶음(`cdSet`): `durationTotal`·`runtime`(H:MM:SS)·분류별 합계·`resolved`(해결 기록)·`verifiedEdition`.
- 공연: LIVE CD 곡이 있는 12건의 `evidence`에 `booklet`(공식 부클릿 확인 — 운영자) 추가 · `bookletVerified`. 날짜·공연장 값은 바뀌지 않음.
- 공연 녹음 325건·곡 카드 441장 그대로(SE·재생 시간 추가로 늘어난 기록 없음).

## 2. 화면

- CD 탭·머리: 「LIVE CD 1 · 13 Tracks · 51:57」 형식. 절 머리: 「2장 · 25 Tracks · 1:43:43」.
- 트랙 목록 오른쪽에 재생 시간 열(고정폭 숫자, 오른쪽 정렬 — 모바일도 화면 안).
- 근거는 절 단위 한 번: 「정식 발매 실물 음반 확인 — 원본 CD 직접 추출 · 공식 부클릿 확인(운영자 직접 검증)」 + 실물 확인 판. CD마다 짧은 근거 한 줄(외부 대조 출처).
- 재생 시간 줄: 합계 + 「트랙별 표시 시간 합계」 + 외부 표기·차이(있을 때).
- 입장 SE 줄: 「입장 SE」 태그, 연주곡이 아님, 이름 출처·소장 파일 태그.

## 3. 내보내기

- 파일 이름용 목록(CD별·LIVE CD 전체·세트리스트 전체): 형식 그대로 `01 曲名 [Live at 会場, YYYY／MM／DD]` — 재생 시간을 넣지 않는다. 입장 SE는 `01 SUGINAMI MELODY（入場SE）`(Live at 없음). 醒めない·THIRTY CD 1은 SE 포함 실제 번호(곡은 02부터).
- 새 「재생 시간 포함 복사·TXT」(`SPHILATZ_<slug>_live-cd_duration.txt`): 같은 줄 끝에 탭 + MM:SS, CD 머리에 트랙 수·합계, 끝에 분류별 합계.

## 4. 곡 카드

- CD 보조 링크: 「같은 녹음 · 初回限定盤 · LIVE CD 1 · Track 02 · 4:36」 — 새 번호·재생 시간. 醒めない·THIRTY CD 1의 28곡 링크를 모두 시험으로 확인. CD 전용 보너스 카드도 재생 시간 표시.

## 5. 보존

- 페이지 100개·URL·앵커(옛 앵커 포함)·가사·번역·공식 영상·재킷·디자인·글꼴·라이트/다크·모바일·공개/연구 분리. 운영자 제공 스크린샷·JSON·CSV는 연구본 `_private/research_inputs/v603/`에만.
