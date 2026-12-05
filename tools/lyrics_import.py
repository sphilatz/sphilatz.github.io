#!/usr/bin/env python3
"""가사 카드 데이터 만들기 (v5.5)

두 판본을 읽어 곡마다 대조한 뒤 data/lyrics/<artist>/<slug>.json 을 만든다.
  · 사이트판  : 기존 공개 저장소의 음반 페이지(details.lyrics > div.verse > p) — 연(聯) 구분·발음·번역 포함
  · 첨부 번역본: _private/lyrics_sources/<artist>/*.txt (사용자 제공 원본, 수정하지 않음)
  · 최종 통합판: 두 판본을 줄 단위로 교차 검토한 결정(data/lyrics/review/<artist>/<slug>.txt, tools/lyrics_review.py)을 적용한 판본
표시 판본(edition)은 기본으로 '최종 통합판(final)'. 검토 결정이 없는 곡은 사이트판을 표시하고 review.status='unreviewed'로 남긴다.
일본어 원문이 두 판본에서 다르면 그 곡은 'review'로 표시하고 카드를 만들지 않는다.
사이트판(alt.site)·첨부 번역본(alt.txt)은 원래 글자 그대로 함께 보관한다 — 어느 판본도 덮어쓰거나 지우지 않는다.

data/lyrics/ 는 연구용 데이터다. 공개용 빌드는 이 폴더를 복사하지 않고, 공개 권한이 확인된 곡(data/lyrics-public.json)만
페이지에 가사 카드를 넣는다.

사용:  python3 tools/lyrics_import.py <기존 저장소 경로> [--prefer final|site|txt]
  --prefer final : (기본) 검토 결정을 적용한 최종 통합판을 표시한다.
  --prefer txt : 원문이 두 판본에서 글자 그대로 같은 곡은 첨부 번역본의 발음·번역을 표시하고, 연 구분은 사이트판을 따른다.
                 (사이트판 발음·번역은 alt.site 에 보관 — 어느 쪽도 버리지 않는다.)
  --prefer site  : v5.4 와 같은 사이트판 표시.
표준 라이브러리만 사용한다.
"""
import difflib, html, json, pathlib, re, sys, unicodedata

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / 'tools'))
import lyrics_review                                    # noqa: E402  (같은 폴더의 검토 결정 적용 도구)
ARTIST = 'spitz'
SRC = HERE / '_private/lyrics_sources' / ARTIST
OUT = HERE / 'data/lyrics' / ARTIST
PLACEHOLDER = re.compile(r'일반적인 가사 원문 없음|^\(가사 없음\)$')

# 가사가 없는 곡: 근거와 함께 고정한다 (자료 두 가지 이상이 같은 결론일 때만)
NO_LYRICS = {
    ('hoshi-no-kakera', 'track-11'): ('instrumental', '연주곡', '기존 페이지 해설(연주곡)·일본어 위키백과(インストゥルメンタル, 歌詞は記載されていない)'),
    ('hayabusa', 'track-08'): ('instrumental', '연주곡', '기존 페이지 해설·첨부 번역본 「(가사 없음)」'),
    ('chiisana-ikimono', 'track-08'): ('no-lyrics', '스캣 · 가사 없음', '기존 페이지(일반적인 가사 원문 없음)·첨부 번역본 「(가사 없음)」·일본어 위키백과(ボーカルは全編スキャット)'),
}


def clean(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s)).strip()


def norm(s):
    return re.sub(r'[\s　]', '', unicodedata.normalize('NFKC', s))


def site_edition(repo, slug):
    src = (pathlib.Path(repo) / 'spitz/albums' / slug / 'index.html').read_text(encoding='utf-8')
    songs = {}
    for aid, inner in re.findall(r'<article class="song" id="(track-\d+)">(.*?)</article>', src, re.S):
        st = []
        for v in re.findall(r'<div class="verse">(.*?)</div>', inner, re.S):
            rows = []
            for l in re.findall(r'<p>(.*?)</p>', v, re.S):
                b = re.search(r'<b[^>]*>(.*?)</b>', l, re.S)
                sm = re.search(r'<small[^>]*>(.*?)</small>', l, re.S)
                tr = re.search(r'<span class="translation">(.*?)</span>', l, re.S)
                rows.append([clean(b.group(1)) if b else '', clean(sm.group(1)) if sm else '', clean(tr.group(1)) if tr else ''])
            if rows:
                st.append(rows)
        pre = re.search(r'<pre class="lyric"[^>]*>(.*?)</pre>', inner, re.S)
        if pre and not st:
            st = [[[l, '', ''] for l in clean(pre.group(1)).splitlines() if l.strip()]]
        songs[aid] = st
    return songs


def txt_edition(path):
    lines = path.read_text(encoding='utf-8').replace('\r\n', '\n').split('\n')
    songs = {}
    if re.match(r'^\d+\.$', next((l.strip() for l in lines if l.strip()), '')):   # 번호 / 제목 / 한국어 제목 | 로마자 / 3줄 묶음
        heads = [i for i, l in enumerate(lines) if re.fullmatch(r'\d+\.', l.strip())]
        for k, i in enumerate(heads):
            end = heads[k + 1] if k + 1 < len(heads) else len(lines)
            blocks, b = [], []
            for l in lines[i + 3:end]:
                if l.strip() == '':
                    if b: blocks.append(b); b = []
                else:
                    b.append(l.rstrip())
            if b: blocks.append(b)
            no = int(lines[i].strip()[:-1])
            sub = lines[i + 2].strip()
            songs['track-%02d' % no] = {'title': lines[i + 1].strip(), 'titleKo': sub.split('|')[0].strip(),
                                        'titleRoman': sub.split('|')[1].strip() if '|' in sub else '',
                                        'lines': [(bl + ['', '', ''])[:3] for bl in blocks], 'irregular': [len(bl) for bl in blocks if len(bl) != 3],
                                        'stanzas': None}
    else:                                                                           # kettle: '01. 제목' / 일본어만 / 빈 줄·---- 로 연 구분
        cur, stz = None, []
        for l in lines[1:]:
            s = l.strip()
            m = re.fullmatch(r'(\d{2})\.\s+(.+)', s)
            if m:
                if cur and stz: cur['stanzas'].append(stz)
                cur = songs['track-' + m.group(1)] = {'title': m.group(2), 'titleKo': '', 'titleRoman': '', 'stanzas': [], 'irregular': []}
                stz = []
                continue
            if cur is None:
                continue
            if s == '' or re.fullmatch(r'-{3,}', s):
                if stz: cur['stanzas'].append(stz); stz = []
                continue
            stz.append(l.rstrip())
        if cur and stz: cur['stanzas'].append(stz)
        for v in songs.values():
            v['lines'] = [[l, '', ''] for st in v['stanzas'] for l in st]
    return songs


def compare(site_lines, txt_lines):
    out = {'siteLines': len(site_lines), 'txtLines': len(txt_lines)}
    for k, nm in ((0, 'ja'), (1, 'pron'), (2, 'ko')):
        a = [norm(l[k]) for l in site_lines]; b = [norm(l[k]) for l in txt_lines]
        out[nm + 'Same'] = sum(1 for x, y in zip(a, b) if x == y)
        if any(b):
            out[nm + 'Similarity'] = round(difflib.SequenceMatcher(None, ''.join(a), ''.join(b)).ratio(), 3)
    return out


def main(repo, prefer='final'):
    data = json.loads((HERE / 'data/spitz-discography.json').read_text(encoding='utf-8'))
    index = json.loads((SRC / 'index.json').read_text(encoding='utf-8'))['files']
    commit = ''
    try:
        commit = (pathlib.Path(repo) / '.git/HEAD').read_text().strip()
        if commit.startswith('ref:'):
            commit = (pathlib.Path(repo) / '.git' / commit[5:]).read_text().strip()
    except OSError:
        pass
    OUT.mkdir(parents=True, exist_ok=True)
    studio = sorted([w for w in data['works'] if w.get('category') == 'studio'], key=lambda w: w['date'])
    summary = []
    for w in studio:
        slug = w['id']
        site = site_edition(repo, slug)
        txtf = index[slug]['file']
        txt = txt_edition(SRC / txtf)
        decfile = HERE / 'data/lyrics/review' / ARTIST / (slug + '.txt')
        decs = lyrics_review.parse(decfile)
        tracks = []
        for n, t in enumerate(w['tracks'], 1):
            aid = 'track-%02d' % n
            title = t.get('title') if isinstance(t, dict) else t
            s_st = site.get(aid) or []
            s_lines = [l for st in s_st for l in st]
            x = txt.get(aid)
            x_lines = x['lines'] if x else []
            rec = {'track': aid, 'no': n, 'title': title}
            if x and x.get('titleKo'):
                rec['titleKo'] = x['titleKo']
            if (slug, aid) in NO_LYRICS:
                kind, label, why = NO_LYRICS[(slug, aid)]
                rec.update(status=kind, label=label, evidence=why,
                           sources={'site': 'placeholder' if s_lines else 'none', 'txt': 'placeholder' if x_lines else 'none'})
                tracks.append(rec)
                continue
            real_site = [l for l in s_lines if not PLACEHOLDER.search(l[0])]
            cmp_ = compare(s_lines, x_lines) if x_lines else {'siteLines': len(s_lines), 'txtLines': 0}
            rec['compare'] = cmp_
            rec['sources'] = {'site': 'ok' if real_site else 'none', 'txt': 'ok' if x_lines else 'none',
                              'txtTitleMatch': (x['title'] == title) if x else None}
            if real_site and len(real_site) == len(s_lines):
                ja_ok = (not x_lines) or (cmp_['jaSame'] == len(s_lines) == len(x_lines))
                rec['edition'] = 'site'
                rec['status'] = 'lyrics' if ja_ok else 'review'
                rec['stanzas'] = s_st
                rec['alt'] = {'site': {'lines': [list(l) for l in s_lines]}}   # 사이트판 원본(글자 그대로)
                x_full = x_lines if (x_lines and any(l[1] or l[2] for l in x_lines)) else None   # kettle TXT 는 원문만 → 사이트판 단독 검토
                if prefer == 'txt' and x_lines and ja_ok and all(a[0] == b[0] and b[1] and b[2] for a, b in zip(s_lines, x_lines)):   # 발음·번역이 빠진 판본(kettle)은 바꾸지 않음
                    it = iter(x_lines)            # 원문이 줄마다 같으므로 사이트판 연 구분에 첨부 번역본 줄을 그대로 얹는다
                    rec['stanzas'] = [[list(next(it)) for _ in st] for st in s_st]
                    rec['edition'] = 'txt'
                elif prefer == 'final' and ja_ok:
                    if aid in decs:
                        fin, prov = lyrics_review.apply(s_lines, x_full, decs[aid])
                        it = iter(fin)            # 최종판도 사이트판 연 구분을 따른다(원문은 바꾸지 않음)
                        rec['stanzas'] = [[list(next(it)) for _ in st] for st in s_st]
                        rec['edition'] = 'final'
                        rec['review'] = {'status': 'reviewed', 'mode': 'site+txt' if x_full else 'site-only',
                                         'decisions': str(decfile.relative_to(HERE)), 'summary': lyrics_review.stats(prov), 'lines': prov}
                    else:
                        rec['review'] = {'status': 'unreviewed', 'note': '검토 결정 없음 — 사이트판 표시'}
                rec['complete'] = {'ja': all(l[0] for l in s_lines), 'pron': all(l[1] for l in s_lines), 'ko': all(l[2] for l in s_lines)}
                if x and x.get('stanzas'):
                    rec['stanzaCheck'] = {'site': [len(s) for s in s_st], 'txt': [len(s) for s in x['stanzas']]}
                    rec['stanzaCheck']['same'] = rec['stanzaCheck']['site'] == rec['stanzaCheck']['txt']
            elif x_lines:
                rec['edition'] = 'txt'
                rec['status'] = 'lyrics'
                rec['stanzas'] = [x_lines] if not x.get('stanzas') else [[[l, '', ''] for l in st] for st in x['stanzas']]
                rec['complete'] = {'ja': all(l[0] for l in x_lines), 'pron': all(l[1] for l in x_lines), 'ko': all(l[2] for l in x_lines)}
                rec['note'] = '사이트판 없음 — 첨부 번역본 사용(연 구분 정보 없음)'
            else:
                rec['status'] = 'missing'
            if x_lines:
                rec.setdefault('alt', {})['txt'] = {'file': txtf, 'lines': x_lines}
            tracks.append(rec)
        doc = {
            'about': '가사·한글 발음·한국어 번역. 연구용 데이터 — 공개 권한 확인 전에는 공개 저장소에 올리지 않는다.',
            'artist': ARTIST, 'slug': slug, 'album': w['title'], 'generatedBy': 'tools/lyrics_import.py',
            'editions': {'site': '기존 공개 저장소 spitz/albums/%s/index.html (커밋 %s) — 연 구분·발음·번역' % (slug, commit[:7]),
                         'txt': '사용자 제공 파일 「%s」 (2026-12-05, _private/lyrics_sources/%s/)' % (txtf, ARTIST),
                         'final': '두 판본 줄 단위 교차 검토 결정 %s 적용 (tools/lyrics_review.py) — 원문·연 구분은 사이트판, 발음·번역은 줄마다 사이트판 유지·TXT 채택·추가 교정' % str(decfile.relative_to(HERE))},
            'defaultEdition': prefer,
            'publicRights': {'status': 'unconfirmed', 'note': '공개 권한 미확인. 확인되면 data/lyrics-public.json 에 곡을 올린다.'},
            'tracks': tracks,
        }
        (OUT / (slug + '.json')).write_text(json.dumps(doc, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        c = {}
        for r in tracks:
            c[r['status']] = c.get(r['status'], 0) + 1
        summary.append((slug, len(tracks), c, sum(len(l) for r in tracks for st in r.get('stanzas', []) for l in [st])))
    for s in summary:
        print('%-22s %2d곡 %s' % (s[0], s[1], s[2]))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[sys.argv.index('--prefer') + 1] if '--prefer' in sys.argv else 'final')
