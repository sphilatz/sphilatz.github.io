# -*- coding: utf-8 -*-
"""TEST_REPORT_v6.0.4.md — /tmp/d60 시험 출력에서 작성하고 원본 출력을 docs/research/v60/test_results/ 에 보관"""
import pathlib, re, shutil, subprocess, json, sys
HERE = pathlib.Path(__file__).resolve().parents[2]
T = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path('/tmp/d60')
OUT = HERE / 'docs/research/v60/test_results_v604'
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
lines = ['# TEST_REPORT v6.0.4 (2026-12-05)', '',
         '실행: `tools/release.py`로 공개·연구 패키지를 새로 만든 뒤 각 패키지 안에서 `tools/check_site.py`(링크·앵커·구조)와 `tools/test_site.py`(Playwright Chromium, 320~1600px × 라이트/다크, 기능·데이터 일치)를 돌렸다. 연구본은 `--lyrics-json`으로 가사 카드 결과도 기록.', '',
         '| 패키지 | 총 | 통과 | 실패 | 건너뜀 | 기록 |', '|---|---|---|---|---|---|']
for name, r in (('공개용', pub), ('연구용', res)):
    if r[0]:
        lines.append('| %s | %s | %s | %s | %s | %s |' % ((name,) + tuple(r[0])))
    else:
        lines.append('| %s | (결과 없음) | | | | |' % name)
lines += ['', '## check_site', '', '- 공개용: ' + ' / '.join(chk('check_public.txt')), '- 연구용: ' + ' / '.join(chk('check_research.txt')), '',
          '## 공개 패키지 검사(verify_public)', '', '- ' + ' / '.join((T / 'public.log').read_text(encoding='utf-8').strip().splitlines()[-1:]) if (T / 'public.log').exists() else '- (로그 없음)', '',
          '## 라이브·영상(v6.0~v6.0.3)·재킷(v6.0.4) 시험 항목(공개용)', '']
lines += ['- `%s`' % l.strip() for l in pub[2]]
lines += ['', '## 실패 항목', '']
for name, r in (('공개용', pub), ('연구용', res)):
    lines.append('- %s: %s' % (name, '없음' if not r[1] else ''))
    lines += ['  - `%s`' % l.strip() for l in r[1]]
lines += ['', '## v6.0.4에서 더한 시험(v604)', '',
          '- 자산: 재킷 6장의 첨부 원본 해시·크기 = 자산 목록 = hd 파일(원본 바이트 그대로), 목록용 WEBP는 새 원본에서 다시 생성(listFrom = 원본 해시, 비율 유지, 확대 없음 — 인디 ヒバリのこころ 298×300 그대로), CYCLE HIT 2006판 교체 이력 보존, 자산 86장.',
          '- 판본: 오리지널 2006 = 작품 재킷, 2017 리마스터 = 에디션 재킷(서로 다른 이미지, 둘 다 고해상도). 예전 229px·이전 WEBP 파일이 남지 않음.',
          '- 혼동 방지: 인디 미니 앨범 재킷 ≠ 1991 싱글 「ヒバリのこころ」 재킷(평균제곱오차), 저해상도 표시. 테마 색.',
          '- 화면: 상세 상단·재킷 전환(오리지널 2006 ↔ 2017 리마스터, 표시 이미지·크기·설명)·카드 목록을 1280 라이트·390 다크·320 라이트로, 가로 넘침 없음. 검색 결과 카드, 관련 작품 카드 3곳, RECYCLE 거울 문자 해설.',
          '- 기존 시험 갱신: 고해상도 재킷 수 82 → 86, 「재킷 없는 작품 대체 타일 2」 → 「재킷 누락 없음(대체 타일 0)」.', '',
          '## v6.0.4 작업 중 고친 것', '',
          '- 시험 2건 수정(화면·데이터 변경 없음): 예전 파일 검사가 새 경로 문자열의 일부(`hd/…-2017.jpg`)를 옛 이름으로 오인 → 따옴표까지 포함해 비교. 좁은 화면에서 지연 로딩 카드 이미지가 아직 안 읽힌 상태를 실패로 봄 → 이미지를 즉시 읽혀 디코드 결과로 확인.',
          '- 최종 패키지는 시험한 빌드와 페이지·데이터·자산이 같음(문서 폴더 제외 SHA-256 비교).', '',
          '## 기존 저장소', '', '- HEAD %s · 커밋 %s개 · 작업 트리 변경 %s건 (수정하지 않음)' % (g('rev-parse', '--short', 'HEAD'), g('rev-list', '--count', 'HEAD'), len([x for x in g('status', '--porcelain').splitlines() if x])), '',
          '## 시험하지 않은 것', '', '- YouTube 영상 실제 재생(oEmbed 업로더 확인까지만) · 실제 Safari/Firefox · 화면 낭독기 실사용 · 클립보드 복사의 실제 붙여넣기(헤드리스에서는 권한 상태에 따라 실패 문구가 나올 수 있어 버튼 동작·TXT 저장만 확인)',
          '', '원본 출력: `docs/research/v60/test_results_v604/`']
(HERE / 'docs/TEST_REPORT_v6.0.4.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('\n'.join(lines[:12]))
