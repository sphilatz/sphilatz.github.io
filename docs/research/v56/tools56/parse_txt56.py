"""v5.6 입력 TXT 파싱 — 번역본(원문·발음·번역 3줄 묶음) 5종 + 원문 전용 5종. 가사 텍스트는 화면에 출력하지 않는다."""
import json, re, sys, pathlib, unicodedata
IN = pathlib.Path('/home/claude/in56/txt')
OUT = pathlib.Path('/home/claude/v56/_work56'); OUT.mkdir(exist_ok=True)
TRI = ['kachofugetsu', 'iroirogoromo', 'orutana', 'kachofugetsu-plus', 'aurora']
JA_ONLY = {'mezame': 'めざめ', 'yumeoimushi-early': '夢追い虫 (early version)', 'heavy-mellow': 'ヘビーメロウ', 'uta-usagi': '歌ウサギ', '1987': '1987→'}

def parse_tri(text):
    blocks = re.split(r'\n\s*\n', text.replace('\r', '').strip())
    tracks, cur = [], None
    for b in blocks:
        ls = [l.rstrip() for l in b.split('\n') if l.strip()]
        if not ls:
            continue
        m = re.fullmatch(r'(\d+)\.', ls[0].strip())
        if m:
            cur = {'no': int(m.group(1)), 'title': ls[1].strip(), 'titleLine': ls[2].strip() if len(ls) > 2 else '', 'lines': [], 'bad': []}
            tracks.append(cur)
            rest = ls[3:]
            if rest:
                cur['bad'].append(('head-extra', len(rest)))
            continue
        if cur is None:
            continue
        if len(ls) % 3 == 0:
            for i in range(0, len(ls), 3):
                cur['lines'].append(ls[i:i + 3])
        else:
            cur['bad'].append(('triple', len(ls)))
            cur['lines'].append((ls + ['', '', ''])[:3])
    return tracks

def parse_ja(text):
    ls = text.replace('\r', '').split('\n')
    title = ls[0].strip()
    st, cur = [], []
    for l in ls[1:]:
        if l.strip():
            cur.append(l.strip())
        elif cur:
            st.append(cur); cur = []
    if cur:
        st.append(cur)
    return {'title': title, 'stanzas': st}

res = {}
for k in TRI:
    t = parse_tri((IN / (k + '.txt')).read_text(encoding='utf-8'))
    res[k] = t
for k in JA_ONLY:
    res[k] = parse_ja((IN / (k + '.txt')).read_text(encoding='utf-8'))
(OUT / 'txt56.json').write_text(json.dumps(res, ensure_ascii=False, indent=0), encoding='utf-8')
for k in TRI:
    print(k, len(res[k]), 'tracks', sum(len(t['lines']) for t in res[k]), 'lines', 'bad:', [(t['no'], t['bad']) for t in res[k] if t['bad']])
    print('   ', ' / '.join('%d %s' % (t['no'], t['title']) for t in res[k]))
for k in JA_ONLY:
    print(k, res[k]['title'], len(res[k]['stanzas']), 'stanzas', sum(len(s) for s in res[k]['stanzas']), 'lines')
