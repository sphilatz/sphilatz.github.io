#!/usr/bin/env python3
"""곡별 크레딧(작사·작곡·편곡) 데이터 만들기 (v5.5)

기존 페이지 표기를 그대로 보존하면서 224곡의 크레딧을 한 형식으로 정리한다.
  ① 기존 곡 상세의 크레딧 줄(작사·작곡·편곡 — 기존 표기, 최우선)
  ② 기존 수록곡 표의 작사·작곡·편곡 칸(한국어 표기 → data/credits/spitz-sources.json 의 nameMap 으로 원어 표기)
  ③ data/credits/spitz-sources.json 의 앨범별 출처(위키백과 일본어판·나무위키 문서 — 프로젝트 자료)
역할별로 ①→②→③ 순서로 값을 정하고, 서로 다르면 conflicts 에 남긴다(기존 표기를 바꾸지 않는다).
어느 출처에도 없는 역할은 비워 두고 status 를 'partial'/'unconfirmed' 로 표시한다 — 추정하지 않는다.

사용:  python3 tools/credits_build.py <기존 저장소 경로>     → data/credits/spitz.json  (스핏츠 — 옛 페이지 크레딧 보존)
       python3 tools/credits_build.py --report <출력.md>   → 크레딧 감사 보고서(TRACK_CREDIT_AUDIT.md)
       python3 tools/credits_build.py --artist <id>         → data/credits/<id>.json  (v8.0 새 아티스트 — 옛 페이지 없이 자료 파일만)

v8.0 새 아티스트 자료 파일 data/credits/<id>-sources.json 형식:
  {"albums": {"<음반 또는 싱글 ID>": {"source": "출처(문헌·열람일)", "tracks": {"track-01": {"lyrics": ["이름"], "music": ["이름"], "arrangement": ["이름"]}}}}}
  · 이름은 원어 표기. 출처에 없는 역할은 쓰지 않는다(추정 금지). 앵커는 페이지 앵커와 같다(track-NN · dN-track-NN · bonus-NN).
표준 라이브러리만 사용한다.
"""
import html, json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent.parent
ROLES = (('lyrics', '작사'), ('music', '작곡'), ('arrangement', '편곡'))
LABEL2ROLE = {'작사': 'lyrics', '작곡': 'music', '편곡': 'arrangement', '오케스트레이션': 'orchestration'}


def clean(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()


def parse_credit(text):
    """기존 곡 상세 크레딧 줄 → {역할: [이름…]}, 표시(연주곡 등)
    예) '작사 · 작곡 : 草野正宗' / '작사: A · 작곡: B · 편곡: C' / '작사 : A / 작곡 : B · C' / '연주곡 · 작곡: A · 편곡: B'"""
    t = clean(text)
    flags = []
    if t.startswith('연주곡'):
        flags.append('연주곡')
        t = re.sub(r'^연주곡\s*·\s*', '', t)
    t = re.sub(r'작사\s*·\s*작곡', '작사작곡', t)
    parts = re.split(r'\s*(작사작곡|작사|작곡|편곡|오케스트레이션)\s*:\s*', t)
    out = {}
    lab = None
    for p in parts:
        if p in ('작사작곡', '작사', '작곡', '편곡', '오케스트레이션'):
            lab = p
            continue
        if lab is None or not p.strip():
            continue
        names = [n.strip() for n in re.split(r'\s*[·/]\s*', p.strip(' /·')) if n.strip()]
        if lab == '작사작곡':
            out['lyrics'] = list(names)
            out['music'] = list(names)
        else:
            out[LABEL2ROLE[lab]] = names
    return out, flags


def legacy(repo, slug):
    src = (pathlib.Path(repo) / 'spitz/albums' / slug / 'index.html').read_text(encoding='utf-8')
    song = {}
    for aid, inner in re.findall(r'<article class="song" id="(track-\d+)">(.*?)</article>', src, re.S):
        c = re.findall(r'<p class="muted"[^>]*>\s*(작사[^<]*?|연주곡[^<]*?)\s*</p>', inner) + \
            [clean(x) for x in re.findall(r'<div class="song-credit">(.*?)</div>', inner, re.S)]
        c = [x for x in dict.fromkeys(clean(x) for x in c) if re.search(r'작사|작곡|편곡', x)]
        if c:
            song[aid] = c
    table = {}
    tb = re.search(r'<table class="track">(.*?)</table>', src, re.S)
    if tb:
        heads = [clean(h) for h in re.findall(r'<th>(.*?)</th>', tb.group(1))]
        for r in re.findall(r'<tr>(.*?)</tr>', tb.group(1), re.S):
            m = re.search(r'href="#(track-\d+)"', r)
            tds = [clean(t) for t in re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)]
            if not m:
                continue
            row = {}
            for h, t in zip(heads, tds):
                if h in ('작사', '작곡', '편곡') and t:
                    row[LABEL2ROLE[h]] = t
            if row:
                table[m.group(1)] = row
    return song, table


def main(repo):
    S = json.loads((HERE / 'data/credits/spitz-sources.json').read_text(encoding='utf-8'))
    NM = S['nameMap']
    D = json.loads((HERE / 'data/spitz-discography.json').read_text(encoding='utf-8'))
    studio = sorted([w for w in D['works'] if w.get('category') == 'studio'], key=lambda w: w['date'])
    lyr_status = {}
    for w in studio:
        p = HERE / 'data/lyrics/spitz' / (w['id'] + '.json')
        if p.exists():
            lyr_status.update({(w['id'], t['track']): t['status'] for t in json.loads(p.read_text(encoding='utf-8'))['tracks']})
    albums, tot = [], {}
    for n, w in enumerate(studio, 1):
        slug = w['id']
        song, table = legacy(repo, slug)
        src = S['albums'].get(slug)
        tracks = []
        for i, t in enumerate(w['tracks'], 1):
            aid = 'track-%02d' % i
            no = '%02d' % i
            title = t.get('title') if isinstance(t, dict) else t
            rec = {'track': aid, 'no': i, 'title': title, 'roles': {}, 'from': {}, 'conflicts': [], 'legacyText': song.get(aid, []), 'flags': []}
            # ① 기존 곡 상세
            leg = {}
            for txt in song.get(aid, []):
                d, fl = parse_credit(txt)
                leg.update({k: v for k, v in d.items() if v})
                rec['flags'] += fl
            # ② 기존 수록곡 표(한국어 → 원어)
            tab = {}
            unk = []
            for role, txt in table.get(aid, {}).items():
                if txt in ('—', '-'):
                    tab[role] = []
                    continue
                names = []
                for x in re.split(r'\s*[·/]\s*', txt):
                    if x.startswith('스트링'):
                        continue          # 연주자 표기(현악) — 작사·작곡·편곡이 아님
                    names.append(NM.get(x, x))
                    if not re.search(r'[一-龥ァ-ヴぁ-ん]', NM.get(x, x)):
                        unk.append(x)
                tab[role] = names
            # ③ 프로젝트 자료(위키백과·나무위키)
            sv = {}
            if src:
                sv = dict(src['default'])
                sv.update(src['tracks'].get(no, {}))
            instrumental = lyr_status.get((slug, aid)) in ('instrumental', 'no-lyrics')
            for role in ('lyrics', 'music', 'arrangement', 'orchestration'):
                cands = [('legacy-song', leg.get(role)), ('legacy-table', tab.get(role)), ('source', sv.get(role))]
                cands = [(k, v) for k, v in cands if v is not None]
                if role == 'lyrics' and instrumental:
                    rec['roles'][role] = []
                    rec['from'][role] = '가사 없는 곡(%s)' % ('연주곡' if lyr_status.get((slug, aid)) == 'instrumental' else '스캣')
                    continue
                if not cands:
                    continue
                k0, v0 = next(((k, v) for k, v in cands if v), cands[0])
                rec['roles'][role] = v0
                rec['from'][role] = k0
                for k, v in cands:
                    if v and v != v0 and set(v) != set(v0):
                        rec['conflicts'].append({'role': role, 'kept': k0, 'value': v0, 'other': k, 'otherValue': v})
            if unk:
                rec['unmappedNames'] = unk
            r = rec['roles']
            have = [k for k, _ in ROLES if r.get(k) or (k == 'lyrics' and instrumental)]
            rec['status'] = 'complete' if len(have) == 3 else ('partial' if have else 'unconfirmed')
            rec['origin'] = 'legacy' if song.get(aid) else ('legacy-table+source' if table.get(aid) else ('source' if src else 'none'))
            rec['sources'] = ([('기존 페이지 spitz/albums/%s/ 곡 상세 크레딧' % slug)] if song.get(aid) else []) + \
                             ([('기존 페이지 수록곡 표')] if table.get(aid) else []) + ([src['source']] if src else [])
            if src and src.get('notes', {}).get(no):
                rec['note'] = src['notes'][no]
            tracks.append(rec)
            tot[rec['status']] = tot.get(rec['status'], 0) + 1
            tot['legacy'] = tot.get('legacy', 0) + bool(song.get(aid))
        albums.append({'no': n, 'slug': slug, 'title': w['title'], 'tracks': tracks})
    doc = {'about': '곡별 크레딧(작사·작곡·편곡). tools/credits_build.py 생성 — 기존 페이지 표기 우선, 없는 값만 프로젝트 자료로 보충. 표시 형식: 작사·작곡 / 작사 / 작곡 / 편곡 순, 이름은 원어 표기.',
           'generatedBy': 'tools/credits_build.py', 'albums': albums, 'summary': tot}
    out = HERE / 'data/credits/spitz.json'
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
    print('작성:', out, tot)


def report(out):
    d = json.loads((HERE / 'data/credits/spitz.json').read_text(encoding='utf-8'))
    nm = lambda ns: ' & '.join(ns) if ns else '—'
    ORIG = {'legacy': '기존 표기', 'legacy-table+source': '기존 수록곡 표 + 자료', 'source': '자료 보충', 'none': '없음'}
    FROM = {'legacy-song': '기존 곡 상세', 'legacy-table': '기존 수록곡 표', 'source': '자료'}
    T = {}
    rows, albums, conf = [], [], []
    for a in d['albums']:
        c = {}
        for t in a['tracks']:
            c[t['origin']] = c.get(t['origin'], 0) + 1
            c[t['status']] = c.get(t['status'], 0) + 1
            T[t['origin']] = T.get(t['origin'], 0) + 1
            T[t['status']] = T.get(t['status'], 0) + 1
            r = t['roles']
            rows.append('| %d. %s | %02d | %s | %s | %s | %s | %s | %s | %s |' % (
                a['no'], a['title'], t['no'], html.escape(t['title'], quote=False), nm(r.get('lyrics')) if r.get('lyrics') else ('(가사 없음)' if 'lyrics' in r else '—'),
                nm(r.get('music')), nm(r.get('arrangement')) + ((' / 오케스트레이션 ' + nm(r['orchestration'])) if r.get('orchestration') else ''),
                ORIG[t['origin']], ' · '.join('%s=%s' % ({'lyrics': '작사', 'music': '작곡', 'arrangement': '편곡', 'orchestration': '오케'}[k], FROM.get(v, v)) for k, v in t['from'].items()),
                {'complete': '완료', 'partial': '일부', 'unconfirmed': '미확인'}[t['status']]))
            for cf in t['conflicts']:
                conf.append((a['title'], t['no'], t['title'], cf))
        albums.append((a, c))
    md = ['# TRACK CREDIT AUDIT — 정규 앨범 18장 곡별 크레딧 (v5.5)', '',
          '> SPHILATZ MUSIC ARCHIVE · STEP 06A · 생성: `tools/credits_build.py --report` · 데이터 `data/credits/spitz.json`(보충 자료 `data/credits/spitz-sources.json`)', '',
          '## 1. 요약', '', '| 항목 | 값 |', '|---|---|',
          '| 대상 | 정규 앨범 수록곡 **%d곡** |' % sum(len(a['tracks']) for a in d['albums']),
          '| 기존 크레딧 유지 | **%d곡** — 기존 곡 상세의 작사·작곡(·편곡) 표기를 그대로 데이터화(이름·역할 변경 없음) |' % T.get('legacy', 0),
          '| 새로 채운 곡 | **%d곡** — 11~18집 %d곡은 위키백과 일본어판·나무위키(프로젝트 자료), 9집 「宇宙虫」은 기존 수록곡 표 + 위키백과 |' % (T.get('source', 0) + T.get('legacy-table+source', 0), T.get('source', 0)),
          '| 작사·작곡·편곡 모두 확인 | **%d곡** (일부 %d · 미확인 %d) |' % (T.get('complete', 0), T.get('partial', 0), T.get('unconfirmed', 0)),
          '| 출처 간 불일치 | %d건 |' % len(conf), '',
          '## 2. 통일한 형식과 위치', '',
          '- **위치**: 곡별 상세의 곡 제목 아래 정보 줄(`.song-head .song-credit`) 한 곳. 224곡 모두 같은 자리.',
          '- **형식**: `작사·작곡 草野正宗 · 편곡 スピッツ & 亀田誠治` — 작사와 작곡이 같으면 「작사·작곡」 하나로, 다르면 「작사 … · 작곡 …」. 이름은 원어 표기(일본어, `lang="ja"`), 여러 명은 ` & `로 잇는다. 가사가 없는 곡(연주곡·스캣)은 작사 칸을 두지 않는다.',
          '- **기존 표기 보존**: 기존 문자열(`작사 · 작곡 : 草野正宗`, `작사: … · 작곡: … · 편곡: …` 등 9가지 형식)은 `legacyText`에 그대로 남기고, `tools/check_site.py`가 기존 역할·이름이 새 줄에 같은 값으로 있는지 곡마다 대조한다(형식만 바뀌고 값은 같음).',
          '- 수록곡 목록의 작사·작곡·편곡 표기(기존 수록곡 표에서 온 한국어 표기)는 기존 콘텐츠로 그대로 둔다.', '',
          '## 3. 값을 정하는 순서', '',
          '1. 기존 곡 상세 크레딧(최우선) 2. 기존 수록곡 표(한국어 표기 → `nameMap`으로 원어) 3. 프로젝트 자료(위키백과 일본어판 앨범 문서 수록곡 표, 18집은 나무위키 트랙 리스트).',
          '- 세 출처를 모두 비교해 다르면 기록한다(기존 값을 바꾸지 않음). 어느 출처에도 없는 역할은 비워 둔다 — 추정하지 않는다.',
          '- 편곡이 기존 곡 상세에 없던 4~10집은 기존 수록곡 표(6~10집)와 위키백과(4·5·9·10집)로 채웠고, 둘이 있는 곡은 서로 일치했다.', '',
          '## 4. 음반별', '', '| # | 음반 | 곡 | 기존 표기 | 수록곡 표+자료 | 자료 보충 | 완료 |', '|---|---|---|---|---|---|---|']
    for a, c in albums:
        md.append('| %d | %s | %d | %d | %d | %d | %d |' % (a['no'], a['title'], len(a['tracks']), c.get('legacy', 0), c.get('legacy-table+source', 0), c.get('source', 0), c.get('complete', 0)))
    md += ['', '## 5. 출처 간 불일치', '']
    md += ['| 음반 | 트랙 | 곡명 | 역할 | 표시 값 | 다른 값 |', '|---|---|---|---|---|---|'] + \
          ['| %s | %02d | %s | %s | %s (%s) | %s (%s) |' % (x[0], x[1], x[2], x[3]['role'], nm(x[3]['value']), x[3]['kept'], nm(x[3]['otherValue']), x[3]['other']) for x in conf] if conf else ['없음 — 둘 이상의 출처가 있는 곡은 모두 같은 값이었다.']
    md += ['', '## 6. 곡별 표', '', '| 음반 | 트랙 | 곡명 | 작사 | 작곡 | 편곡 | 출처 | 역할별 출처 | 상태 |', '|---|---|---|---|---|---|---|---|---|'] + rows
    md += ['', '## 7. 자료 목록', '']
    S = json.loads((HERE / 'data/credits/spitz-sources.json').read_text(encoding='utf-8'))
    md += ['- %s: %s' % (k, v['source']) for k, v in S['albums'].items()]
    md += ['- 기존 페이지: 기존 공개 저장소 `spitz/albums/<slug>/index.html`(곡 상세 크레딧·수록곡 표)', '',
           '자료는 2차 문헌(위키백과·나무위키)이다. 음반 부클릿 원본과의 대조는 하지 않았다.', '']
    pathlib.Path(out).write_text('\n'.join(md), encoding='utf-8', newline='\n')
    print('작성:', out, T)


def main_sources(artist):
    """v8.0: 자료 파일만으로 크레딧 데이터를 만든다(옛 페이지가 없는 새 아티스트). 값은 자료 그대로, 빈 역할은 비워 둔다."""
    src = json.loads((HERE / 'data/credits' / (artist + '-sources.json')).read_text(encoding='utf-8'))
    albums = []
    for slug, a in src.get('albums', {}).items():
        tracks = []
        for aid, roles in a.get('tracks', {}).items():
            roles = {k: v for k, v in roles.items() if k in ('lyrics', 'music', 'arrangement', 'orchestration') and v}
            m = re.search(r'(\d+)$', aid)
            tracks.append({'track': aid, 'no': int(m.group(1)) if m else None, 'roles': roles, 'from': {k: 'source' for k in roles}, 'conflicts': [],
                           'legacyText': [], 'flags': [], 'origin': 'source' if roles else 'none',
                           'status': 'complete' if all(roles.get(k) for k in ('lyrics', 'music', 'arrangement')) else ('partial' if roles else 'unconfirmed')})
        albums.append({'slug': slug, 'source': a.get('source', ''), 'tracks': tracks})
    out = {'about': '곡별 크레딧(v8.0 자료 전용) — tools/credits_build.py --artist %s 생성. data/credits/%s-sources.json을 고친 뒤 다시 만든다.' % (artist, artist),
           'artist': artist, 'albums': albums}
    (HERE / 'data/credits' / (artist + '.json')).write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
    print('작성: data/credits/%s.json' % artist, sum(len(a['tracks']) for a in albums), '곡')


if __name__ == '__main__':
    if '--artist' in sys.argv:
        main_sources(sys.argv[sys.argv.index('--artist') + 1])
    elif '--report' in sys.argv:
        report(sys.argv[sys.argv.index('--report') + 1])
    else:
        main(sys.argv[1])
