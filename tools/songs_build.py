#!/usr/bin/env python3
"""공통 곡 데이터(v5.6): data/songs/<artist>.json 생성.
입력: data/<artist>-discography.json(정규 앨범 수록곡) · data/releases/<artist>/*.json(비정규 발매물) · data/singles/<artist>.json(싱글)
      · data/songs/<artist>-overrides.json(별칭·버전·녹음·가사 판본 — 사람이 관리)
Song(곡) · Recording(녹음/믹스) · Appearance(수록 위치) · Lyrics Version(가사 판본)을 구분한다. 같은 곡이 여러 음반에 실려도 가사·해설은 한 곳(home)에만 둔다."""
import json, pathlib, re, sys, unicodedata
HERE = pathlib.Path(__file__).resolve().parent.parent
VER = re.compile(r'\s*[\(（]([^()（）]+)[\)）]\s*$')


def key(t):
    t = unicodedata.normalize('NFKC', t)
    return re.sub(r'[\s・･·~〜\-－_.!?！？☆★「」\'"]', '', t).lower()


def split_title(t, aliases):
    """'空も飛べるはず (Album Version)' → ('空も飛べるはず', 'Album Version'). 별칭(overrides.aliases)이 먼저."""
    if t in aliases:
        a = aliases[t]
        return a['song'], a.get('version')
    m = re.search(r'\s*-(\d{4}mix)-\s*$', t)
    if m:
        return t[:m.start()].strip(), '-%s-' % m.group(1)
    m = VER.search(t)
    if m and not re.fullmatch(r'ほし', m.group(1)):
        return t[:m.start()].strip(), m.group(1).strip()
    return t.replace('(ほし)', ''), None


def main(artist='spitz'):
    D = json.loads((HERE / ('data/%s-discography.json' % artist)).read_text(encoding='utf-8'))
    OV = json.loads((HERE / ('data/songs/%s-overrides.json' % artist)).read_text(encoding='utf-8'))
    aliases = OV.get('aliases', {})
    songs, order = {}, []

    def song(title):
        k = key(title)
        if k not in songs:
            songs[k] = {'id': k, 'title': title, 'appearances': [], 'singles': []}
            order.append(k)
        return songs[k]

    works = {w['id']: w for w in D['works']}
    # 1) 정규 앨범 (기존 페이지 · 곡 앵커 track-NN)
    for w in sorted([w for w in D['works'] if w['category'] == 'studio'], key=lambda w: w['seq']):
        for i, t in enumerate(w.get('tracks', [])):
            base, ver = split_title(t, aliases)
            song(base)['appearances'].append({'release': w['id'], 'category': 'studio', 'anchor': 'track-%02d' % (i + 1), 'no': i + 1, 'title': t, 'version': ver, 'date': w['date']})
    # 2) 비정규 발매물
    for f in sorted((HERE / 'data/releases' / artist).glob('*.json')):
        r = json.loads(f.read_text(encoding='utf-8'))
        w = works.get(r['id'], {})
        for di, d in enumerate(r['discs']):
            pre = ('d%d-' % (di + 1)) if len(r['discs']) > 1 else ''
            for t in d['tracks']:
                base, ver = split_title(t['title'], aliases)
                base = t.get('song') or base
                ver = t.get('version') or ver
                song(base)['appearances'].append({'release': r['id'], 'category': w.get('category'), 'anchor': '%strack-%02d' % (pre, t['no']), 'no': t['no'], 'disc': di + 1 if pre else None, 'title': t['title'], 'version': ver, 'date': w.get('date')})
        for e in r.get('editions', []):
            for t in e.get('bonus', []):
                base, ver = split_title(t['title'], aliases)
                base = t.get('song') or base
                ver = t.get('version') or ver
                song(base)['appearances'].append({'release': r['id'], 'category': w.get('category'), 'anchor': 'bonus-%02d' % t['no'], 'no': t['no'], 'edition': e['label'], 'title': t['title'], 'version': ver, 'date': e.get('date')})
    # 3) 싱글
    S = json.loads((HERE / ('data/singles/%s.json' % artist)).read_text(encoding='utf-8'))
    for s in S['singles']:
        for t in s['tracks']:
            base, ver = split_title(t['title'], aliases)
            sg = song(t.get('song') if t.get('song') and t['song'] in aliases.values() else base)
            sg['singles'].append({'single': s['id'], 'no': s['no'], 'title': s['title'], 'date': s['date'], 'track': t['no'], 'role': t['role'], 'version': t.get('version') or ver, 'cover': s.get('cover'), 'digitalOnly': s['digitalOnly']})
    # 4) home(가사·해설을 두는 곳): 정규 앨범 > 스페셜·미니·EP > CYCLE HIT 신곡/특전 > 싱글
    rank = {'studio': 0, 'special': 1, 'ep': 2, 'cyclehit': 3, 'other': 4}
    homes_fixed = OV.get('home', {})
    for k in order:
        s = songs[k]
        if s['title'] in homes_fixed:
            h = homes_fixed[s['title']]
            s['home'] = h
            continue
        cands = [a for a in s['appearances'] if a['release'] not in ('cyclehit-box-1991-2017', 'cyclehit-playlist-2025-1991', 'recycle-greatest-hits', 'kachofugetsu-plus', 'hibari-no-kokoro-indies', '99ep')]
        cands += [a for a in s['appearances'] if a['release'] in ('kachofugetsu-plus', 'hibari-no-kokoro-indies', '99ep')]
        cands.sort(key=lambda a: (rank.get(a['category'], 9), a['date'] or ''))
        if cands:
            a = cands[0]
            s['home'] = {'type': 'release', 'release': a['release'], 'anchor': a['anchor']}
        elif s['singles']:
            x = s['singles'][0]
            s['home'] = {'type': 'single', 'single': x['single'], 'anchor': 'track-%02d' % x['track']}
    # 5) 곡별 사람 관리 정보(커버 원곡·녹음·버전 비교·가사 판본)
    for title, info in OV.get('songs', {}).items():
        k = key(title)
        if k in songs:
            songs[k].update(info)
    out = {'about': '공통 곡 데이터(v5.6) — tools/songs_build.py 생성. 직접 고치지 말고 data/songs/%s-overrides.json과 원본 데이터를 고친다.' % artist,
           'counts': {'songs': len(order), 'appearances': sum(len(songs[k]['appearances']) for k in order), 'singleTracks': sum(len(songs[k]['singles']) for k in order)},
           'songs': [songs[k] for k in order]}
    (HERE / ('data/songs/%s.json' % artist)).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    return out


if __name__ == '__main__':
    o = main(*(sys.argv[1:2] or ['spitz']))
    print(json.dumps(o['counts'], ensure_ascii=False))
