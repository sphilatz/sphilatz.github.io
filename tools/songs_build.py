#!/usr/bin/env python3
"""공통 곡 데이터(v5.6): data/songs/<artist>.json 생성.
입력: data/<artist>-discography.json(정규 앨범 수록곡) · data/releases/<artist>/*.json(비정규 발매물) · data/singles/<artist>.json(싱글)
      · data/songs/<artist>-overrides.json(별칭·버전·녹음·가사 판본 — 사람이 관리)
Song(곡) · Recording(녹음/믹스) · Appearance(수록 위치) · Lyrics Version(가사 판본)을 구분한다. 같은 곡이 여러 음반에 실려도 가사·해설은 한 곳(home)에만 둔다."""
import json, pathlib, re, sys, unicodedata
HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / 'tools'))
import artist_profile as AP

# home 규칙 — 스핏츠(호환 모드)는 v5.6에서 정한 값을 그대로 쓴다. 새 아티스트는 overrides의 "homeRules"로 정한다(없으면 GENERIC).
SPITZ_HOME_RULES = {'rank': {'studio': 0, 'special': 1, 'ep': 2, 'cyclehit': 3, 'other': 4},
                    'exclude': ['cyclehit-box-1991-2017', 'cyclehit-playlist-2025-1991', 'recycle-greatest-hits', 'kachofugetsu-plus', 'hibari-no-kokoro-indies', '99ep'],
                    'late': ['kachofugetsu-plus', 'hibari-no-kokoro-indies', '99ep']}
GENERIC_HOME_RULES = {'rank': {'studio': 0, 'special': 1, 'ep': 2, 'other': 4}, 'exclude': [], 'late': []}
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
    A = AP.get(artist)
    D = json.loads((HERE / ('data/%s-discography.json' % artist)).read_text(encoding='utf-8'))
    ovp = HERE / ('data/songs/%s-overrides.json' % artist)
    OV = json.loads(ovp.read_text(encoding='utf-8')) if ovp.exists() else {}
    aliases = OV.get('aliases', {})
    songs, order = {}, []

    def song(title):
        k = key(title)
        if k not in songs:
            songs[k] = {'id': k, 'title': title, 'appearances': [], 'singles': []}
            order.append(k)
        return songs[k]

    works = {w['id']: w for w in D['works']}
    rel_ids = {f.stem for f in (HERE / 'data/releases' / artist).glob('*.json')}
    # 1) 정규 앨범 (기존 페이지 · 곡 앵커 track-NN). v8.0: 발매물 파일(data/releases/<artist>/<id>.json)이 있는 정규 앨범은 2)에서 읽는다(새 아티스트 방식)
    for w in sorted([w for w in D['works'] if w['category'] == 'studio' and w['id'] not in rel_ids], key=lambda w: w['seq']):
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
    sgp = HERE / ('data/singles/%s.json' % artist)
    S = json.loads(sgp.read_text(encoding='utf-8')) if sgp.exists() else {'singles': []}
    for s in S['singles']:
        for t in s['tracks']:
            base, ver = split_title(t['title'], aliases)
            sg = song(t.get('song') if t.get('song') and t['song'] in aliases.values() else base)
            sg['singles'].append({'single': s['id'], 'no': s['no'], 'title': s['title'], 'date': s['date'], 'track': t['no'], 'role': t['role'], 'version': t.get('version') or ver, 'cover': s.get('cover'), 'digitalOnly': s['digitalOnly']})
    # 4) home(가사·해설을 두는 곳): 정규 앨범 > 스페셜·미니·EP > (기타 비제외 음반) > 싱글 > 베스트 앨범 독점곡(late)
    HR = SPITZ_HOME_RULES if A.legacy else dict(GENERIC_HOME_RULES, **OV.get('homeRules', {}))
    rank, excl, late = HR['rank'], set(HR['exclude']), set(HR['late'])
    homes_fixed = OV.get('home', {})
    for k in order:
        s = songs[k]
        if s['title'] in homes_fixed:
            h = homes_fixed[s['title']]
            s['home'] = h
            continue
        cands = [a for a in s['appearances'] if a['release'] not in excl]
        cands.sort(key=lambda a: (rank.get(a['category'], 9), a['date'] or ''))
        if cands:
            a = cands[0]
            s['home'] = {'type': 'release', 'release': a['release'], 'anchor': a['anchor']}
        elif s['singles']:
            x = s['singles'][0]
            s['home'] = {'type': 'single', 'single': x['single'], 'anchor': 'track-%02d' % x['track']}
        else:
            late_cands = [a for a in s['appearances'] if a['release'] in late]
            late_cands.sort(key=lambda a: (rank.get(a['category'], 9), a['date'] or ''))
            if late_cands:
                a = late_cands[0]
                s['home'] = {'type': 'release', 'release': a['release'], 'anchor': a['anchor']}
    # 5) 곡별 사람 관리 정보(커버 원곡·녹음·버전 비교·가사 판본)
    for title, info in OV.get('songs', {}).items():
        k = key(title)
        if k in songs:
            songs[k].update(info)
    # 5b) 음반·싱글 미수록 · 영상 작품 전용 오리지널 곡(별도 음반 발매 이력을 만들지 않고 영상 작품 home과 연결)
    for vo in OV.get('videoOriginals', []):
        title = vo['title']
        k = key(title)
        if k not in songs:
            songs[k] = {
                'id': k,
                'title': title,
                'appearances': [],
                'singles': [],
                'firstDate': vo.get('firstDate') or '',
                'releaseStatus': vo.get('releaseStatus') or 'video-only-original',
                'home': {'type': 'video', 'video': vo['video'], 'anchor': vo['anchor']},
            }
            order.append(k)
    out = {'about': '공통 곡 데이터(v5.6) — tools/songs_build.py 생성. 직접 고치지 말고 data/songs/%s-overrides.json과 원본 데이터를 고친다.' % artist,
           'counts': {'songs': len(order), 'appearances': sum(len(songs[k]['appearances']) for k in order), 'singleTracks': sum(len(songs[k]['singles']) for k in order)},
           'songs': [songs[k] for k in order]}
    (HERE / ('data/songs/%s.json' % artist)).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8', newline='\n')
    return out


if __name__ == '__main__':
    # 인자 없이 실행하면 status: active인 아티스트 모두(v8.0). 특정 아티스트만: songs_build.py <artist>
    for aid in (sys.argv[1:2] or [a.id for a in AP.active() if a.data('discography').exists()]):
        o = main(aid)
        print(aid, json.dumps(o['counts'], ensure_ascii=False))
