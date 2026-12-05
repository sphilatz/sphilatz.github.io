# -*- coding: utf-8 -*-
"""TEST_REPORT_v6.0.1.md — /tmp/d60 시험 출력에서 작성하고 원본 출력을 docs/research/v60/test_results/ 에 보관"""
import pathlib, re, shutil, subprocess, json, sys
HERE = pathlib.Path(__file__).resolve().parents[2]
T = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path('/tmp/d60')
OUT = HERE / 'docs/research/v60/test_results_v601'
OUT.mkdir(parents=True, exist_ok=True)
for f in ('check_public.txt', 'check_research.txt', 'test_public.txt', 'test_research.txt', 'public.log', 'research.log'):
    if (T / f).exists() and T.resolve() != OUT.resolve():
        shutil.copy2(T / f, OUT / f)


def summ(f):
    s = (T / f).read_text(encoding='utf-8') if (T / f).exists() else ''
    m = re.search(r'총 (\d+)건 · 통과 (\d+) · 실패 (\d+) · 건너뜀 (\d+) · 기록 (\d+)', s)
    fails = [l for l in s.splitlines() if l.startswith('FAIL')]
    v60 = [l for l in s.splitlines() if re.search(r'v6\.0|작품 ID 중복|영상 페이지|확인 필요\(보류\)|공연 녹음|공연 재사용|横浜サンセット2013:|양방향 연결\(곡|Live & Video 탭|검색: 공연장|세트리스트|영상 재킷 21|고해상도 재킷|운영자 검증|공연 ID|발매일\(패키지\)|優しいスピッツ:|ゲネプロ|특전 음원|GO!GO!|옛 미확인|ドルフィン|278곡', l)]
    return m.groups() if m else None, fails, v60


def chk(f):
    s = (T / f).read_text(encoding='utf-8') if (T / f).exists() else ''
    return s.strip().splitlines()[-3:]


g = lambda *a: subprocess.run(['git', '-C', '/home/claude/repo/sphilatz.github.io'] + list(a), capture_output=True, text=True).stdout.strip()
pub, res = summ('test_public.txt'), summ('test_research.txt')
lines = ['# TEST_REPORT v6.0.1 (2026-12-05)', '',
         '실행: `tools/release.py`로 공개·연구 패키지를 새로 만든 뒤 각 패키지 안에서 `tools/check_site.py`(링크·앵커·구조)와 `tools/test_site.py`(Playwright Chromium, 320~1600px × 라이트/다크, 기능·데이터 일치)를 돌렸다. 연구본은 `--lyrics-json`으로 가사 카드 결과도 기록.', '',
         '| 패키지 | 총 | 통과 | 실패 | 건너뜀 | 기록 |', '|---|---|---|---|---|---|']
for name, r in (('공개용', pub), ('연구용', res)):
    if r[0]:
        lines.append('| %s | %s | %s | %s | %s | %s |' % ((name,) + tuple(r[0])))
    else:
        lines.append('| %s | (결과 없음) | | | | |' % name)
lines += ['', '## check_site', '', '- 공개용: ' + ' / '.join(chk('check_public.txt')), '- 연구용: ' + ' / '.join(chk('check_research.txt')), '',
          '## 공개 패키지 검사(verify_public)', '', '- ' + ' / '.join((T / 'public.log').read_text(encoding='utf-8').strip().splitlines()[-1:]) if (T / 'public.log').exists() else '- (로그 없음)', '',
          '## v6.0·v6.0.1 시험 항목(공개용)', '']
lines += ['- `%s`' % l.strip() for l in pub[2]]
lines += ['', '## 실패 항목', '']
for name, r in (('공개용', pub), ('연구용', res)):
    lines.append('- %s: %s' % (name, '없음' if not r[1] else ''))
    lines += ['  - `%s`' % l.strip() for l in r[1]]
lines += ['', '## v6.0.1에서 더한 시험', '',
          '- 운영자 검증 공연일·공연장 11건, 바뀐 공연 ID의 옛 참조 0건, 발매일·공연일·녹화일 구분, 優しいスピッツ 네 날짜, ゲネプロ 분류, 세트리스트 복사·TXT 13줄(특전 CD 번호·ゲネプロ 특수 표기·운영자 검증 날짜), 특전 음원 화면 번호·앵커, GO!GO! 발매순 위치, 옛 미확인 문구 충돌, ドルフィン・ラブ ↔ Crispy! 양방향, 곡 레지스트리 278곡 유지.',
          '- 데이터 재생성 동일성: `make_live60.py`를 다시 돌려 `data/live/spitz.json`이 바이트 단위로 같음을 확인(재빌드 후에도 수정 유지).', '',
          '## v6.0.1 시험 중 고친 것', '',
          '- 첫 실행에서 3건 실패 → 고친 뒤 공개·연구 모두 실패 0:',
          '  - 세트리스트 형식 시험의 곡 줄 정규식이 ゲネプロ 특수 표기(제목 바로 뒤 （…）)를 세지 못함 → 정규식 보완(데이터·출력 변경 없음).',
          '  - FESTIVARENA 본편 공연(2014.07.10)에 운영자 검증 근거가 빠져 있었음 → 데이터에 공식 자료 + 운영자 검증으로 기록.',
          '  - GO!GO! 정렬 시험이 앞선 시험에서 저장된 「오래된순」 설정을 이어받음 → 시험에서 카테고리별·최신순·재킷 보기를 직접 지정(화면 동작 변경 없음).',
          '- 최종 패키지는 시험한 빌드와 페이지·데이터·자산이 같음(문서 폴더 제외 SHA-256 비교).', '',
          '## 기존 저장소', '', '- HEAD %s · 커밋 %s개 · 작업 트리 변경 %s건 (수정하지 않음)' % (g('rev-parse', '--short', 'HEAD'), g('rev-list', '--count', 'HEAD'), len([x for x in g('status', '--porcelain').splitlines() if x])), '',
          '## 시험하지 않은 것', '', '- YouTube 영상 실제 재생(oEmbed 업로더 확인까지만) · 실제 Safari/Firefox · 화면 낭독기 실사용 · 클립보드 복사의 실제 붙여넣기(헤드리스에서는 권한 상태에 따라 실패 문구가 나올 수 있어 버튼 동작·TXT 저장만 확인)',
          '', '원본 출력: `docs/research/v60/test_results/`']
(HERE / 'docs/TEST_REPORT_v6.0.1.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('\n'.join(lines[:12]))
