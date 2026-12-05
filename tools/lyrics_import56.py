#!/usr/bin/env python3
"""비정규 발매물 가사 데이터 만들기 (연구용 도구, v5.6)

입력  _private/lyrics_sources/spitz/v56/*.txt (사용자 제공 원본 — 바꾸지 않는다)
      data/lyrics/review/spitz/<release>.txt (줄 단위 검토 결정 — lyrics_review 형식, 없으면 자동 표기 통일만)
출력  data/lyrics/spitz/<release>.json (kachofugetsu · kachofugetsu-plus · iroirogoromo · orutana · aurora · cyclehit-1991-1997 · cyclehit-1997-2005 · cyclehit-2006-2017)
      data/lyrics/spitz/<정규 앨범>.json 의 해당 곡에 alt.<판본> 추가(원문이 같은 곡 — 기존 최종판은 그대로 기본 표시)

규칙
  · 원문은 TXT 그대로(명백한 오류 외 수정 없음). 연 구분 정보가 없는 번역본 TXT는 한 연으로 둔다.
  · 발음 자동 표기 통일: '-' 장음 → 앞 모음 반복, 쟈·쥬·죠·챠·츄·쵸 → 자·주·조·차·추·초 (STEP 06A 관례).
  · 같은 곡이 두 TXT에 있고 세 필드가 모두 같으면 데이터는 한 벌만 둔다(花鳥風月 ↔ 花鳥風月+).
  · 원문만 있는 TXT(めざめ·夢追い虫 early·ヘビーメロウ·歌ウサギ·1987→): 발음·번역을 새로 만들지 않는다.
  · v5.6.1: 사용자가 3줄 1조 번역본(JAO_TRI)을 준 곡은 그 파일을 쓴다 — 조 사이 빈 줄 1개, 연 사이 빈 줄 2개.
    원문은 원문 전용 TXT와 줄·순서가 같은지 대조해 기록하고(review.sourceMatch), 원문 전용 TXT는 alt.jaOnly로 보존한다.
    사용자 제공 데이터에 원문이 같은 줄이 있으면 그 줄의 발음·번역만 가져오고, 없는 줄은 비워 둔다(complete=false).
"""
import json, pathlib, re, sys, unicodedata
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from lyrics_ref import expand_dash
import lyrics_review as LRV

HERE = pathlib.Path(__file__).resolve().parent.parent
SRC = HERE / '_private/lyrics_sources/spitz/v56'
TRI = {'kachofugetsu': '1.花鳥風月_번역본.txt', 'iroirogoromo': '2.色色衣_번역본.txt', 'orutana': '3.おるたな_번역본.txt',
       'kachofugetsu-plus': '4.花鳥風月__번역본.txt', 'aurora': '1.オーロラになれなかった人のために_번역본.txt'}
JAO = {'mezame': ('めざめ__空も飛べるはず_.txt', 'cyclehit-1991-1997', 'bonus-01', '空も飛べるはず'),
       'early': ('夢追い虫__early_version_.txt', 'cyclehit-1997-2005', 'bonus-01', '夢追い虫'),
       'heavy': ('13_ヘビーメロウ.txt', 'cyclehit-2006-2017', 'track-13', None),
       'usagi': ('14_歌ウサギ.txt', 'cyclehit-2006-2017', 'track-14', None),
       '1987': ('15_1987_.txt', 'cyclehit-2006-2017', 'track-15', None)}


JAO_TRI = {'mezame': 'めざめ__空も飛べるはず__번역본.txt', 'early': '夢追い虫__early_version__번역본.txt',   # v5.6.1 사용자 제공 3줄 1조
           'heavy': '../v60/13 ヘビーメロウ 번역본.txt', 'usagi': '../v60/14 歌ウサギ 번역본.txt', '1987': '../v60/15 1987→ 번역본.txt'}   # v6.0
# v6.0: 싱글에만 실린 곡(가사 home = 싱글 페이지) — data/lyrics/spitz/<single-id>.json
SINGLE_TRI = {('single-42', 'track-02'): ('悪役', '../v60/悪役 번역본.txt'), ('single-43', 'track-01'): ('猫ちぐら', '../v60/猫ちぐら 번역본.txt'),
              ('single-46', 'track-02'): ('祈りはきっと', '../v60/祈りはきっと 번역본.txt'), ('single-46', 'track-03'): ('アケホノ', '../v60/アケホノ 번역본.txt')}
SINGLE_SRC = '../v60/가사 없던 잔여곡.txt'   # 사용자 제공 원문(4곡, '--------'로 구분)
# v6.0 원음 확인 메모(pA 상당) — 발음은 사용자 판본 그대로 두고, 가창 확인 전에는 확정하지 않는다. (줄 번호 0부터, 노래 전체 기준)
AUDIO60 = {('cyclehit-2006-2017', 'track-13'): [(3, '習い', 'ならい — 가창 독음 미확인(IMPORT_NOTES)'), (15, '生命', 'せいめい/いのち — 가창 독음 미확인(IMPORT_NOTES)')],
           ('cyclehit-2006-2017', 'track-14'): [(7, '依存', 'いぞん/いそん — 가창 독음 미확인(IMPORT_NOTES)')],
           ('single-43', 'track-01'): [(11, '明日', 'あした/あす — 가창 독음 미확인'), (14, '良い', 'いい/よい — 가창 독음 미확인')],
           ('single-46', 'track-02'): [(13, '戯言', 'たわごと/ざれごと — 가창 독음 미확인(IMPORT_NOTES)'), (14, '避け', 'よけ/さけ — 가창 독음 미확인')],
           ('single-46', 'track-03'): [(-1, 'アケホノ', '원문 표기 アケホノ(アケボノ 아님) 그대로 · 발음 「아케호노」는 표기를 따른 것 — 가창 확인 전(IMPORT_NOTES)'), (5, '頬', 'ほほ/ほお — 가창 독음 미확인')]}


def parse_multi_ja(text):
    """원문 묶음 TXT: 곡마다 첫 줄 제목, 연 사이 빈 줄, 곡 사이 '--------' → {제목: [[줄, ...], ...]}"""
    out = {}
    for blk in re.split(r'\n-{4,}\n', text.replace('\r', '').replace('\ufeff', '')):
        ls = blk.strip('\n').split('\n')
        if not ls or not ls[0].strip():
            continue
        st, cur = [], []
        for l in ls[1:]:
            if l.strip():
                cur.append(l.strip())
            elif cur:
                st.append(cur); cur = []
        if cur:
            st.append(cur)
        out[ls[0].strip()] = st
    return out


def parse_tri_single(text):
    """한 곡짜리 3줄 1조 TXT: 첫 줄 제목, 조 사이 빈 줄 1개, 연 사이 빈 줄 2개 이상 → (제목, [[ [원문, 발음, 번역], ... ], ...], 문제 목록)"""
    t = text.replace('\r', '').replace('\ufeff', '')
    head, _, body = t.strip('\n').partition('\n')
    stanzas, problems = [], []
    for blk in re.split(r'\n[ \t　]*\n(?:[ \t　]*\n)+', body.strip('\n')):
        st = []
        for g in re.split(r'\n[ \t　]*\n', blk.strip('\n')):
            ls = [l.strip() for l in g.split('\n') if l.strip()]
            if not ls:
                continue
            if len(ls) != 3:
                problems.append('3줄이 아닌 조: %d줄' % len(ls))
                ls = (ls + ['', '', ''])[:3]
            st.append(ls)
        if st:
            stanzas.append(st)
    return head.strip(), stanzas, problems


def nl(s):
    return re.sub(r'[\s　、。,.!！?？…・･「」『』\'"“”~〜\-－]', '', unicodedata.normalize('NFKC', s or ''))


def _yoon_batchim(ch):
    o = ord(ch) - 0xAC00
    if 0 <= o < 11172:
        ini, vow, fin = o // 588, (o % 588) // 28, o % 28
        if ini in (12, 13, 14) and vow in (2, 17, 12):   # ㅈ·ㅉ·ㅊ + ㅑ·ㅠ·ㅛ → ㅏ·ㅜ·ㅗ (받침 유지)
            return chr(0xAC00 + ini * 588 + {2: 0, 17: 13, 12: 8}[vow] * 28 + fin)
    return ch


def house(p):
    """STEP 06A 표기 관례: 장음 '-' 펼침 + 요음(차·자류) — v5.6은 받침 있는 글자(챤·쥰 등)까지 적용"""
    return ''.join(_yoon_batchim(c) for c in expand_dash(p).translate(LRV.YOON))


def parse_tri(text):
    tracks, cur = [], None
    for b in re.split(r'\n\s*\n', text.replace('\r', '').strip()):
        ls = [l.rstrip() for l in b.split('\n') if l.strip()]
        if not ls:
            continue
        if re.fullmatch(r'\d+\.', ls[0].strip()):
            cur = {'no': int(ls[0].strip()[:-1]), 'title': ls[1].strip(), 'titleLine': ls[2].strip() if len(ls) > 2 else '', 'lines': []}
            tracks.append(cur)
            continue
        if cur is not None:
            for i in range(0, len(ls) - len(ls) % 3, 3):
                cur['lines'].append([ls[i].strip(), ls[i + 1].strip(), ls[i + 2].strip()])
    return tracks


def parse_ja(text):
    ls = text.replace('\r', '').split('\n')
    st, cur = [], []
    for l in ls[1:]:
        if l.strip():
            cur.append(l.strip())
        elif cur:
            st.append(cur); cur = []
    if cur:
        st.append(cur)
    return ls[0].strip(), st


def titles_ko(line):
    ko, _, rom = line.partition('|')
    return ko.strip(), rom.strip()


def main():
    rel = {k: json.loads((HERE / 'data/releases/spitz' / (k + '.json')).read_text(encoding='utf-8')) for k in list(TRI) + ['cyclehit-1991-1997', 'cyclehit-1997-2005', 'cyclehit-2006-2017']}
    songs = {s['title']: s for s in json.loads((HERE / 'data/songs/spitz.json').read_text(encoding='utf-8'))['songs']}
    parsed = {k: parse_tri((SRC / f).read_text(encoding='utf-8')) for k, f in TRI.items()}
    report = {'tracks': {}, 'shared': [], 'altAdded': [], 'partial': {}}
    out = {}
    # 원문이 같은 기존 정규 앨범 곡(최종판) 색인
    studio = {}
    for f in sorted((HERE / 'data/lyrics/spitz').glob('*.json')):
        if f.stem in rel:
            continue
        for t in json.loads(f.read_text(encoding='utf-8'))['tracks']:
            if t.get('status') == 'lyrics':
                studio.setdefault(t['title'].split(' (')[0], (f.stem, t['track']))
    for k in TRI:
        decs = LRV.parse(HERE / 'data/lyrics/review/spitz' / (k + '.txt')) if (HERE / 'data/lyrics/review/spitz' / (k + '.txt')).exists() else {}
        # v6.0: 번역 줄 단위 검토 결정(<음반>.ko60.txt — kE 교정 · kH 해석 여지). 파일에 있는 트랙 = 번역 검토 완료
        ko60p = HERE / 'data/lyrics/review/spitz' / (k + '.ko60.txt')
        ko60 = LRV.parse(ko60p) if ko60p.exists() else {}
        for tid_, d_ in ko60.items():
            base_ = decs.setdefault(tid_, {g: {} for g in ('pT', 'pE', 'pA', 'pH', 'kT', 'kE', 'kH')})
            for g in ('kE', 'kH'):
                base_[g].update(d_[g])
        recs = []
        for t in parsed[k]:
            tid = 'track-%02d' % t['no']
            sg = songs.get(t['title'])
            home = (sg or {}).get('home', {})
            ko_title, rom = titles_ko(t['titleLine'])
            base = {'track': tid, 'no': t['no'], 'title': t['title'], 'titleKo': ko_title, 'titleRomaji': rom}
            # 이 발매물이 곡의 home이 아니면: 같은 데이터가 home에 있는지 확인하고 참조만 남긴다
            if home.get('release') != k:
                src = None
                if home.get('release') in parsed:
                    src = next((x for x in parsed[home['release']] if x['title'] == t['title']), None)
                if src is not None and src['lines'] == t['lines']:
                    recs.append(dict(base, status='ref', ref={'file': home['release'], 'track': home['anchor']}, note='세 필드가 home 판본과 동일 — 데이터 한 벌 공유'))
                    report['shared'].append((k, t['title'], home['release']))
                    continue
                if t['title'] in studio:
                    sf, st = studio[t['title']]
                    recs.append(dict(base, status='ref', ref={'file': sf, 'track': st}, note='원문이 정규 앨범 최종판과 같은 곡 — 이 TXT의 발음·번역은 정규 앨범 데이터의 대체 판본(alt.%s)으로 보관' % k))
                    report['altAdded'].append((sf, st, k, t))
                    continue
            lines = [[l[0], house(l[1]), l[2]] for l in t['lines']]
            prov = []
            dec = decs.get(tid)
            if dec:
                fin, prov = LRV.apply(lines, [list(l) for l in lines], dec)
                lines = fin
            auto = sum(1 for a, b in zip(t['lines'], lines) if a[1] != b[1])
            kod = ko60.get(tid)
            recs.append(dict(base, status='lyrics', edition='final', stanzas=[lines], alt={'txt': {'lines': t['lines']}},
                             review={'status': 'pron-checked' + (' · ko-line-reviewed' if kod is not None else ''), 'pron': 'flag-checked',
                                     'ko': 'line-reviewed-v6.0' if kod is not None else 'not-reviewed', 'mode': 'txt-only', 'autoPron': auto,
                                     'koEdits': sorted(kod['kE']) if kod else [], 'koHolds': {str(i): m for i, m in kod['kH'].items()} if kod else {},
                                     'note': '발음: 자동 표기 통일 후 참조 독음(형태소 분석)과 다른 줄을 전수 확인. 번역: ' +
                                             ('v6.0 줄 단위 검토 완료(data/lyrics/review/spitz/%s.ko60.txt) — 교정 전 판본은 alt.txt.' % k if kod is not None else '줄 단위 검토 미실시(TXT 그대로).'),
                                     'decisions': ('data/lyrics/review/spitz/%s.txt' % k) if dec else None,
                                     'summary': LRV.stats(prov) if prov else None},
                             complete={'ja': True, 'pron': all(l[1] for l in lines), 'ko': all(l[2] for l in lines)}))
            report['tracks'][(k, t['no'])] = (t['title'], len(lines), auto, bool(dec))
        out[k] = recs
    # 원문 전용 TXT
    tri_lines = {}
    for k in TRI:
        for t in parsed[k]:
            for l in t['lines']:
                tri_lines.setdefault(nl(l[0]), [l[0], house(l[1]), l[2]])
    stu_lines = {}
    for f in sorted((HERE / 'data/lyrics/spitz').glob('*.json')):
        if f.stem in rel:
            continue
        for t in json.loads(f.read_text(encoding='utf-8'))['tracks']:
            for st in t.get('stanzas', []):
                for l in st:
                    stu_lines.setdefault(nl(l[0]), l)
    def official(l):
        """정식판(정규 최종판·v5.6 번역본)에서 같은 원문 줄의 [원문, 발음, 번역]. 두 줄을 이어 쓴 줄은 나눠 찾아 잇는다."""
        m = stu_lines.get(nl(l)) or tri_lines.get(nl(l))
        if m:
            return m
        parts = [p for p in re.split(r'　+', l) if p]
        for cut in range(1, len(parts)):
            a, b = '　'.join(parts[:cut]), '　'.join(parts[cut:])
            ma, mb = stu_lines.get(nl(a)) or tri_lines.get(nl(a)), stu_lines.get(nl(b)) or tri_lines.get(nl(b))
            if ma and mb:
                return [l, (ma[1] + ' ' + mb[1]).strip(), (ma[2] + ' ' + mb[2]).strip()]
        return None

    for key_, (fname, rid, anchor, base_song) in JAO.items():
        title, st = parse_ja((SRC / fname).read_text(encoding='utf-8'))
        tri = JAO_TRI.get(key_)
        if tri and (SRC / tri).exists():
            t3, st3, probs = parse_tri_single((SRC / tri).read_text(encoding='utf-8'))
            ja_src = [nl(l) for s_ in st for l in s_]
            ja_tri = [nl(l[0]) for s_ in st3 for l in s_]
            stanzas = [[[l[0], house(l[1]), l[2]] for l in s_] for s_ in st3]
            flat = [l for s_ in stanzas for l in s_]
            om = [official(l[0]) for l in flat]
            shared = sum(1 for l, m in zip(flat, om) if m and [m[1], m[2]] == [l[1], l[2]])
            differ = [i for i, (l, m) in enumerate(zip(flat, om)) if m and [m[1], m[2]] != [l[1], l[2]]]   # 원문은 같은데 발음·번역이 다른 줄(있으면 검토 대상)
            rec = {'track': anchor, 'title': t3 or title, 'status': 'lyrics', 'edition': 'final', 'stanzas': stanzas,
                   'alt': {'txt': {'source': tri, 'stanzas': st3}, 'jaOnly': {'source': fname, 'stanzas': st}},
                   'review': {'status': 'txt-3line', 'mode': 'user-translation', 'pron': 'house-normalized', 'ko': 'user-provided',
                              'lines': len(flat), 'matchedLines': shared, 'sharedWithOfficial': shared, 'newLines': len(flat) - shared,
                              'autoPron': sum(1 for a, b in zip([l for s_ in st3 for l in s_], flat) if a[1] != b[1]),
                              'sourceMatch': ja_src == ja_tri, 'stanzaMatch': [len(x) for x in st] == [len(x) for x in st3], 'stanzaCount': len(stanzas), 'formatProblems': probs, 'sameJaDifferentPronKo': differ,
                              'noOfficialLine': [i for i, m in enumerate(om) if not m],
                              'note': '사용자 제공 3줄 1조 번역본(v5.6.1). 정식판과 같은 원문 줄은 v5.6 최종판의 발음·번역과 같은지 대조(sharedWithOfficial). '
                                      '달라진 줄의 번역은 사용자 작성 — 줄 단위 번역 검토는 하지 않음. 원문 전용 TXT는 alt.jaOnly로 보존.'},
                   'complete': {'ja': True, 'pron': all(l[1] for l in flat), 'ko': all(l[2] for l in flat)}}
            if base_song:   # 다른 가사 판본(초기판) — 곡의 lyricsVersions에 연결
                rec['song'] = base_song
                rec['lyricsVersion'] = key_
            out.setdefault(rid, []).append(rec)
            report['partial'][key_] = (rec['title'], shared, len(flat), 'tri', ja_src == ja_tri, probs)
            continue
        stanzas, hit = [], 0
        for s in st:
            cur = []
            for l in s:
                m = stu_lines.get(nl(l)) or tri_lines.get(nl(l))
                if not m:   # 두 줄을 이어 쓴 경우: 공백 기준으로 나눠 각각 찾는다
                    parts = [p for p in re.split(r'　+', l) if p]
                    for cut in range(1, len(parts)):
                        a, b = '　'.join(parts[:cut]), '　'.join(parts[cut:])
                        ma, mb = stu_lines.get(nl(a)) or tri_lines.get(nl(a)), stu_lines.get(nl(b)) or tri_lines.get(nl(b))
                        if ma and mb:
                            m = [l, (ma[1] + ' ' + mb[1]).strip(), (ma[2] + ' ' + mb[2]).strip()]
                            break
                if m:
                    hit += 1
                    cur.append([l, m[1], m[2]])
                else:
                    cur.append([l, '', ''])
            stanzas.append(cur)
        n = sum(len(s) for s in stanzas)
        rec = {'track': anchor, 'title': title, 'status': 'lyrics', 'edition': 'source', 'stanzas': stanzas, 'lyricsVersion': key_,
               'review': {'status': 'ja-only-source', 'mode': 'ja-only', 'matchedLines': hit, 'lines': n,
                          'note': '원문만 제공됨. 발음·번역은 사용자 제공 데이터와 원문이 같은 줄에서만 가져왔고 나머지는 비워 둠(새로 작성하지 않음).'},
               'complete': {'ja': True, 'pron': hit == n, 'ko': hit == n}}
        if base_song:
            rec['song'] = base_song
        out.setdefault(rid, []).append(rec)
        report['partial'][key_] = (title, hit, n)
    # v6.0 싱글 전용 곡
    srcs = parse_multi_ja((SRC / SINGLE_SRC).read_text(encoding='utf-8')) if (SRC / SINGLE_SRC).exists() else {}
    singles_out = {}
    for (sid, anchor), (song, tri) in SINGLE_TRI.items():
        if not (SRC / tri).exists():
            continue
        t3, st3, probs = parse_tri_single((SRC / tri).read_text(encoding='utf-8'))
        stanzas = [[[l[0], house(l[1]), l[2]] for l in s_] for s_ in st3]
        flat = [l for s_ in stanzas for l in s_]
        src_st = srcs.get(song, [])
        rec = {'track': anchor, 'title': t3 or song, 'song': song, 'status': 'lyrics', 'edition': 'final', 'stanzas': stanzas,
               'alt': {'txt': {'source': tri.split('/')[-1], 'stanzas': st3}, 'jaOnly': {'source': SINGLE_SRC.split('/')[-1], 'stanzas': src_st}},
               'review': {'status': 'txt-3line', 'mode': 'user-translation', 'pron': 'house-normalized', 'ko': 'user-provided', 'lines': len(flat),
                          'sourceMatch': [nl(l) for s_ in src_st for l in s_] == [nl(l[0]) for l in flat],
                          'stanzaMatch': [len(x) for x in src_st] == [len(x) for x in stanzas], 'stanzaCount': len(stanzas), 'formatProblems': probs,
                          'autoPron': sum(1 for a, b in zip([l for s_ in st3 for l in s_], flat) if a[1] != b[1]),
                          'note': '사용자 제공 3줄 1조 번역본(v6.0, 문맥 기반 초안 — 가창 청취 없음). 원문은 사용자 제공 원문 묶음과 줄·연 대조.'},
               'complete': {'ja': True, 'pron': all(l[1] for l in flat), 'ko': all(l[2] for l in flat)}}
        singles_out.setdefault(sid, []).append(rec)
        report['partial'][song] = (rec['title'], len(flat), len(stanzas), rec['review']['sourceMatch'], rec['review']['stanzaMatch'], probs)
    for (f_, a_), notes in AUDIO60.items():
        for r_ in (singles_out.get(f_, []) + out.get(f_, [])):
            if r_['track'] == a_:
                r_['review']['audioCheck'] = [{'line': i, 'word': w, 'note': n} for i, w, n in notes]
    for sid, recs in singles_out.items():
        data = {'about': '싱글 전용 곡 가사 데이터(v6.0) — tools/lyrics_import56.py 생성. 연구용 전용.', 'artist': 'spitz', 'slug': sid, 'album': sid,
                'generatedBy': 'tools/lyrics_import56.py', 'defaultEdition': 'final', 'publicRights': 'unconfirmed', 'tracks': sorted(recs, key=lambda r: r['track'])}
        (HERE / 'data/lyrics/spitz' / (sid + '.json')).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    for k, recs in out.items():
        data = {'about': '비정규 발매물 가사 데이터(v5.6) — tools/lyrics_import56.py 생성. 연구용 전용.', 'artist': 'spitz', 'slug': k,
                'album': rel[k]['id'], 'generatedBy': 'tools/lyrics_import56.py', 'defaultEdition': 'final', 'publicRights': 'unconfirmed', 'tracks': recs}
        (HERE / 'data/lyrics/spitz' / (k + '.json')).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    # 원문이 같은 정규 앨범 곡: alt.<release> 로 추가(최종판·기존 판본은 그대로)
    for sf, st, k, t in report['altAdded']:
        p = HERE / 'data/lyrics/spitz' / (sf + '.json')
        d = json.loads(p.read_text(encoding='utf-8'))
        for x in d['tracks']:
            if x['track'] == st:
                x.setdefault('alt', {})[k] = {'lines': t['lines'], 'source': TRI[k], 'note': 'v5.6 — 『%s』 TXT 판본(원문 동일)' % rel[k]['id']}
        p.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
    return report


if __name__ == '__main__':
    r = main()
    print('lyrics tracks', len(r['tracks']), 'shared', len(r['shared']), 'alt added', [(a, b, c) for a, b, c, _ in r['altAdded']])
    print('auto pron lines', sum(v[2] for v in r['tracks'].values()), 'of', sum(v[1] for v in r['tracks'].values()), 'reviewed', sum(1 for v in r['tracks'].values() if v[3]))
    print('ja-only', r['partial'])
