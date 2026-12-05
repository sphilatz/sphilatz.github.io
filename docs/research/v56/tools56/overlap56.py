"""신규 TXT ↔ 기존 정규 앨범 최종 가사 / 신규 TXT 상호 대조 (집계만 출력)"""
import json, re, pathlib, unicodedata
V = pathlib.Path('/home/claude/v56')
T = json.loads((V / '_work56/txt56.json').read_text(encoding='utf-8'))
def nt(s):
    s = unicodedata.normalize('NFKC', s)
    s = re.sub(r'\s*[\(（].*?[\)）]\s*$', '', s)
    return re.sub(r'[\s・･·~〜\-－]', '', s).lower()
def nl(s):
    return re.sub(r'[\s　、。,.!！?？…・･「」『』\'"“”~〜\-－]', '', unicodedata.normalize('NFKC', s or ''))
studio = {}
for f in sorted((V / 'data/lyrics/spitz').glob('*.json')):
    for t in json.loads(f.read_text(encoding='utf-8'))['tracks']:
        studio.setdefault(nt(t['title']), []).append((f.stem, t['track'], t))
def flat(t):
    return [l for st in t.get('stanzas', []) for l in st]
print('== 신규 TXT 곡 중 기존 정규 앨범과 제목이 같은 곡')
for k in ['kachofugetsu', 'iroirogoromo', 'orutana', 'kachofugetsu-plus', 'aurora']:
    for t in T[k]:
        hit = studio.get(nt(t['title']))
        if hit:
            for slug, tid, st in hit:
                fl = flat(st)
                ja_new = [nl(l[0]) for l in t['lines']]; ja_old = [nl(l[0]) for l in fl]
                same_ja = sum(1 for x in ja_new if x in set(ja_old))
                pr = {nl(l[0]): (l[1], l[2]) for l in fl}
                same_p = sum(1 for l in t['lines'] if nl(l[0]) in pr and nl(pr[nl(l[0])][0]) == nl(l[1]))
                same_k = sum(1 for l in t['lines'] if nl(l[0]) in pr and nl(pr[nl(l[0])][1]) == nl(l[2]))
                print(' ', k, t['no'], t['title'], '→', slug, tid, st['status'], 'lines new/old %d/%d ja-match %d pron-same %d ko-same %d' % (len(t['lines']), len(fl), same_ja, same_p, same_k))
print('== 花鳥風月 ↔ 花鳥風月+ (같은 제목)')
P = {t['title']: t for t in T['kachofugetsu-plus']}
for t in T['kachofugetsu']:
    u = P.get(t['title'])
    if not u:
        print('  없음', t['title']); continue
    eq = [a == b for a, b in zip(t['lines'], u['lines'])]
    diffs = [(i, [j for j in range(3) if t['lines'][i][j] != u['lines'][i][j]]) for i in range(min(len(t['lines']), len(u['lines']))) if t['lines'][i] != u['lines'][i]]
    print('  %s %d/%d 줄 동일 · 줄 수 %d/%d · 다른 줄(필드) %s' % (t['title'], sum(eq), len(t['lines']), len(t['lines']), len(u['lines']), diffs[:6]))
print('== 원문 전용 5종 ↔ 기존 데이터 줄 일치')
allnew = {}
for k in ['kachofugetsu', 'iroirogoromo', 'orutana', 'kachofugetsu-plus', 'aurora']:
    for t in T[k]:
        for l in t['lines']:
            allnew.setdefault(nl(l[0]), (k, t['title'], l))
allold = {}
for lst in studio.values():
    for slug, tid, st in lst:
        for l in flat(st):
            allold.setdefault(nl(l[0]), (slug, st['title'], l))
for k in ['mezame', 'yumeoimushi-early', 'heavy-mellow', 'uta-usagi', '1987']:
    ls = [l for s in T[k]['stanzas'] for l in s]
    hit_old = sum(1 for l in ls if nl(l) in allold); hit_new = sum(1 for l in ls if nl(l) in allnew)
    srcs = sorted({(allold.get(nl(l)) or allnew.get(nl(l)) or ('-', '-'))[1] for l in ls if nl(l) in allold or nl(l) in allnew})
    print(' ', k, len(ls), 'lines · 기존 정규 일치', hit_old, '· 신규 TXT 일치', hit_new, '· 출처곡', srcs)
