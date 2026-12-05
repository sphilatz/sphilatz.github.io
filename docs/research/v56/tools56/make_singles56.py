"""data/singles/spitz.json 생성 — 공식 사이트(single-01~48) 조사 결과(_work56/research)에서. 이후에는 이 JSON이 원본 데이터."""
import json, pathlib, re
V = pathlib.Path('/home/claude/v56')
R = V / '_work56/research'
L = {s['no']: s for s in json.loads((R / 'singles_official_list.json').read_text())['singles']}
rows = [l.split('\t') for l in (R / 'singles_detail.tsv').read_text().splitlines()[1:] if l.strip()]
D = {int(r[0]): r for r in rows}
COUPLING_BUNDLE = {18: 2, 19: 2, 22: 2, 30: 2, 37: 2, 38: 2}   # 양A면(공식 표기 '／')
VER = re.compile(r'\s*[\(（](.+?)[\)）]\s*$')
out = []
for no in range(1, 49):
    s, r = L[no], D[no]
    tracks = []
    for i, t in enumerate(r[3].split(';')):
        t = t.strip()
        m = VER.search(t)
        base, ver = (t[:m.start()], m.group(1)) if m and not t.startswith('惑星') else (t, None)
        if t.startswith('惑星(ほし)のかけら'):
            base, ver = '惑星のかけら', None
        role = 'title' if i == 0 else ('double-a' if no in COUPLING_BUNDLE and i < COUPLING_BUNDLE[no] else 'coupling')
        tracks.append({'no': i + 1, 'title': t, 'song': base.strip(), 'version': ver, 'role': role})
    cat = r[2].strip()
    rec = {'no': no, 'id': 'single-%02d' % no, 'title': s['title'], 'date': s['date'],
           'format': '디지털' if s['digitalOnly'] else 'CD', 'digitalOnly': s['digitalOnly'],
           'catalog': None if cat in ('配信', '(공식 페이지 요약에 품번 없음)') else cat,
           'catalogNote': ('공식 사이트 표기 품번. 최초 발매(8cm CD) 품번과 같은지는 확인하지 못함' if no <= 20 else None),
           'tracks': tracks, 'tieup': None if r[4].strip() in ('-', '') else r[4].strip(),
           'official': s['official'], 'cover': 'singles/single-%02d.webp' % no,
           'coverNote': ('Single Archives 재킷과 오리지널 재킷이 함께 담긴 복합 이미지(원본 그대로 표시)' if no <= 20 else None),
           'sources': ['off_singles', 'off_single_pages']}
    if no == 44:
        rec['format'] = '디지털 · CD(아트 에디션)'; rec['editions'] = [{'label': 'UNIVERSAL MUSIC STORE 한정 아트 에디션(완전 수량 한정)', 'date': '2021-07-07', 'catalog': 'PDCJ-5107'}]
        rec['tieup'] = None
        rec['formatNote'] = '공식 싱글 목록에는 배신 한정 표기가 없고, 상세 페이지 요약에 첫 발매 형태·품번이 나오지 않음'
    out.append(rec)
json.dump({'about': '스핏츠 싱글 1~48 (공식 사이트 DISCOGRAPHY — SINGLE 기준 번호). 커버는 data/covers/spitz-covers.json 참조.',
           'viewed': '2026-12-05', 'singles': out}, open(V / 'data/singles/spitz.json', 'w'), ensure_ascii=False, indent=1)
print(len(out), sum(o['digitalOnly'] for o in out), sum(len(o['tracks']) for o in out))
print([ (o['no'], [t['song'] + ('['+t['version']+']' if t['version'] else '') for t in o['tracks'] if t['version']]) for o in out if any(t['version'] for t in o['tracks'])])
