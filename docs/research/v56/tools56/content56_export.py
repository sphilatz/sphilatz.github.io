# -*- coding: utf-8 -*-
"""tools56/content56_a·b의 해설 초안 → data/content/<id>.json (참고문헌 정의 포함)
출처 정의는 _work56/research/sources.jsonl 에서 가져온다. 열람 범위(전문·요약·검색 발췌)를 참고문헌 메모에 그대로 밝힌다."""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / 'tools56'))
from content56_a import C as A
from content56_b import C as B

KIND = {'primary': '공식 자료', 'primary (press release)': '공식 보도자료', 'secondary': '2차 자료', 'secondary-media': '음악 매체',
        'secondary-media (보도자료 재게재)': '음악 매체(보도자료 재게재)', 'news': '보도', 'column': '칼럼', 'secondary (shop description)': '판매처 상품 설명'}


def ref_def(s):
    read = s['read']
    if 'snippet' in read:
        scope = '검색 결과 발췌만 확인(본문 전체는 열람하지 못함)'
    elif read.startswith('fetched'):
        scope = '페이지 열람'
    elif '프로젝트' in read:
        scope = '사용자 프로젝트 자료 열람'
    else:
        scope = read
    d = {'title': s['title'], 'pub': s['pub'], 'kind': KIND.get(s['kind'], s['kind']), 'url': s.get('url') or '',
         'note': '%s · 열람 %s' % (scope, s['viewed'].replace('-', '.'))}
    if s.get('date'):
        d['date'] = s['date'].replace('-', '.')
    return d


def walk_refs(o, acc):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ('refs', 'introRefs'):
                acc.extend(v)
            else:
                walk_refs(v, acc)
    elif isinstance(o, list):
        for x in o:
            walk_refs(x, acc)
    return acc


def main():
    S = {s['id']: s for s in map(json.loads, (HERE / '_work56/research/sources.jsonl').read_text(encoding='utf-8').splitlines()) if s}
    C = {**A, **B}
    out = HERE / 'data/content'
    for cid, c in C.items():
        rel = json.loads((HERE / 'data/releases/spitz' / (cid + '.json')).read_text(encoding='utf-8'))
        keys = list(dict.fromkeys(walk_refs(c, []) + rel.get('sources', [])))
        missing = [k for k in keys if k not in S]
        if missing:
            raise SystemExit('출처 색인에 없는 ID: %s %s' % (cid, missing))
        obj = dict(c, slug=cid, about='v5.6 신규 음반 해설(비정규 음반). 외부 기사 문장은 옮기지 않고 한국어로 요약. 출처 키는 refs 참조.',
                   refs={k: ref_def(S[k]) for k in keys})
        (out / (cid + '.json')).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(cid, len(keys), 'refs')


if __name__ == '__main__':
    main()
