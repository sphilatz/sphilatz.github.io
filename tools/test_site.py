#!/usr/bin/env python3
"""사이트 시험 실행기 (v8.0) — 공통 시험과 아티스트별 시험을 나눠 차례로 실행한다.

  1) tools/test_common.py          : 플랫폼 공통 규칙(등록부·테마 키·대비·헤더·아티스트 속성·재킷 경로·링크) — 모든 active 아티스트
  2) tools/test_artist_<id>.py     : 아티스트별 시험(작품 수·기능·콘텐츠 기대값). 파일이 없는 아티스트는 「아티스트 시험 없음」으로 기록
     · 스핏츠: tools/test_artist_spitz.py (v6.0.4까지 tools/test_site.py였던 시험 — 내용 같음)

사용:  python3 tools/test_site.py [--chrome /path/to/chrome] [--lyrics-json 결과.json]
       인자는 각 시험에 그대로 넘긴다(--lyrics-json은 스핏츠 시험만 사용). 하나라도 실패하면 종료 코드 1.
빌드된 패키지 폴더(release.py 결과) 안에서 실행한다.
"""
import json, pathlib, re, subprocess, sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

ROOT = pathlib.Path(__file__).resolve().parent.parent
REG = json.loads((ROOT / 'data/artists.json').read_text(encoding='utf-8'))
args = sys.argv[1:]
suites = [('공통', ROOT / 'tools/test_common.py')]
missing = []
for a in REG['artists']:
    if a.get('status') == 'active':
        f = ROOT / 'tools' / ('test_artist_%s.py' % a['id'])
        (suites.append((a['id'], f)) if f.exists() else missing.append(a['id']))
tot = {'총': 0, '통과': 0, '실패': 0, '건너뜀': 0, '기록': 0}
rc = 0
for name, f in suites:
    print('=' * 20, '시험:', name, '(%s)' % f.name, '=' * 20, flush=True)
    r = subprocess.run([sys.executable, '-X', 'utf8', str(f)] + args, capture_output=True, text=True, encoding='utf-8', errors='replace')
    sys.stdout.write(r.stdout)
    if r.stderr.strip():
        sys.stdout.write(r.stderr)
    m = re.search(r'총 (\d+)건 · 통과 (\d+) · 실패 (\d+) · 건너뜀 (\d+) · 기록 (\d+)', r.stdout)
    if m:
        for k, v in zip(tot, map(int, m.groups())):
            tot[k] += v
    else:
        tot['실패'] += 1
        print('FAIL  시험 결과 줄을 읽지 못함(%s, 종료 코드 %d)' % (name, r.returncode))
    rc = rc or r.returncode
for aid in missing:
    print('INFO  아티스트 시험 없음: %s (tools/test_artist_%s.py를 만들면 함께 실행된다)' % (aid, aid))
    tot['기록'] += 1
    tot['총'] += 1
print('\n[전체] 총 %(총)d건 · 통과 %(통과)d · 실패 %(실패)d · 건너뜀 %(건너뜀)d · 기록 %(기록)d' % tot)
sys.exit(1 if (rc or tot['실패']) else 0)
