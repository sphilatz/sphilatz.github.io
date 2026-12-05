# -*- coding: utf-8 -*-
"""TEST_REPORT_v6.0.2.md — /tmp/d60 시험 출력에서 작성하고 원본 출력을 docs/research/v60/test_results/ 에 보관"""
import pathlib, re, shutil, subprocess, json, sys
HERE = pathlib.Path(__file__).resolve().parents[2]
T = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path('/tmp/d60')
OUT = HERE / 'docs/research/v60/test_results_v602'
OUT.mkdir(parents=True, exist_ok=True)
for f in ('check_public.txt', 'check_research.txt', 'test_public.txt', 'test_research.txt', 'public.log', 'research.log'):
    if (T / f).exists() and T.resolve() != OUT.resolve():
        shutil.copy2(T / f, OUT / f)


def summ(f):
    s = (T / f).read_text(encoding='utf-8') if (T / f).exists() else ''
    m = re.search(r'총 (\d+)건 · 통과 (\d+) · 실패 (\d+) · 건너뜀 (\d+) · 기록 (\d+)', s)
    fails = [l for l in s.splitlines() if l.startswith('FAIL')]
    v60 = [l for l in s.splitlines() if re.search(r'v6\.0|작품 ID 중복|영상 페이지|확인 필요\(보류\)|공연 녹음|공연 재사용|横浜サンセット2013:|양방향 연결\(곡|LIVE CD|CD 트랙|트랙 번호|SE|とげまる|판별 디스크|옛 앵커|영상 디스크 분할|TXT 저장|곡 카드|입장 SE|Live & Video 탭|검색: 공연장|세트리스트|영상 재킷 21|고해상도 재킷|운영자 검증|공연 ID|발매일\(패키지\)|優しいスピッツ:|ゲネプロ|특전 음원|GO!GO!|옛 미확인|ドルフィン|278곡', l)]
    return m.groups() if m else None, fails, v60


def chk(f):
    s = (T / f).read_text(encoding='utf-8') if (T / f).exists() else ''
    return s.strip().splitlines()[-3:]


g = lambda *a: subprocess.run(['git', '-C', '/home/claude/repo/sphilatz.github.io'] + list(a), capture_output=True, text=True).stdout.strip()
pub, res = summ('test_public.txt'), summ('test_research.txt')
lines = ['# TEST_REPORT v6.0.2 (2026-12-05)', '',
         '실행: `tools/release.py`로 공개·연구 패키지를 새로 만든 뒤 각 패키지 안에서 `tools/check_site.py`(링크·앵커·구조)와 `tools/test_site.py`(Playwright Chromium, 320~1600px × 라이트/다크, 기능·데이터 일치)를 돌렸다. 연구본은 `--lyrics-json`으로 가사 카드 결과도 기록.', '',
         '| 패키지 | 총 | 통과 | 실패 | 건너뜀 | 기록 |', '|---|---|---|---|---|---|']
for name, r in (('공개용', pub), ('연구용', res)):
    if r[0]:
        lines.append('| %s | %s | %s | %s | %s | %s |' % ((name,) + tuple(r[0])))
    else:
        lines.append('| %s | (결과 없음) | | | | |' % name)
lines += ['', '## check_site', '', '- 공개용: ' + ' / '.join(chk('check_public.txt')), '- 연구용: ' + ' / '.join(chk('check_research.txt')), '',
          '## 공개 패키지 검사(verify_public)', '', '- ' + ' / '.join((T / 'public.log').read_text(encoding='utf-8').strip().splitlines()[-1:]) if (T / 'public.log').exists() else '- (로그 없음)', '',
          '## v6.0·v6.0.1·v6.0.2 라이브·영상 시험 항목(공개용)', '']
lines += ['- `%s`' % l.strip() for l in pub[2]]
lines += ['', '## 실패 항목', '']
for name, r in (('공개용', pub), ('연구용', res)):
    lines.append('- %s: %s' % (name, '없음' if not r[1] else ''))
    lines += ['  - `%s`' % l.strip() for l in r[1]]
lines += ['', '## v6.0.2에서 더한 시험(v602)', '',
          '- 데이터: LIVE CD 동봉 8종·고유 CD 15장·디스크별 곡 수, 곡 183(보너스 6)·입장 SE 2, 확정 CD 13장은 01부터 빈틈없음·SE 충돌 CD 2장은 번호 없음(괄호 곡순), 영상과 같은 녹음 177곡의 공연 녹음 ID·제목 일치, 공연 녹음 325건 유지, SE는 공연 녹음·곡 수 밖, とげまる CD 곡순 ≠ 영상 곡순, 판별 물리 디스크 구성.',
          '- 화면: 디스크별 트랙 수 = 데이터, CD 2장이면 탭 1개만 열림, 옛 앵커 호환(#cd-26·#cd-27·#cd-28·#disc-cd·#disc-cd1·#disc-cd2·#disc-dx2·#disc-boot), #앵커로 숨은 CD 탭 열기·클릭·방향키, FESTIVARENA DVD 분할 표시.',
          '- 내보내기: CD별·LIVE CD 전체·영상 목록 복사용 글 20줄 대조(디스크 안 번호·괄호 곡순·ゲネプロ 특수 표기), 전체 LIVE CD는 [LIVE CD n] 머리·전체 연속 번호 없음, TXT 3종 파일 이름·내용 분리.',
          '- 곡 카드: 青い車 — FESTIVARENA 보너스 카드가 CD 2 Track 10으로 바로 이동, NEW MIKKE 영상 카드 + CD 1 Track 15 보조 링크(카드 중복 없음). 곡 172개 전부: 카드 수 = 공연 녹음 수, 주 링크·CD 보조 링크 전부 존재. SUGINAMI MELODY 곡에는 카드 없음.',
          '- 기존 시험(v60·v601)을 새 구조로 고침: CD 디스크를 영상 디스크 목록에서 빼고, 세트리스트 곡 줄 수에 번호 확정 CD 트랙을 더하고, 같은 녹음 검사를 via/viaNo 기준으로, 특전 음원 화면 검사를 새 트랙 앵커(cd2-09) 안의 옛 앵커로.',
          '- 모든 페이지 × 폭 × 테마 검사에 LIVE CD 화면이 있는 FESTIVARENA·醒めない 페이지 추가(THIRTY는 이미 포함).',
          '- 데이터 재생성 동일성: `make_live60.py`를 다시 돌려 `data/live/spitz.json`이 바이트 단위로 같음을 확인.', '',
          '## v6.0.2 작업 중 고친 것', '',
          '- 곡 카드의 CD 보조 링크가 기존 카드 링크 규칙(min-height 76px)을 이어받아 세로로 늘어남 → 보조 링크만 높이 제한 해제(화면 확인 후 수정).',
          '- 판별 디스크 구성 카드에서 CD 이름이 두 번 나옴(「LIVE CD 1 — LIVE CD 1」) → 내용 쪽은 트랙 수 링크로.',
          '- 옛 앵커를 남기는 빈 요소가 트랙 줄(그리드)의 첫 칸을 차지해 보너스 트랙 줄이 좁게 깨짐(시험은 통과했으나 화면 확인에서 발견) → 빈 요소를 그리드 밖(position: absolute)으로 빼고 시험 다시 실행.',
          '- 2009·とげまる 영상 디스크 이름 「DISC 1」 「DISC 2 (보너스)」 「Bonus DISC」가 판별 디스크 구성의 DISC 번호와 겹쳐 「본편」 「보너스 영상」으로 바꿈(앵커 disc-d1·disc-d2·disc-b 그대로).',
          '- 최종 패키지는 시험한 빌드와 페이지·데이터·자산이 같음(문서 폴더 제외 SHA-256 비교).', '',
          '## 기존 저장소', '', '- HEAD %s · 커밋 %s개 · 작업 트리 변경 %s건 (수정하지 않음)' % (g('rev-parse', '--short', 'HEAD'), g('rev-list', '--count', 'HEAD'), len([x for x in g('status', '--porcelain').splitlines() if x])), '',
          '## 시험하지 않은 것', '', '- YouTube 영상 실제 재생(oEmbed 업로더 확인까지만) · 실제 Safari/Firefox · 화면 낭독기 실사용 · 클립보드 복사의 실제 붙여넣기(헤드리스에서는 권한 상태에 따라 실패 문구가 나올 수 있어 버튼 동작·TXT 저장만 확인)',
          '', '원본 출력: `docs/research/v60/test_results_v602/`']
(HERE / 'docs/TEST_REPORT_v6.0.2.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('\n'.join(lines[:12]))
