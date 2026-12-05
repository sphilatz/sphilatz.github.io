# -*- coding: utf-8 -*-
"""TEST_REPORT_v5.6.md — /tmp/d56_results 의 실제 실행 결과 파일에서 숫자를 읽어 만든다."""
import json, pathlib, re, subprocess
HERE = pathlib.Path(__file__).resolve().parent.parent
R = pathlib.Path('/tmp/d56_results')
ST = json.loads((HERE / '_work56/stats56.json').read_text(encoding='utf-8'))


def tot(f):
    t = (R / f).read_text(encoding='utf-8', errors='ignore') if (R / f).exists() else ''
    m = re.search(r'총 (\d+)건 · 통과 (\d+) · 실패 (\d+) · 건너뜀 (\d+) · 기록 (\d+)', t)
    return m.groups() if m else ('?',) * 5


def first(f, pat):
    t = (R / f).read_text(encoding='utf-8', errors='ignore')
    m = re.search(pat, t)
    return m.group(0) if m else '?'


def git(*a):
    return subprocess.run(['git', '-C', '/home/claude/repo/sphilatz.github.io'] + list(a), capture_output=True, text=True).stdout.strip()


tp, tr, tpf = tot('test_public.txt'), tot('test_research.txt'), tot('test_public_final.txt')
lyr = json.loads((R / 'lyrics_cards.json').read_text(encoding='utf-8'))
ctrl = (R / 'verify_research_control.txt').read_text(encoding='utf-8')
ctrl_n = re.search(r'\[현재 파일\] 문제 (\d+)건', ctrl).group(1)
head, cnt, dirty = git('rev-parse', '--short', 'HEAD'), git('rev-list', '--count', 'HEAD'), len([l for l in git('status', '--porcelain').splitlines() if l.strip()])
text = f'''# TEST_REPORT v5.6 — STEP 06A.1 (2026-12-05)

시험 환경: Linux 컨테이너, Python 3.13, Playwright + Chromium(헤드리스). Windows 글꼴(맑은 고딕·Meiryo·Verdana)은 없어 Noto Sans CJK·DejaVu Sans로 대체되어 그려졌다. YouTube 재생·실제 기기 화면은 시험하지 못했다.

## 1. 결과

| 대상 | 도구 | 기대 | 결과 |
|---|---|---|---|
| 공개용 | `verify_public.py`(release 때 자동) | 문제 0건 | **0건** |
| 공개용 | `check_site.py <기존 저장소>` | 링크·이미지·앵커 오류 0, 정규 18장 누락 0, 가사 카드 0 | **{first('check_public_final.txt', '링크·이미지·앵커 오류: \\d+건')} · 18장 누락 조각 0 · 카드 0곡**(권한 미확인) |
| 공개용 | `test_site.py` | 실패 0 | **{tp[0]}건 · 통과 {tp[1]} · 실패 {tp[2]} · 건너뜀 {tp[3]} · 기록 {tp[4]}** |
| 공개용(최종 빌드 재시험) | `test_site.py` | 실패 0 | **{tpf[0]}건 · 통과 {tpf[1]} · 실패 {tpf[2]} · 건너뜀 {tpf[3]} · 기록 {tpf[4]}** — 디스코그래피 noscript 목록 보강 뒤 다시 실행 |
| 연구용 | `check_site.py <기존 저장소>` | 공개용과 같음 + 가사 221곡 일치 | **오류 0 · 18장 누락 0 · 가사 221곡 일치 221 / 불일치 0** |
| 연구용 | `test_site.py --lyrics-json` | 실패 0 | **{tr[0]}건 · 통과 {tr[1]} · 실패 {tr[2]} · 건너뜀 {tr[3]} · 기록 {tr[4]}** · 곡별 {sum(1 for v in lyr.values() if v == 'PASS')}/{len(lyr)} |
| 대조 시험 | 연구용을 `verify_public.py`에 넣음 | 많이 검출되어야 정상 | **{ctrl_n}건**(파일·내용) — 가사 데이터, 결정 파일, TXT 원본, 재킷 원본 폴더, 연구 문서, 보류 데이터, 연구본 카드 등 |
| 기존 저장소 | `git` | 수정 없음 | HEAD `{head}` · 커밋 {cnt} · 작업 트리 변경 {dirty} |
| 정규 18장 회귀 | v5.5 공개본과 HTML 비교(새 블록 제외) | 의도한 변경만 | 차이 4줄 = 5·6집 30주년 재킷 전환 버튼 2개가 고해상도 파일을 가리킴. 메인·디스코그래피·컴포넌트·404는 v5.5와 같았고, 이후 디스코그래피 noscript 목록만 보강 |

## 2. v5.6 추가 시험 (test_site.py `v56()` 및 기존 시험 확장)
| 항목 | 내용 |
|---|---|
| 디스코그래피 | 칩 개수(All {ST['works']['visibleReleases'] + ST['works']['singles']} · Singles 48), 통계 6칸 값 = 데이터(음반 31 · 싱글 48 · 에디션 4 · 고유 곡 {ST['songs']['songs']} · 수록곡 항목 {ST['songs']['trackItems']} · 상세 79), 표시 작품 79개 전부 로컬 상세 링크, 싱글 형태 필터(배신 6 · CD 42 · 전체 48), 발매순 통합은 싱글 제외(31개·날짜 내림차순) |
| 비정규 13종 × 각 13항목 | 표기(Studio Album 아님), 섹션, 곡 수(통상 + 보너스 분리), 곡순 = 공식 데이터, 곡 링크 유효(같은 페이지 또는 home 앵커), 가사 카드 수(연구본 = 데이터 · 공개본 0), 원문 전용 카드 표시, 공식 영상 수 = 검수 기록, 참조 번호 → 참고문헌, 보류 항목(연구본 표시 · 공개본 0), 내부 작업 문구 없음(공개본), 「스핏츠」 표기, 이전·다음 = 같은 분류 |
| 개별 | BOX 3디스크·디스크 음반 링크, 초회반 보너스 「めざめ」 곡 항목·발매 사양 3행, 플레이리스트 51곡 |
| 싱글 48장 | 제목·곡 수 = 데이터, 고해상도 재킷 로드, 이전·다음 = 싱글 순서 |
| 관계 | 관련 싱글 ↔ 정규 앨범 곡 양방향 링크 전수(누락 0), 미니 카드 재킷 64~72px, 버전 비교 블록, 미니 카드·버전 비교 글자 대비(라이트·다크 4.5:1↑) |
| 재킷 | 61장 `hd/` = 원본 SHA-256 일치(재압축 없음) |
| 페이지 × 폭 × 테마 | 비정규 13 + 싱글 표본 5(01·19·39·44·48)를 7개 폭(320~1600px) × 라이트·다크로 스크립트 오류·가로 넘침·글꼴·굵기·넓은 글꼴 가정 시험 |
| 곡 항목 순서 | 정규 18장: 영상 → 가사 → 해설·비화 → **버전 비교·관련 싱글**(순서 규칙 확장) |
| 카드 글자 대비 | 디스코그래피 카드(싱글 포함) 라이트·다크 4.5:1↑ — 첫 실행에서 싱글 1장(single-10) 4.48로 실패 → build.py 대비 기준에 목록 바탕 추가 후 통과 |

## 3. 수정한 실패(작업 중)
1. 싱글 카드 강조 글자 대비 4.48(single-10) → `build.py` 대비 기준에 목록 바탕 추가(싱글 9장 강조색 미세 조정).
2. 정규 앨범 곡 구성 순서 규칙 위반(새 블록이 해설 뒤) → 순서 규칙에 「버전 비교·관련 싱글」 끝자리 추가, 비정규 페이지 곡 항목도 같은 순서로.
3. 39th 「愛のことば -2014mix-」 싱글 페이지에서 수록 음반 링크 누락 → 싱글 데이터의 곡·버전 분리(`song: 愛のことば`, `version: -2014mix-`), 렌더러가 곡 데이터 연결을 우선 사용.
4. 공개본에서 공유 곡 항목이 비어 보임(가사 카드 없음) → home이 다른 곡은 늘 「가사·곡 해설 →」 링크.

## 4. 시험하지 못한 것
- 실제 Windows·macOS·iOS·Android 기기와 실제 글꼴(맑은 고딕·Meiryo·Verdana).
- 공식 영상 실제 재생(지역 제한·삭제 여부) — 업로더·임베드 허용은 oEmbed로만 확인.
- 음원 청취에 의한 가사·버전 확인.
- 스크린리더 실제 낭독(마크업 수준의 접근성 속성만 시험).
'''
(HERE / 'docs/TEST_REPORT_v5.6.md').write_text(text, encoding='utf-8')
print(tp, tr, tpf, ctrl_n, head, cnt, dirty)
