#!/usr/bin/env python3
"""비정규 발매물·싱글 상세 페이지 (v5.6)

정규 앨범 18장(tools/migrate_album.py)과 같은 디자인·마크업으로, 기존 HTML 없이 데이터에서 페이지를 만든다.
  음반: spitz/albums/<id>/index.html      ← data/releases/spitz/<id>.json · data/content/<id>.json · data/lyrics/spitz/<id>.json
  싱글: spitz/singles/single-NN/index.html ← data/singles/spitz.json
곡 정보(크레딧·관련 싱글·버전 비교·가사·영상)는 공통 곡 데이터(data/songs/spitz.json, tools/songs_build.py)에서 가져온다.
가사·해설은 곡의 home(대표 수록 위치) 한 곳에만 두고, 다른 음반의 같은 곡은 home으로 연결한다 — 같은 데이터를 두 번 관리하지 않는다.
공개용(--no-notes): 공개 권한이 확인된 곡(data/lyrics-public.json) 외에는 가사 카드가 없고, 보류 항목을 출력하지 않는다.
사용: python3 tools/release_render.py [--out DIR] [--no-notes]
표준 라이브러리만 사용한다."""
import argparse, html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import migrate_album as M
import content_render as CR
import lyrics_render as LR
import live_render as LV
from songs_build import key as skey

HERE = pathlib.Path(__file__).resolve().parent.parent
esc = lambda s: html.escape(str(s), quote=False)
attr = lambda s: html.escape(str(s), quote=True)
TYPE_KO = {'Special Album': '스페셜 앨범', 'Mini Album': '미니 앨범', 'EP': 'EP', 'Single Collection': '싱글 컬렉션', 'Box Set': 'BOX 세트',
           'Digital Playlist': '디지털 플레이리스트', 'Best Album': '베스트 앨범(레코드 회사 기획)', 'Mini Album (Indies)': '인디즈 미니 앨범', 'Single': '싱글'}
ROLE_KO = {'title': '표제곡', 'double-a': '양A면', 'coupling': '커플링'}
FULL_CATS = ('special', 'ep')          # 모든 곡에 곡 항목을 두는 분류(신곡·커플링 모음). 컴필레이션은 home 곡·고유 판본만.


def ordn(n):
    return '%d%s' % (n, {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10 if n % 100 not in (11, 12, 13) else 0, 'th'))


def fdate(d):
    return (d or '').replace('-', '.')


def eyebrow_of(w):
    if w['category'] == 'studio':
        return 'Studio Album %d' % w['seq']
    if w['category'] == 'singles':
        return '%s Single' % ordn(w['seq'])
    if w['category'] == 'special':
        return 'Special Album %d' % w['seq']
    return w['type']


class Ctx:
    def __init__(self, research):
        self.research = research
        self.D = json.loads((HERE / 'data/spitz-discography.json').read_text(encoding='utf-8'))
        self.works = {w['id']: w for w in self.D['works']}
        self.S = json.loads((HERE / 'data/singles/spitz.json').read_text(encoding='utf-8'))['singles']
        self.singles = {s['id']: s for s in self.S}
        self.songs = {s['id']: s for s in json.loads((HERE / 'data/songs/spitz.json').read_text(encoding='utf-8'))['songs']}
        self.rel = {f.stem: json.loads(f.read_text(encoding='utf-8')) for f in sorted((HERE / 'data/releases/spitz').glob('*.json'))}
        self.VIDS, self.VTYPES, self.ALLOWED = M.load_video_audit()
        self.PUBLIC = LR.public_allowlist()
        self.credits = {}
        cp = HERE / 'data/credits/spitz.json'
        if cp.exists():
            for a in json.loads(cp.read_text(encoding='utf-8'))['albums']:
                for t in a['tracks']:
                    self.credits[(a['slug'], t['track'])] = t
        self.lyr = {}
        cp2 = HERE / 'data/lyrics/compare/spitz.json'   # 연구용 전용(가사 원문 구절) — 공개 빌드에서는 읽지 않는다
        self.lcmp = json.loads(cp2.read_text(encoding='utf-8'))['pairs'] if (research and cp2.exists()) else {}
        self.cards = {}          # 자리표시 → 가사 카드 HTML (mark_ja 뒤에 끼운다)
        self.by_place = {(a['release'], a['anchor']): sg for sg in self.songs.values() for a in sg['appearances']}
        self.by_single = {(x['single'], x['track']): sg for sg in self.songs.values() for x in sg['singles']}
        self.live = LV.load()                                   # v6.0: 라이브·영상 작품
        self.live_idx = LV.song_index(self.live) if self.live else {}

    def live_block(self, R, sg):
        """곡 항목의 「라이브·영상 수록」 미니 카드(접기). 수록 영상이 없으면 빈 문자열."""
        return LV.live_block(self, R, sg, self.live, self.live_idx) if (self.live and sg) else ''

    def lyrics(self, rid):
        if rid not in self.lyr:
            self.lyr[rid] = LR.load('spitz', rid)
        return self.lyr[rid]

    def song(self, title):
        return self.songs.get(skey(title))

    def href(self, R, rid, anchor=None):
        tail = ('#' + anchor) if anchor else ''
        if rid in self.singles:
            return '%sspitz/singles/%s/index.html%s' % (R, rid, tail)
        w = self.works.get(rid)
        if w and w.get('page') and w.get('pageStatus') == 'v5':
            return '%s%s%s' % (R, w['page'], tail)
        return None

    def home_label(self, sg):
        h = sg.get('home', {})
        if h.get('type') == 'single':
            s = self.singles[h['single']]
            return '%s Single 「%s」' % (ordn(s['no']), s['title']), h['single'], h['anchor']
        w = self.works.get(h.get('release'), {})
        a = h.get('anchor', '')
        m = re.search(r'(\d+)$', a)
        tail = (' 보너스 %d' % int(m.group(1))) if a.startswith('bonus') else ((' TRACK %d' % int(m.group(1))) if m else '')
        return '『%s』%s' % (w.get('title', h.get('release')), tail), h.get('release'), a

    def credit_html(self, sg, writing_only=False):
        """곡 크레딧 한 줄. writing_only: 다른 녹음(데모·인디즈판·별도 믹스 등) — 편곡은 녹음마다 다를 수 있으므로 작사·작곡만 쓴다."""
        h = sg.get('home', {})
        rec = self.credits.get((h.get('release'), h.get('anchor')))
        if writing_only:
            roles = ((rec or {}).get('roles') or (sg.get('credits') or {}).get('roles') or {})
            roles = {k: v for k, v in roles.items() if k in ('lyrics', 'music') and v}
            return (M.credit_line({'roles': roles}) + ' · 이 판의 편곡 표기는 확인하지 못함') if roles else ''
        if rec and rec.get('roles'):
            return M.credit_line(rec)
        c = sg.get('credits')
        if not (c and c.get('roles')):
            return ''
        r = dict(c['roles'])
        join = r.pop('arrangementJoin', None) or c.get('arrangementJoin')
        line = M.credit_line({'roles': r})
        if join == 'with' and r.get('arrangement'):
            line = line.replace(' &amp; <span lang="ja">スピッツ</span>', ' with <span lang="ja">スピッツ</span>')
        if r.get('strings'):
            line += ' · 스트링스 편곡 ' + ' &amp; '.join('<span lang="ja">%s</span>' % esc(n) for n in r['strings'])
        if c.get('note'):
            line += ' <small class="muted">(%s)</small>' % esc(c['note'])
        return line

    # ---- 관련 항목 미니 카드 (64px 재킷) ---------------------------------------------
    def mini(self, R, items):
        li = ''.join('<li><a href="%s"><span class="rel-cover">%s</span><span class="rel-text"><small>%s</small><b lang="ja">%s</b></span></a></li>'
                     % (attr(h), ('<img src="%sassets/covers/spitz/%s" alt="" width="64" height="64" loading="lazy" decoding="async">' % (R, attr(c))) if c
                        else '<span class="rel-empty" aria-hidden="true"></span>', m, esc(t)) for h, c, m, t in items)
        return '<ul class="rel-list">%s</ul>' % li

    def related_singles(self, R, sg, exclude=None):
        items, seen = [], set()
        for x in sg.get('singles', []):
            if x['single'] == exclude or (x['single'], x['track']) in seen:
                continue
            seen.add((x['single'], x['track']))
            meta = '%s Single · <span class="num">%s</span> · %s%s%s' % (ordn(x['no']), fdate(x['date']), ROLE_KO.get(x['role'], x['role']),
                                                                       (' · %s' % esc(x['version'])) if x.get('version') else '', ' · 배신' if x.get('digitalOnly') else '')
            items.append((self.href(R, x['single'], 'track-%02d' % x['track']), self.singles[x['single']].get('cover'), meta, x['title']))
        if not items:
            return ''
        return '<div class="rel-block"><div class="label">관련 싱글</div>%s</div>' % self.mini(R, items)

    def appearances(self, R, sg, exclude=None, skip=(), label='수록 음반'):
        items, seen = [], set()
        for a in sorted(sg.get('appearances', []), key=lambda a: a.get('date') or ''):
            if a['release'] == exclude or a['release'] in seen or a['release'] in skip:
                continue
            w = self.works.get(a['release'])
            h = self.href(R, a['release'], a['anchor']) if w else None
            if not h:
                continue
            seen.add(a['release'])
            meta = '%s · <span class="num">%s</span>%s' % (esc(eyebrow_of(w)), fdate(w['date'])[:4], (' · %s' % esc(a['version'])) if a.get('version') else '')
            items.append((h, w.get('cover'), meta, w['title']))
        if not items:
            return ''
        return '<div class="rel-block"><div class="label">%s</div>%s</div>' % (label, self.mini(R, items))

    def versions(self, R, sg):
        vs = sg.get('versions')
        if not vs:
            return ''
        rows = []
        for v in vs:
            where = []
            for w in v.get('where', []):
                h = self.href(R, w)
                lab = ('%s Single' % ordn(self.singles[w]['no'])) if w in self.singles else '『<span lang="ja">%s</span>』' % esc(self.works.get(w, {}).get('title', w))
                where.append(('<a href="%s">%s</a>' % (attr(h), lab)) if h else lab)
            rows.append('<tr><th scope="row" data-l="버전">%s</th><td data-l="수록">%s</td><td data-l="확인된 차이">%s</td></tr>'
                        % (esc(v['label']), ', '.join(where) or '—', esc(v['diff']) if v.get('diff') else '<span class="muted">비교 기준</span>'))
        return ('<details class="versions"><summary>발매 버전 비교 <span class="muted">%d</span></summary><div class="table-wrap"><table class="data-table stack">'
                '<thead><tr><th scope="col">버전</th><th scope="col">수록</th><th scope="col">확인된 차이</th></tr></thead><tbody>%s</tbody></table></div>'
                '<p class="tracklist-note">공식 표기·자료로 확인한 차이만 적었다. 음원을 직접 들어 비교하지 않았다.</p></details>' % (len(vs), ''.join(rows)))

    def lyrics_compare(self, R, sg, page_id, anchor):
        """가사 버전 비교(v5.6.1): 초기판 ↔ 정식판. 두 판 링크(양방향) + 표.
        공개용: 원문 없이 바뀐 위치·성격 요약(overrides.lyricsCompare). 연구용: 원문 구절·비교 문서 해석(data/lyrics/compare)까지."""
        lc = (sg or {}).get('lyricsCompare')
        if not lc:
            return ''
        def ref(x, kind):
            here = x['release'] == page_id and x['anchor'] == anchor
            h = '#' + x['anchor'] if x['release'] == page_id else self.href(R, x['release'], x['anchor'])
            lab = '<span lang="ja">%s</span>' % esc(x['label'])
            return '<li><span class="k">%s</span> %s <small class="muted">%s%s</small></li>' % (
                kind, ('<a href="%s">%s</a>' % (attr(h), lab)) if h else lab, esc(x['where']), ' · 이 항목' if here else '')
        links = '<ul class="lc-links">%s%s</ul>' % (ref(lc['early'], '초기판'), ref(lc['official'], '정식판'))
        rows = ''.join('<tr><th scope="row" data-l="위치">%s</th><td data-l="바뀐 점">%s</td></tr>' % (esc(r['where']), esc(r['summary'])) for r in lc['rows'])
        table = ('<div class="table-wrap"><table class="data-table stack"><thead><tr><th scope="col">위치</th><th scope="col">바뀐 점(요약)</th></tr></thead>'
                 '<tbody>%s</tbody></table></div>' % rows)
        rp = self.lcmp.get(lc['id'])
        research = ''
        if rp:
            rr = ''.join('<tr><th scope="row" data-l="위치">%s</th><td data-l="초기판" lang="ja">%s</td><td data-l="정식판" lang="ja">%s</td><td data-l="의미 변화">%s</td></tr>'
                         % (esc(r['where']), esc(r['early']), esc(r['official']), esc(r['meaning'])) for r in rp['rows'])
            research = ('<div class="lc-research" data-status="draft"><div class="label"><span class="badge badge--draft">연구본 전용</span> 원문 대조</div>'
                        '<div class="table-wrap"><table class="data-table stack"><thead><tr><th scope="col">위치</th><th scope="col">초기판</th><th scope="col">정식판</th>'
                        '<th scope="col">의미 변화</th></tr></thead><tbody>%s</tbody></table></div><p class="tracklist-note">비교 분석 문서의 해석: %s</p>'
                        '<p class="tracklist-note">출처: 사용자 제공 비교 분석 문서(2026-12-05) — 변경 위치·개수는 가사 데이터 구절 대조로 확인. 편집자의 독해이며 멤버의 확인된 발언이 아니다.</p></div>'
                        % (rr, esc(rp['reading'])))
        return ('<section class="lyr-compare" aria-labelledby="lc-%s-%s"><h4 class="lc-title" id="lc-%s-%s">가사 버전 비교 <small class="muted">%s</small></h4>%s%s'
                '<p class="lc-common">%s</p><p class="tracklist-note">%s</p>%s</section>'
                % (lc['id'], anchor, lc['id'], anchor, esc(lc['stats']), links, table, esc(lc['common']), esc(lc['note']), research))

    def videos_html(self, name, slug, aid, types=None):
        vids = M.track_videos(self.VIDS, self.VTYPES, self.ALLOWED, slug, aid)
        if types:
            vids = [(v, a) for v, a in vids if a['type'] in types]
        if not vids:
            return '', []
        VT, AL = self.VTYPES, self.ALLOWED

        def vlabel(a):
            return VT[a['type']]['label'] + ((' · ' + a['versionNote']) if a.get('versionNote') else '')

        def vinfo(a):
            bits = ['<span class="mv-kind">%s</span>' % VT[a['type']]['label']]
            lv = a.get('live') or {}
            for k in ('event', 'date', 'venue'):
                if lv.get(k):
                    bits.append('<span>%s</span>' % esc(lv[k].replace('-', '.') if k == 'date' else lv[k]))
            if a.get('versionNote'):
                bits.append('<span>%s</span>' % esc(a['versionNote']))
            bits.append('<span class="mv-src">출처: %s</span>' % esc(AL[a['channelId']]['name']))
            return '<p class="mv-info">%s</p>' % ''.join(bits)
        mv = ''.join('<div class="mv-item" data-type="%s"><div class="mv" data-yt="%s" data-type="%s" data-label="%s" data-play="%s" data-title="%s">'
                     '<a href="https://www.youtube.com/watch?v=%s" target="_blank" rel="noopener noreferrer">YouTube에서 %s 보기</a></div>%s</div>'
                     % (a['type'], v, a['type'], attr(vlabel(a)), attr(VT[a['type']]['play']), attr('%s — %s' % (name, vlabel(a))), v, esc(vlabel(a)), vinfo(a))
                     for v, a in vids)
        if len(vids) > 1:
            mv = '<div class="mv-group" aria-label="공식 영상 %d편">%s</div>' % (len(vids), mv)
        return mv, vids

    def lyric_card(self, rid, anchor, name, cid):
        """(자리표시, 곡 정보 라벨). 참조(ref)는 따라가서 원본 한 벌을 쓴다. 공개용은 공개 허용 목록에 있는 곡만."""
        rec = self.lyrics(rid).get(anchor) if rid else None
        src = (rid, anchor)
        if rec and rec.get('status') == 'ref':
            src = (rec['ref']['file'], rec['ref']['track'])
            rec = self.lyrics(src[0]).get(src[1])
        if not rec:
            return '', ''
        if rec.get('status') in ('instrumental', 'no-lyrics'):
            return '', LR.meta_label(rec)
        if rec.get('status') != 'lyrics' or not (self.research or ('spitz', src[0], src[1]) in self.PUBLIC):
            return '', ''
        nmiss = sum(1 for st in rec['stanzas'] for l in st if not (l[1] and l[2]))
        note = (' · <span class="lyr-miss">발음·번역 자료 없는 줄 %d</span>' % nmiss) if nmiss else ''
        key = '<!--LYRICS:%s-->' % cid
        self.cards[key] = LR.card(cid, name, rec['stanzas'], legend_note=note, edition=rec.get('edition', ''))
        return key, ''

    def song_article(self, R, page_id, anchor, no_label, meta_label, t, sg, full, story='', single_ctx=False):
        name = t['title']
        tags = []
        if single_ctx:
            tags.append(ROLE_KO.get(t.get('role'), ''))
        if t.get('version') and t['version'] not in name:
            tags.append('<span class="tag">%s</span>' % esc(t['version']))
        if (sg or {}).get('cover'):
            tags.append('<span class="tag">커버 · 원곡 <span lang="ja">%s</span></span>' % esc(sg['cover']['originalArtist']))
        own = sg and sg.get('home', {}).get(('single' if single_ctx else 'release')) == page_id and sg['home'].get('anchor') == anchor
        credit = self.credit_html(sg, writing_only=bool(t.get('version')) and not own) if sg else ''
        mv, lyr, vids_meta = '', '', ''
        if full:
            mv, vids = self.videos_html(name, page_id, anchor)
            if vids:
                vids_meta = ' · ' + ' / '.join(dict.fromkeys(self.VTYPES[a['type']]['label'] for v, a in vids))
            lyr, lab = self.lyric_card(page_id, anchor, name, anchor)
            if lab:
                tags.append('<span class="tag">%s</span>' % esc(lab))
        rel = []
        if sg:
            rel.append(self.related_singles(R, sg, exclude=page_id if single_ctx else None))
            if single_ctx:
                rel.append(self.appearances(R, sg))
            if full or single_ctx:
                rel.append(self.live_block(R, sg))
        link = ''
        if sg and sg.get('home') and not own:   # home이 다른 곳이면 늘 연결(공개본처럼 가사 카드가 없을 때도 빈 항목이 되지 않게)
            lab, hr, ha = self.home_label(sg)
            h = self.href(R, hr, ha)
            if h and hr != page_id:
                link = '<p class="song-link">가사·곡 해설 → <a href="%s" lang="ja">%s</a></p>' % (attr(h), esc(lab))
        head = ('<header class="song-head"><span class="no" aria-hidden="true">%s</span><div><h3 id="%s-t" lang="ja">%s</h3>'
                '<div class="meta">%s%s%s</div>%s</div></header>'
                % (no_label, anchor, esc(name), meta_label, ''.join(' · ' + x for x in tags if x), vids_meta,
                   ('<div class="song-credit">%s</div>' % credit) if credit else ''))
        vers = self.versions(R, sg) if (sg and full) else ''
        if sg and (full or single_ctx or t.get('version')):
            vers += self.lyrics_compare(R, sg, page_id, anchor)
        relh = ''.join(rel)
        relh = ('<div class="rel-row">%s</div>' % relh) if relh else ''
        return '<article class="song%s" id="%s" aria-labelledby="%s-t">%s<div class="song-body">%s%s%s%s%s%s</div></article>' % (
            '' if full else ' song--compact', anchor, anchor, head, mv, lyr, link, story, vers, relh)


def refs_html(refs):
    if not refs.order:
        return ''
    items = []
    for k in refs.order:
        d = refs.defs[k]
        n = refs.num(k)
        t = esc(d['title'])
        t = ('<a href="%s" target="_blank" rel="noopener noreferrer">%s</a>' % (attr(d['url']), t)) if d.get('url') else t
        meta = ' · '.join(x for x in (d.get('pub'), d.get('date'), d.get('kind')) if x)
        items.append('<li id="ref-%d">%s<span class="use">%s</span>%s<span class="use">참고 항목: %s</span></li>' % (
            n, t, esc(meta), ('<span class="use">%s</span>' % esc(d['note'])) if d.get('note') else '', esc(', '.join(refs.used.get(k, [])))))
    return '<ol class="refs" start="%d">%s</ol>' % (refs.start, ''.join(items))


def section(sid, title, inner, meta=''):
    return ('<section class="section wrap" id="%s" aria-labelledby="h-%s"><div class="section-head"><h2 id="h-%s">%s</h2>%s</div>%s</section>'
            % (sid, sid, sid, esc(title), ('<span class="meta">%s</span>' % meta) if meta else '', inner))


def pager_links(prev, nxt, href, label, ends):
    a = ('<a class="prev" href="%s"><span><small>← 이전 · %s</small><b lang="ja">%s</b></span></a>' % (attr(href(prev)), esc(label(prev)), esc(prev['title']))) if prev \
        else '<span class="end">%s</span>' % ends[0]
    b = ('<a class="next" href="%s"><span><small>다음 → · %s</small><b lang="ja">%s</b></span></a>' % (attr(href(nxt)), esc(label(nxt)), esc(nxt['title']))) if nxt \
        else '<span class="end">%s</span>' % ends[1]
    return a + b


def page_shell(cx, R, page_id, eyebrow, title, subtitle, ko, cover, cover_alt, info_rows, switch, toc, body, pager, desc):
    info = ''.join('<tr><th scope="row">%s</th><td>%s</td></tr>' % (esc(k), v) for k, v in info_rows)
    if cover:
        cov = '<div class="cover cover--hero is-contain"><img src="%s" alt="%s" width="800" height="800" fetchpriority="high"></div>' % (attr(cover), attr(cover_alt))
    else:
        cov = ('<div class="cover cover--hero is-empty" role="img" aria-label="%s (재킷 이미지 없음)"><span lang="ja">%s<small>재킷 이미지 없음</small></span></div>'
               % (attr(title), esc(title)))
    page = ('<!DOCTYPE html>\n<html lang="ko" data-root="{R}" data-album="{pid}">\n<head>\n{HEAD}\n'
            '<title>{t} | スピッツ | SPHILATZ MUSIC ARCHIVE</title>\n<meta name="description" content="{desc}">\n'
            '<meta property="og:type" content="music.album"><meta property="og:title" content="{t} — スピッツ">\n<meta property="og:description" content="{desc}">{ogimg}\n'
            '</head>\n<body>\n{header}\n<main id="main">\n'
            '<section class="album-hero" aria-labelledby="album-title"><div class="wrap">\n<figure class="cover-stack" data-cover-switch style="margin:0">\n{cov}\n{switch}\n</figure>\n<div>\n'
            '<p class="eyebrow"><a href="{R}spitz/index.html" lang="ja">スピッツ</a> · {eyebrow}</p>\n<h1 id="album-title" lang="ja">{t}</h1>\n{sub}<p class="ko">{ko}</p>\n'
            '<table class="info-table"><caption class="sr-only">기본 정보</caption>{info}</table>\n</div>\n</div></section>\n'
            '<nav class="toc" aria-label="페이지 목차"><div class="wrap">{toc}</div></nav>\n{body}\n'
            '<nav class="wrap pager" data-pager="{pid}" aria-label="이전·다음">{pager}</nav>\n</main>\n{footer}\n</body>\n</html>\n').format(
        R=R, pid=page_id, HEAD=M.HEAD.format(R=R), t=esc(title), desc=attr(desc), ogimg=('<meta property="og:image" content="%s">' % attr(cover)) if cover else '',
        header=M.header(R, 'spitz'), cov=cov, switch=switch, eyebrow=esc(eyebrow), sub=('<p class="sub" lang="en">%s</p>\n' % esc(subtitle)) if subtitle else '',
        ko=ko, info=info, toc=toc, body=body, pager=pager, footer=M.FOOTER)
    page = M.mark_ja(page)
    for k, v in cx.cards.items():
        page = page.replace(k, v)
    cx.cards = {}
    return page


def cover_switch(R, w, cover):
    if not w.get('editions'):
        return ''
    btns = ['<button class="chip" type="button" aria-pressed="true" data-cover-src="%s" data-cover-alt="%s" data-cover-caption="%s">오리지널 %s</button>'
            % (attr(cover), attr(w['title'] + ' 재킷'), attr('오리지널 · ' + w['date'][:4]), w['date'][:4])]
    for e in w['editions']:
        cap = '%s · %s%s' % (e['label'], fdate(e['date']), ' · 저해상도 이미지(고해상도 미제공)' if e.get('coverQuality') == 'low' else '')
        if e.get('source'):
            cap += ' · <a href="%s" target="_blank" rel="noopener noreferrer">공식 자료</a>' % e['source']
        btns.append('<button class="chip" type="button" aria-pressed="false" data-cover-src="%s" data-cover-alt="%s" data-cover-caption="%s">%s</button>'
                    % (attr(R + 'assets/covers/spitz/' + (e.get('coverLarge') or e['cover'])), attr(w['title'] + ' ' + e['label'] + ' 재킷'), attr(cap), esc(e['label'])))
    return '<div class="chip-row" role="group" aria-label="재킷 전환">%s</div><figcaption>오리지널 · %s</figcaption>' % (''.join(btns), w['date'][:4])


def low_caption(w):
    """v6.0.4: 저해상도 원본뿐인 재킷 — 고해상도로 취급하지 않는다는 것을 상단 그림 설명으로 밝힌다(확대본을 만들지 않음)"""
    if w.get('coverQuality') != 'low' or not w.get('cover'):
        return ''
    return '<figcaption>저해상도 원본 재킷(고해상도 미제공 · 확대 가공 없음)</figcaption>'


def render_release(cx, rid, out_root):
    r, w = cx.rel[rid], cx.works[rid]
    R = '../../../'
    content = CR.load(rid) or {}
    refs = CR.Refs(content.get('refs', {}), 1)
    research = cx.research
    body, toc = [], []
    intro = content.get('intro', [])
    if intro:
        ov = '<p class="lead">%s</p>' % intro[0] + ('<div class="prose intro-more">%s</div>' % CR.paras(intro[1:]) if intro[1:] else '')
        ov = CR.attach(ov, refs.line(content.get('introRefs'), '음반 소개')) + CR.table(content.get('introTable'))
        body.append(section('overview', '음반 소개', ov))
        toc.append(('overview', '음반 소개'))
    st_html, st_toc = CR.story(content, refs, R, research) if content.get('story') else ('', None)
    if st_html:
        body.append(st_html)
        toc.append(st_toc)
    full_cat = w['category'] in FULL_CATS
    lyr = cx.lyrics(rid)
    tl_parts, articles = [], []
    multi = len(r['discs']) > 1
    ntr = 0
    for di, d in enumerate(r['discs']):
        items = []
        for t in d['tracks']:
            ntr += 1
            anchor = ('d%d-track-%02d' % (di + 1, t['no'])) if multi else 'track-%02d' % t['no']
            sg = cx.song(t.get('song') or t['title'])
            home = (sg or {}).get('home', {})
            own = home.get('release') == rid and home.get('anchor') == anchor
            full = own or (lyr.get(anchor) or {}).get('status') in ('lyrics', 'ref', 'instrumental', 'no-lyrics')
            show = full or (full_cat and not multi)
            sub = []
            if t.get('origin'):
                sub.append(esc(t['origin']))
            if (sg or {}).get('cover'):
                sub.append('원곡 <span lang="ja">%s</span>' % esc(sg['cover']['originalArtist']))
            if show:
                link, arrow = '#' + anchor, ''
            else:
                hr, ha = (cx.home_label(sg)[1:] if sg and sg.get('home') else (None, None))
                link = cx.href(R, hr, ha) or '#'
                arrow = '<span class="go" aria-hidden="true">→</span>'
            ver = (' <small class="ver">%s</small>' % esc(t['version'])) if t.get('version') and t['version'] not in t['title'] else ''
            items.append('<li><a href="%s"><span class="no">%d</span><span class="t"><span lang="ja">%s</span>%s%s</span><span></span><span class="d">%s</span></a></li>'
                         % (attr(link), t['no'], esc(t['title']), ver, ('<small class="credit">%s</small>' % ' · '.join(sub)) if sub else '', arrow))
            if show:
                no_label = ('%d-%02d' % (di + 1, t['no'])) if multi else '%02d' % t['no']
                story = CR.song_story(content, anchor, 'TRACK %s %s' % (no_label, t['title']), refs, research)
                articles.append(cx.song_article(R, rid, anchor, no_label, ('DISC %d · TRACK %d' % (di + 1, t['no'])) if multi else 'TRACK %d' % t['no'], t, sg, full, story))
        head = ''
        if d.get('title'):
            lk = cx.href(R, d['link']) if d.get('link') else None
            head = '<h3 class="disc-title" id="disc-%d">%s%s</h3>' % (di + 1, esc(d['title']), (' <a class="disc-link" href="%s">음반 페이지 →</a>' % attr(lk)) if lk else '')
        tl_parts.append('%s<ol class="tracklist">%s</ol>' % (head, ''.join(items)))
    bonus_html = ''
    for e in r.get('editions', []):
        if not e.get('bonus'):
            continue
        items = []
        for t in e['bonus']:
            anchor = 'bonus-%02d' % t['no']
            sg = cx.song(t.get('song') or t['title'])
            items.append('<li><a href="#%s"><span class="no">%d</span><span class="t"><span lang="ja">%s</span>%s</span><span></span><span class="d"></span></a></li>'
                         % (anchor, t['no'], esc(t['title']), ('<small class="credit">%s</small>' % esc(t['origin'])) if t.get('origin') else ''))
            story = CR.song_story(content, anchor, '보너스 %s' % t['title'], refs, research)
            articles.append(cx.song_article(R, rid, anchor, 'B%d' % t['no'], '%s 보너스 CD · TRACK %d' % (esc(e['label']), t['no']), t, sg, True, story))
        bonus_html += ('<h3 class="disc-title" id="bonus">%s 보너스 CD <small class="muted"><span class="num">%s</span> · <span class="num">%s</span></small></h3>'
                       '<ol class="tracklist tracklist--bonus">%s</ol><p class="tracklist-note">이 판에만 실린 곡이다. 통상반·리마스터판·BOX의 수록곡 수에는 들어가지 않는다.</p>'
                       % (esc(e['label']), fdate(e['date']), esc(e.get('catalog') or ''), ''.join(items)))
    note = '' if full_cat and not multi else ('<p class="tracklist-note">→ 표시 곡은 가사·곡 해설이 있는 원래 수록 음반(또는 싱글) 페이지로 이어진다. '
                                              '같은 곡의 가사·해설을 음반마다 따로 두지 않는다.</p>')
    body.append(section('tracks', '수록곡', ''.join(tl_parts) + bonus_html + note, '%d곡%s' % (ntr, ' · %d장' % len(r['discs']) if multi else '')))
    toc.append(('tracks', '수록곡'))
    if articles:
        body.append(section('songs', '곡별 상세', ''.join(articles)))
        toc.append(('songs', '곡별 상세'))
    eds = r.get('editions', [])
    if eds:
        rows = ''.join('<tr><th scope="row" data-l="판">%s</th><td data-l="발매일" class="num">%s</td><td data-l="품번" class="num">%s</td><td data-l="내용">%s</td></tr>' % (
            esc(e['label']), fdate(e.get('date')), esc(e.get('catalog') or '—'),
            esc(e.get('note') or '') + ((' · 보너스: ' + ', '.join('「%s」' % esc(b['title']) for b in e['bonus'])) if e.get('bonus') else '')) for e in eds)
        body.append(section('editions', '발매 사양', '<div class="table-wrap"><table class="data-table stack"><thead><tr><th scope="col">판</th><th scope="col">발매일</th>'
                            '<th scope="col">품번</th><th scope="col">내용</th></tr></thead><tbody>%s</tbody></table></div>'
                            '<p class="tracklist-note">보너스가 표시된 판만 곡 구성이 다르다. 재킷만 다른 판은 위 재킷 전환에서 볼 수 있다.</p>' % rows))
        toc.append(('editions', '발매 사양'))
    refs.mark(r.get('sources'), '기본 정보·수록곡')
    body.append(section('sources', '참고문헌', '<p class="tracklist-note">본문의 [번호]는 아래 목록으로 이어진다. 외부 기사 문장은 옮기지 않고 한국어로 요약했으며, '
                                            '목록마다 실제로 열람한 범위를 적었다.</p>' + refs_html(refs)))
    toc.append(('sources', '참고문헌'))
    hh = CR.research_holds(content, research)
    if hh:
        body.append(hh)
        toc.append(('holds', '공개 보류'))
    same = sorted([x for x in cx.D['works'] if x['category'] == w['category'] and x.get('pageStatus') == 'v5'], key=lambda x: (x['date'], x.get('seq', 0)))
    i = same.index(w)
    pager = pager_links(same[i - 1] if i else None, same[i + 1] if i + 1 < len(same) else None, lambda x: '../%s/index.html' % x['id'],
                        eyebrow_of, ('이 분류의 첫 음반', '이 분류의 마지막 음반'))
    cover = (R + 'assets/covers/spitz/' + (w.get('coverLarge') or w['cover'])) if w.get('cover') else None
    tko = TYPE_KO.get(w['type'], w['type'])
    page = page_shell(cx, R, rid, eyebrow_of(w), w['title'], w.get('subtitle'), '%s · %s' % (esc(tko), w['date'][:4]), cover, w['title'] + ' 재킷',
                      [(k, esc(v)) for k, v in r['info']], cover_switch(R, w, cover) or low_caption(w), ''.join('<a href="#%s">%s</a>' % (a, esc(l)) for a, l in toc),
                      ''.join(body), pager, '%s — 스핏츠 %s. 수록곡, 발매 이야기, 발매 사양.' % (w['title'], tko))
    out = pathlib.Path(out_root) / 'spitz/albums' / rid / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding='utf-8')
    return {'id': rid, 'tracks': ntr, 'articles': len(articles), 'cards': page.count('data-lyrics-card'), 'videos': page.count('data-yt="'),
            'refs': len(refs.order), 'holds': page.count('data-status="draft"')}


def render_single(cx, s, out_root):
    R = '../../../'
    body, toc, articles, items = [], [], [], []
    for t in s['tracks']:
        anchor = 'track-%02d' % t['no']
        sg = cx.by_single.get((s['id'], t['no'])) or cx.song(t['song'])   # 공통 곡 데이터의 연결을 우선(제목 표기와 무관)
        home = (sg or {}).get('home', {})
        own = home.get('single') == s['id'] and home.get('anchor') == anchor
        items.append('<li><a href="#%s"><span class="no">%d</span><span class="t"><span lang="ja">%s</span><small class="credit">%s%s</small></span><span></span><span class="d"></span></a></li>'
                     % (anchor, t['no'], esc(t['title']), ROLE_KO.get(t['role'], t['role']), (' · %s' % esc(t['version'])) if t.get('version') and t['version'] not in t['title'] else ''))
        art = cx.song_article(R, s['id'], anchor, '%02d' % t['no'], 'TRACK %d' % t['no'], t, sg, own, single_ctx=True)
        extra = ''
        if sg and not own and not t.get('version') and home:
            # 싱글 표제곡에는 home 곡의 공식 MV를 함께 보인다(같은 영상 기록을 참조, 새 기록을 만들지 않음)
            if t['role'] in ('title', 'double-a'):
                extra, _ = cx.videos_html(t['title'], home.get('release') or home.get('single'), home.get('anchor'), types=('mv',))
            if home.get('release') and cx.research:
                card, _ = cx.lyric_card(home['release'], home['anchor'], t['title'], '%s-%s' % (s['id'], anchor))
                extra += card
        if extra:
            art = art.replace('<div class="song-body">', '<div class="song-body">' + extra, 1)
        articles.append(art)
    body.append(section('tracks', '수록곡', '<ol class="tracklist">%s</ol>' % ''.join(items), '%d곡' % len(s['tracks'])))
    toc.append(('tracks', '수록곡'))
    body.append(section('songs', '곡별 상세', ''.join(articles)))
    toc.append(('songs', '곡별 상세'))
    refs = CR.Refs({'page': {'title': '「%s」 공식 디스코그래피' % s['title'], 'pub': 'スピッツ公式サイト', 'url': s.get('official') or '', 'kind': '공식 자료',
                             'note': '발매일·품번·수록곡 확인 · 열람 2026.12.05'},
                    'list': {'title': 'DISCOGRAPHY — SINGLE', 'pub': 'スピッツ公式サイト', 'url': 'https://spitz-web.com/discography/category/single/', 'kind': '공식 자료',
                             'note': '싱글 번호·배신 한정 여부 확인 · 열람 2026.12.05'}}, 1)
    refs.mark(['page', 'list'], '싱글 기본 정보')
    body.append(section('sources', '참고문헌', refs_html(refs)))
    toc.append(('sources', '참고문헌'))
    info = [('번호', '%s Single' % ordn(s['no'])), ('발매일', '<span class="num">%s</span>' % fdate(s['date'])),
            ('형태', esc(s['format']) + (' (배신 한정)' if s['digitalOnly'] else ''))]
    if s.get('catalog'):
        info.append(('품번', '<span class="num">%s</span>%s' % (esc(s['catalog']), (' <small class="muted">%s</small>' % esc(s['catalogNote'])) if s.get('catalogNote') else '')))
    if s.get('tieup'):
        info.append(('타이업', esc(s['tieup'])))
    for e in s.get('editions', []):
        info.append(('다른 판', '%s · <span class="num">%s</span> · <span class="num">%s</span>' % (esc(e['label']), fdate(e['date']), esc(e.get('catalog', '')))))
    if s.get('coverNote'):
        info.append(('재킷', esc(s['coverNote'])))
    S = cx.S
    i = S.index(s)
    pager = pager_links(S[i - 1] if i else None, S[i + 1] if i + 1 < len(S) else None, lambda x: '../%s/index.html' % x['id'],
                        lambda x: '%s Single' % ordn(x['no']), ('데뷔 싱글', '최신 싱글'))
    cover = R + 'assets/covers/spitz/' + (s.get('coverLarge') or s['cover'])
    page = page_shell(cx, R, s['id'], '%s Single' % ordn(s['no']), s['title'], None, '싱글 · %s%s' % (s['date'][:4], ' · 배신 한정' if s['digitalOnly'] else ''),
                      cover, s['title'] + ' 싱글 재킷', info, '', ''.join('<a href="#%s">%s</a>' % (a, esc(l)) for a, l in toc), ''.join(body), pager,
                      '%s — 스핏츠 %s 싱글. 수록곡, 수록 음반, 공식 영상.' % (s['title'], ordn(s['no'])))
    out = pathlib.Path(out_root) / 'spitz/singles' / s['id'] / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding='utf-8')
    return {'id': s['id'], 'cards': page.count('data-lyrics-card'), 'videos': page.count('data-yt="')}


def main(out_root, research):
    cx = Ctx(research)
    return {'releases': [render_release(cx, rid, out_root) for rid in cx.rel], 'singles': [render_single(cx, s, out_root) for s in cx.S],
            'videos': LV.main(cx, out_root, research)}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=str(HERE))
    ap.add_argument('--no-notes', action='store_true')
    a = ap.parse_args()
    rep = main(a.out, not a.no_notes)
    for x in rep['releases']:
        print(json.dumps(x, ensure_ascii=False))
    print('singles', len(rep['singles']), 'cards', sum(x['cards'] for x in rep['singles']), 'videos', sum(x['videos'] for x in rep['singles']))
