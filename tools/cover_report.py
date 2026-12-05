#!/usr/bin/env python3
"""재킷 이미지 점검표 생성 — data/*-discography.json + 실제 이미지 픽셀 크기 → docs/COVER_ASSET_CHECKLIST.md

  python3 tools/cover_report.py [--legacy <기존 저장소>]
Pillow 필요. 권리 상태는 자동으로 알 수 없으므로 항상 '미확인'으로 두고 사람이 채운다.
"""
import json, pathlib, re, sys
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
REC = 1200          # 권장 원본 한 변(px)
MIN_CARD = 480      # 카드(표시 약 240 CSS px × 2배 화면)
MIN_HERO = 960      # 상세 페이지 상단(표시 약 460 CSS px × 2배 화면)


def size(p):
    try:
        with Image.open(p) as im:
            return im.size
    except FileNotFoundError:
        return None


def judge(sz, hero, fit):
    if not sz:
        return '필요 — 이미지 없음', '높음'
    w, h = sz
    r = w / h
    notes = []
    if min(w, h) < MIN_CARD:
        notes.append('카드 표시에도 해상도 부족')
    elif hero and min(w, h) < MIN_HERO:
        notes.append('상세 페이지 상단용 고해상도 필요')
    if abs(r - 1) > .01 and fit != 'contain':
        notes.append('정사각형 아님')
    if not notes:
        return '불필요', '—'
    return '필요 — ' + ', '.join(notes), '높음' if '부족' in notes[0] else '보통'


def main():
    legacy = pathlib.Path(sys.argv[sys.argv.index('--legacy') + 1]) if '--legacy' in sys.argv else None
    rows, cats = [], {}
    for src in sorted((ROOT / 'data').glob('*-discography.json')):
        artist = src.stem.replace('-discography', '')
        d = json.loads(src.read_text(encoding='utf-8'))
        # v5.6: 사용자 제공 고해상도 원본 관리 목록(data/covers/<artist>-covers.json)과 싱글(data/singles/<artist>.json)
        regp = ROOT / 'data/covers' / (artist + '-covers.json')
        reg = {}
        if regp.exists():
            for a in json.loads(regp.read_text(encoding='utf-8'))['assets']:
                reg[a['display']['hd']] = (a, 'hd')
                reg[a['display']['list']] = (a, 'list')
        sp = ROOT / 'data/singles' / (artist + '.json')
        if sp.exists():
            for sg in json.loads(sp.read_text(encoding='utf-8'))['singles']:
                d['works'].append({'id': sg['id'], 'title': sg['title'], 'category': 'singles', 'date': sg['date'], 'cover': sg['cover'], 'coverLarge': sg.get('coverLarge'),
                                   'coverFit': 'contain', 'pageStatus': 'v5'})
        cats = {c['id']: c for c in d['categories']}
        for w in sorted(d['works'], key=lambda w: (cats[w['category']]['order'], w['date'])):
            hero = w.get('pageStatus') == 'v5'
            items = [('기본', w.get('cover'))] + ([('상세 고해상도', w['coverLarge'])] if w.get('coverLarge') else []) + \
                    [('에디션: ' + e.get('label', ''), e['cover']) for e in w.get('editions', [])]
            for kind, fn in items:
                p = ROOT / 'assets/covers' / artist / fn if fn else None
                sz = size(p) if p else None
                # v5.3: 상세 고해상도 파일이 있으면 기본 파일은 카드용(480px)으로만 판정
                need, pri = judge(sz, hero and kind != '에디션' and not (kind == '기본' and w.get('coverLarge')), w.get('coverFit'))
                if kind == '상세 고해상도' and sz and min(sz) >= 800:
                    need, pri = '불필요(현재 800px — 1200px 확보 시 교체 권장)', '낮음'
                elif kind == '상세 고해상도' and sz:
                    need, pri = '필요 — 상세 상단용 고해상도(현재 기존 원본 최대 %dpx)' % min(sz), '보통'
                if fn in reg:
                    a, role = reg[fn]
                    source = '사용자 제공 원본 「%s」(%s, %s %d×%d, SHA-256 %s…) — %s' % (a['original'].split('/')[-1], a['archive'], a['format'], a['size'][0], a['size'][1], a['sha256'][:12],
                                                                             '원본 바이트 그대로' if role == 'hd' else ('목록용 480px WEBP 변환' if max(a['size']) > 480 else '목록용 WEBP 변환(원본 크기 그대로 · 확대 없음)'))
                    if role == 'hd':
                        need, pri = ('불필요(제공 원본 그대로 · 더 큰 원본 없음)', '—') if sz and min(sz) >= 480 else (need, pri)
                    if a.get('quality') == 'low':     # v6.0.4: 저해상도 원본뿐(고해상도로 취급하지 않음) — 더 큰 원본을 구하면 교체
                        need, pri = '필요 — 저해상도 원본뿐(%d×%d) · 더 큰 원본 확보 시 교체' % tuple(a['size']), '보통'
                    else:
                        need, pri = ('불필요(목록·카드용)', '—') if sz and max(sz) >= 470 else (need, pri)
                elif w['category'] == 'studio' and kind == '기본':
                    n = int(fn.split('-')[1][:2])
                    o = legacy / ('assets/covers/%02d.jpg' % n) if legacy else None
                    osz = size(o) if o else None
                    source = '기존 저장소 assets/covers/%02d.jpg%s를 정사각형으로 잘라 축소' % (n, ' (%d×%d)' % osz if osz else '')
                elif not fn:
                    source = '—'
                elif kind == '상세 고해상도' and re.match(r'studio-\d', fn):
                    n = int(fn.split('-')[1][:2])
                    source = '기존 저장소 assets/covers/%02d.jpg 원본을 축소 없이 정사각형으로 잘라 생성' % n
                else:
                    source = 'v5 작업 중 공식 사이트 화면에서 잘라낸 저해상도 이미지 (원본 파일 아님 · 출처 재확인 필요)'
                rows.append((w['title'], cats[w['category']]['label'] + ('' if cats[w['category']]['enabled'] else ' (숨김)'), kind,
                             fn or '(없음)', '%d×%d' % sz if sz else '—', '%.3f' % (sz[0] / sz[1]) if sz else '—',
                             need, pri, source))
    out = ['# COVER_ASSET_CHECKLIST — 재킷 이미지 점검표', '',
           '> `tools/cover_report.py`가 데이터와 실제 이미지 크기로 생성한 표입니다. 숫자는 손으로 고치지 말고 다시 생성하세요.', '',
           '## 기준', '',
           '| 항목 | 값 | 근거 |', '|---|---|---|',
           '| 권장 원본 해상도 | **%d×%dpx 이상, 정사각형(1:1)**, sRGB JPEG 품질 85 전후 | 상세 상단 약 460 CSS px × 2배 화면 + 여유 |' % (REC, REC),
           '| 카드 최소 | %dpx | 카드 약 240 CSS px × 2배 화면 |' % MIN_CARD,
           '| 상세 페이지 상단 최소 | %dpx | v5로 옮긴 상세 페이지만 해당 |' % MIN_HERO,
           '| 정사각형이 아닌 실물(BOX 등) | `coverFit: "contain"`으로 여백을 두고 표시 | 잘라내지 않음 |', '',
           '권리 상태는 이 도구가 판단할 수 없습니다. 모든 행이 **미확인**이며, 공식 이미지 사용 범위(인용·소개 목적, 출처 표기)는 운영자가 확인해야 합니다.', '',
           '## 점검표', '',
           '| 작품 | 카테고리 | 구분 | 파일명 | 현재 해상도 | 가로/세로 | 교체 필요 | 우선순위 | 출처 | 권리 |',
           '|---|---|---|---|---|---|---|---|---|---|']
    for r in rows:
        out.append('| ' + ' | '.join(r) + ' | 미확인 |')
    n_need = sum(r[6].startswith('필요') for r in rows)
    out += ['', '## 요약', '',
            '- 점검 항목 %d개 (작품 %d개, 에디션·상세용 포함)' % (len(rows), len({r[0] for r in rows})),
            '- 교체·추가 필요 %d개 · 이미지 없음 %d개' % (n_need, sum(r[3] == '(없음)' for r in rows)),
            '- 정규 앨범 기본 파일(480px)은 카드·목록용이고, 상세 페이지 상단은 「상세 고해상도」 파일(기존 저장소 원본을 축소 없이 정사각형으로 자른 590~800px)을 쓴다(v5.3). 원본이 정사각형에 가까워(예: 600×597) 잘려 나가는 부분은 가장자리 몇 px뿐이다.',
            '- 이미지는 모두 `loading`·`decoding` 속성으로 지연 로딩하며(상세 상단 재킷만 우선 로딩), 비율은 원본 그대로이고 왜곡하지 않는다.',
            '- 「kettle」 세로형 아트워크(studio-18-portrait.jpg, 800×1081)는 사용자 제공 이미지로, 제작 이야기 본문 그림에만 쓴다. 어느 판본의 이미지인지 미확인.',
            '- 공식 화면 캡처에서 잘라낸 이미지(약 230px)는 임시 자료입니다. 상세 페이지를 만들기 전에 원본 이미지로 바꾸는 것이 좋습니다.',
            '- v5.6: 사용자 제공 고해상도 재킷 61장(음반 11 · 30주년 기념반 2 · 싱글 48)은 `data/covers/spitz-covers.json`에 원본 파일명·해시·출처를 기록하고, `tools/covers_build.py`가 원본 바이트를 그대로 `hd/`에 두고 목록용 480px WEBP를 `list/`에 만든다. 원본은 `_private/cover_originals/v56/`(연구용). 재빌드해도 저해상도로 돌아가지 않는다(데이터의 cover·coverLarge가 hd·list를 가리킴). 매핑 전체는 `COVER_ASSET_MAPPING.md`.', '',
            '## 교체 절차', '',
            '1. 원본 이미지를 `assets/covers/<아티스트>/<파일명>`에 같은 이름으로 덮어쓴다 (이름을 바꾸면 데이터의 `cover`도 수정).',
            '2. 정사각형이 아닌 실물이면 `coverFit: "contain"`을 지정한다.',
            '3. 새 이미지에서 색을 다시 뽑으려면 해당 작품의 `themeSource`를 `auto`로 두고 테마를 갱신한 뒤 `python3 tools/build.py`로 대비를 확인한다 (`manual`이면 유지).',
            '4. `python3 tools/cover_report.py --legacy <기존 저장소>`로 이 표를 다시 만든다.', '']
    (ROOT / 'docs/COVER_ASSET_CHECKLIST.md').write_text('\n'.join(out), encoding='utf-8')
    print('생성 docs/COVER_ASSET_CHECKLIST.md · %d행 · 교체 필요 %d' % (len(rows), n_need))


if __name__ == '__main__':
    main()
