# -*- coding: utf-8 -*-
"""TEST_REPORT_v6.0.md — /tmp/d60 시험 출력에서 작성하고 원본 출력을 docs/research/v60/test_results/ 에 보관"""
import pathlib, re, shutil, subprocess, json, sys
HERE = pathlib.Path(__file__).resolve().parents[2]
T = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path('/tmp/d60')
OUT = HERE / 'docs/research/v60/test_results'
OUT.mkdir(parents=True, exist_ok=True)
for f in ('check_public.txt', 'check_research.txt', 'test_public.txt', 'test_research.txt', 'public.log', 'research.log'):
    if (T / f).exists() and T.resolve() != OUT.resolve():
        shutil.copy2(T / f, OUT / f)


def summ(f):
    s = (T / f).read_text(encoding='utf-8') if (T / f).exists() else ''
    m = re.search(r'총 (\d+)건 · 통과 (\d+) · 실패 (\d+) · 건너뜀 (\d+) · 기록 (\d+)', s)
    fails = [l for l in s.splitlines() if l.startswith('FAIL')]
    v60 = [l for l in s.splitlines() if re.search(r'v6\.0|작품 ID 중복|영상 페이지|확인 필요\(보류\)|공연 녹음|공연 재사용|横浜サンセット2013:|양방향 연결\(곡|Live & Video 탭|검색: 공연장|세트리스트|영상 재킷 21|고해상도 재킷', l)]
    return m.groups() if m else None, fails, v60


def chk(f):
    s = (T / f).read_text(encoding='utf-8') if (T / f).exists() else ''
    return s.strip().splitlines()[-3:]


g = lambda *a: subprocess.run(['git', '-C', '/home/claude/repo/sphilatz.github.io'] + list(a), capture_output=True, text=True).stdout.strip()
pub, res = summ('test_public.txt'), summ('test_research.txt')
lines = ['# TEST_REPORT v6.0 (2026-12-05)', '',
         '실행: `tools/release.py`로 공개·연구 패키지를 새로 만든 뒤 각 패키지 안에서 `tools/check_site.py`(링크·앵커·구조)와 `tools/test_site.py`(Playwright Chromium, 320~1600px × 라이트/다크, 기능·데이터 일치)를 돌렸다. 연구본은 `--lyrics-json`으로 가사 카드 결과도 기록.', '',
         '| 패키지 | 총 | 통과 | 실패 | 건너뜀 | 기록 |', '|---|---|---|---|---|---|']
for name, r in (('공개용', pub), ('연구용', res)):
    if r[0]:
        lines.append('| %s | %s | %s | %s | %s | %s |' % ((name,) + tuple(r[0])))
    else:
        lines.append('| %s | (결과 없음) | | | | |' % name)
lines += ['', '## check_site', '', '- 공개용: ' + ' / '.join(chk('check_public.txt')), '- 연구용: ' + ' / '.join(chk('check_research.txt')), '',
          '## 공개 패키지 검사(verify_public)', '', '- ' + ' / '.join((T / 'public.log').read_text(encoding='utf-8').strip().splitlines()[-1:]) if (T / 'public.log').exists() else '- (로그 없음)', '',
          '## v6.0 시험 항목(공개용)', '']
lines += ['- `%s`' % l.strip() for l in pub[2]]
lines += ['', '## 실패 항목', '']
for name, r in (('공개용', pub), ('연구용', res)):
    lines.append('- %s: %s' % (name, '없음' if not r[1] else ''))
    lines += ['  - `%s`' % l.strip() for l in r[1]]
lines += ['', '## 시험 중 고친 것', '',
          '- 디스코그래피 320·360px: 영상 세부 분류 버튼 6개가 줄바꿈·압축됨 → 좁은 화면에서 가로 스크롤(`.disco-sub`)로 변경.',
          '- 굵은 글씨 비율 시험: 접힌 `<details>` 안(화면에 보이지 않는 글자)까지 세던 것을 보이는 글자만 세도록 고침(single-19가 접힌 「라이브·영상 수록」 미니 카드 제목 때문에 32%로 나왔음).',
          '- 세트리스트 형식 시험: 녹화일이 월까지만 확인된 『優しいスピッツ』(2021／10)을 허용하도록 날짜 정규식 보완 — 날짜를 지어내지 않고 확인된 단위까지만 쓴다.',
          '- 곡 ↔ 영상 양방향 시험을 표본(25곡)에서 전수(곡 전부·영상 21종 곡 항목 전부)로 넓힘.', '',
          '## 기존 저장소', '', '- HEAD %s · 커밋 %s개 · 작업 트리 변경 %s건 (수정하지 않음)' % (g('rev-parse', '--short', 'HEAD'), g('rev-list', '--count', 'HEAD'), len([x for x in g('status', '--porcelain').splitlines() if x])), '',
          '## 시험하지 않은 것', '', '- YouTube 영상 실제 재생(oEmbed 업로더 확인까지만) · 실제 Safari/Firefox · 화면 낭독기 실사용 · 클립보드 복사의 실제 붙여넣기(헤드리스에서는 권한 상태에 따라 실패 문구가 나올 수 있어 버튼 동작·TXT 저장만 확인)',
          '', '원본 출력: `docs/research/v60/test_results/`']
(HERE / 'docs/TEST_REPORT_v6.0.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('\n'.join(lines[:12]))
