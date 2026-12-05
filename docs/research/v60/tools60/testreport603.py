# -*- coding: utf-8 -*-
"""TEST_REPORT_v6.0.3.md — /tmp/d60 시험 출력에서 작성하고 원본 출력을 docs/research/v60/test_results/ 에 보관"""
import pathlib, re, shutil, subprocess, json, sys
HERE = pathlib.Path(__file__).resolve().parents[2]
T = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path('/tmp/d60')
OUT = HERE / 'docs/research/v60/test_results_v603'
OUT.mkdir(parents=True, exist_ok=True)
for f in ('check_public.txt', 'check_research.txt', 'test_public.txt', 'test_research.txt', 'public.log', 'research.log'):
    if (T / f).exists() and T.resolve() != OUT.resolve():
        shutil.copy2(T / f, OUT / f)


def summ(f):
    s = (T / f).read_text(encoding='utf-8') if (T / f).exists() else ''
    m = re.search(r'총 (\d+)건 · 통과 (\d+) · 실패 (\d+) · 건너뜀 (\d+) · 기록 (\d+)', s)
    fails = [l for l in s.splitlines() if l.startswith('FAIL')]
    v60 = [l for l in s.splitlines() if re.search(r'v6\.0|작품 ID 중복|영상 페이지|확인 필요\(보류\)|공연 녹음|공연 재사용|横浜サンセット2013:|양방향 연결\(곡|LIVE CD|CD 트랙|트랙 번호|SE|とげまる|판별 디스크|옛 앵커|영상 디스크 분할|TXT 저장|곡 카드|입장 SE|재생 시간|Tracks|옛 앵커|부클릿|외부 재생|운영자 입력|모바일 \d+px: LIVE|Live & Video 탭|검색: 공연장|세트리스트|영상 재킷 21|고해상도 재킷|운영자 검증|공연 ID|발매일\(패키지\)|優しいスピッツ:|ゲネプロ|특전 음원|GO!GO!|옛 미확인|ドルフィン|278곡', l)]
    return m.groups() if m else None, fails, v60


def chk(f):
    s = (T / f).read_text(encoding='utf-8') if (T / f).exists() else ''
    return s.strip().splitlines()[-3:]


g = lambda *a: subprocess.run(['git', '-C', '/home/claude/repo/sphilatz.github.io'] + list(a), capture_output=True, text=True).stdout.strip()
pub, res = summ('test_public.txt'), summ('test_research.txt')
lines = ['# TEST_REPORT v6.0.3 (2026-12-05)', '',
         '실행: `tools/release.py`로 공개·연구 패키지를 새로 만든 뒤 각 패키지 안에서 `tools/check_site.py`(링크·앵커·구조)와 `tools/test_site.py`(Playwright Chromium, 320~1600px × 라이트/다크, 기능·데이터 일치)를 돌렸다. 연구본은 `--lyrics-json`으로 가사 카드 결과도 기록.', '',
         '| 패키지 | 총 | 통과 | 실패 | 건너뜀 | 기록 |', '|---|---|---|---|---|---|']
for name, r in (('공개용', pub), ('연구용', res)):
    if r[0]:
        lines.append('| %s | %s | %s | %s | %s | %s |' % ((name,) + tuple(r[0])))
    else:
        lines.append('| %s | (결과 없음) | | | | |' % name)
lines += ['', '## check_site', '', '- 공개용: ' + ' / '.join(chk('check_public.txt')), '- 연구용: ' + ' / '.join(chk('check_research.txt')), '',
          '## 공개 패키지 검사(verify_public)', '', '- ' + ' / '.join((T / 'public.log').read_text(encoding='utf-8').strip().splitlines()[-1:]) if (T / 'public.log').exists() else '- (로그 없음)', '',
          '## v6.0~v6.0.3 라이브·영상 시험 항목(공개용)', '']
lines += ['- `%s`' % l.strip() for l in pub[2]]
lines += ['', '## 실패 항목', '']
for name, r in (('공개용', pub), ('연구용', res)):
    lines.append('- %s: %s' % (name, '없음' if not r[1] else ''))
    lines += ['  - `%s`' % l.strip() for l in r[1]]
lines += ['', '## v6.0.3에서 더한 시험(v603)', '',
          '- 데이터: 디스크별 재생 시간 15건 = 트랙 합계(기대값 15건 고정), 185트랙 전부 초 정수·MM:SS, 전체 48370초, 본편+보너스+SE = 합계, 입장 SE 2건(번호 01·길이·파일 태그·공연 녹음 없음), 외부 재생 시간 6건 보존·차이, LIVE CD 공연 12건 부클릿 근거·날짜 유지.',
          '- 운영자 입력 대조(연구본): 입력 JSON과 184건 일치, 1건(NEW MIKKE CD 2-12)만 스크린샷 값으로 정정된 것을 확인. 공개본: 운영자 입력 자료가 없음을 확인.',
          '- 화면: CD 머리 「NN Tracks · MM:SS」, 트랙별 재생 시간 185개 = 데이터, 재생 시간 열 오른쪽 끝 정렬·곡명과 겹치지 않음, 모바일 320·390px 화면 안·가로 넘침 없음, NEW MIKKE ブービー 2:52·CD 2 53:18.',
          '- 옛 앵커: 醒めない cd1-se → cd1-01 · cd1-o01 → cd1-02 · cd1-o12 → cd1-13, THIRTY cd1-o16 → cd1-17 · cd-26 → cd2-10.',
          '- 내보내기: 재생 시간 포함 TXT(파일 이름·탭+MM:SS·합계 줄), 기본 목록에는 시간 없음, 입장 SE 줄 `01 SUGINAMI MELODY（入場SE）`(Live at 없음).',
          '- 곡 카드: 醒めない·THIRTY CD 1의 28곡 모두 새 트랙 번호(02~)·재생 시간 보조 링크, 카드 441장 그대로. 근거 표기는 절 단위.',
          '- v602 시험 갱신: 번호 판정(15장 확정·SE 01), 내보내기 기대 줄(02 みなと · 01 SUGINAMI MELODY（入場SE）), 전체 LIVE CD 번호 상한 = 트랙 수, CD 머리 「17 Tracks · 74:14」, 옛 앵커 목록에 cd1-se·cd1-oNN.',
          '- 데이터 재생성 동일성: `make_live60.py`를 다시 돌려 `data/live/spitz.json`이 바이트 단위로 같음.', '',
          '## v6.0.3 작업 중 고친 것', '',
          '- 입력 데이터 1건 정정(스크린샷 대조): NEW MIKKE CD 2-12 ブービー 4:52 → 2:52.',
          '- 외부 재생 시간 메모 중복 표기(「외부 표기 44:26 … 외부 표기 44:26은」) 정리, 재생 시간 합계에서 0인 분류 생략.',
          '- 최종 패키지는 시험한 빌드와 페이지·데이터·자산이 같음(문서 폴더 제외 SHA-256 비교).', '',
          '## 기존 저장소', '', '- HEAD %s · 커밋 %s개 · 작업 트리 변경 %s건 (수정하지 않음)' % (g('rev-parse', '--short', 'HEAD'), g('rev-list', '--count', 'HEAD'), len([x for x in g('status', '--porcelain').splitlines() if x])), '',
          '## 시험하지 않은 것', '', '- YouTube 영상 실제 재생(oEmbed 업로더 확인까지만) · 실제 Safari/Firefox · 화면 낭독기 실사용 · 클립보드 복사의 실제 붙여넣기(헤드리스에서는 권한 상태에 따라 실패 문구가 나올 수 있어 버튼 동작·TXT 저장만 확인)',
          '', '원본 출력: `docs/research/v60/test_results_v603/`']
(HERE / 'docs/TEST_REPORT_v6.0.3.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('\n'.join(lines[:12]))
