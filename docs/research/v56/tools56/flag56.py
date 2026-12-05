"""신규 가사(48곡) 발음 자동 점검: 참조 독음(fugashi) 키와 비교해 다른 줄만 뽑는다. 번역 휴리스틱 점검도 함께."""
import json, pathlib, re, sys
sys.path.insert(0, '/home/claude/v56/tools')
from lyrics_ref import reading, key
V = pathlib.Path('/home/claude/v56')
out = []
for k in ['kachofugetsu', 'kachofugetsu-plus', 'iroirogoromo', 'orutana', 'aurora']:
    d = json.loads((V / 'data/lyrics/spitz' / (k + '.json')).read_text())
    for t in d['tracks']:
        if t['status'] != 'lyrics':
            continue
        for i, l in enumerate([l for st in t['stanzas'] for l in st]):
            ref = reading(l[0])
            pk, rk = key(l[1]), key(ref)
            ko = l[2]
            kflag = []
            if re.search(r'[ぁ-んァ-ン一-龥]', ko): kflag.append('ja-in-ko')
            if not ko.strip(): kflag.append('ko-empty')
            if pk != rk or kflag:
                out.append((k, t['no'], i + 1, l[0], l[1], ref, ko, pk == rk, kflag))
json.dump(out, open(V / '_work56/flags56.json', 'w'), ensure_ascii=False)
from collections import Counter
print(len(out), Counter(o[0] for o in out), sum(1 for o in out if o[8]))
