#!/usr/bin/env python3
"""v5.2 콘텐츠 렌더러 — data/content/<slug>.json → 음반 페이지 조각

migrate_album.py가 불러 쓴다. 표준 라이브러리만 사용.

원칙
- 기존 페이지(legacy)의 문장·표·링크·앵커는 migrate_album.py가 그대로 옮기고, 이 모듈은 '추가'만 한다.
- 공개 빌드(research=False)에서는 hold(보류) 항목을 출력하지 않는다.
  연구 빌드(research=True)에서는 보류 항목을 data-status="draft" 상자로 보여 준다(공개 검사에서 차단되는 표지).
- 본문에는 연구용 자료 ID·줄 번호를 넣지 않는다. 출처는 공개 참고문헌 번호(ref-N)로만 연결한다.
- 같은 장문을 여러 음반에 반복하지 않는다. '이어지는 이야기'는 data/series/<id>.json의 음반별 문단 중
  현재 음반의 것만 펼치고, 나머지는 한 줄 제목과 링크만 보인다.
"""
import html, json, pathlib, re

HERE = pathlib.Path(__file__).resolve().parent.parent
esc = html.escape


def load(slug):
    p = HERE / 'data/content' / (slug + '.json')
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else None


def load_series(sid):
    p = HERE / 'data/series' / (sid + '.json')
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else None


class Refs:
    """새 참고문헌 번호 매기기. 기존 페이지의 마지막 번호 다음부터 이어 붙인다."""

    def __init__(self, defs, start):
        self.defs, self.start, self.order, self.used = defs, start, [], {}

    def num(self, key):
        if key not in self.defs:
            raise KeyError('정의되지 않은 출처 ID: ' + key)
        if self.defs[key].get('legacy'):          # 기존 페이지 참고문헌 번호를 그대로 가리킨다
            return int(self.defs[key]['legacy'])
        if key not in self.order:
            self.order.append(key)
        return self.start + self.order.index(key)

    def mark(self, keys, where):
        for k in keys or []:
            self.num(k)
            self.used.setdefault(k, [])
            if where not in self.used[k]:
                self.used[k].append(where)

    def line(self, keys, where):
        """블록 끝의 간결한 참조 번호(v5.3): [n][m] — 하단 참고문헌으로 연결. 긴 출처 문구는 하단 목록에만 둔다."""
        if not keys:
            return ''
        self.mark(keys, where)
        nums = list(dict.fromkeys(self.num(k) for k in keys))
        return '<span class="fn-group">%s</span>' % ''.join(
            '<a class="fn" href="#ref-%d" title="%s">[%d]</a>' % (n, esc(next((self.defs[k].get('short') or self.defs[k].get('title', '')) for k in keys if self.num(k) == n), quote=True), n)
            for n in nums)

    def html(self):
        legacy_used = sorted({(int(self.defs[k]['legacy']), k) for k in self.used if self.defs[k].get('legacy')})
        legacy_note = ''
        if legacy_used:
            legacy_note = '<p class="tracklist-note">음반 해설에서 함께 참고한 위 출처: %s</p>' % ' · '.join(
                '<a href="#ref-%d">[%d]</a> → %s' % (n, n, esc(', '.join(self.used[k]))) for n, k in legacy_used)
        if not self.order:
            return legacy_note
        items = []
        for k in self.order:
            d = self.defs[k]
            n = self.num(k)
            t = esc(d['title'])
            t = ('<a href="%s" target="_blank" rel="noopener noreferrer">%s</a>' % (esc(d['url'], quote=True), t)) if d.get('url') else t
            meta = ' · '.join(x for x in (d.get('pub'), d.get('date'), d.get('kind')) if x)
            note = ('<span class="use">%s</span>' % esc(d['note'])) if d.get('note') else ''
            use = '<span class="use">참고 항목: %s</span>' % esc(', '.join(self.used.get(k, [])))
            items.append('<li id="ref-%d">%s%s%s%s</li>' % (n, t, ('<span class="use">%s</span>' % esc(meta)) if meta else '', note, use))
        return ('<h3 class="subhead" id="sources-more">음반 해설 참고 자료</h3>'
                '<p class="tracklist-note">제작 이야기·곡별 제작 비화 등 음반 해설에 쓴 자료입니다. 방송·스트리밍 인터뷰는 공개 링크가 없는 경우 프로그램명과 방송일만 적었고, 발언은 원문을 옮기지 않고 한국어로 요약했습니다.</p>'
                '<ol class="refs" start="%d">%s</ol>%s' % (self.start, ''.join(items), legacy_note))


def attach(block, marker):
    """참조 번호를 블록의 마지막 문단 끝에 붙인다. 문단이 없으면 작은 줄로."""
    if not marker:
        return block
    i = max(block.rfind('</p>'), block.rfind('</li>'))
    if i < 0:
        return block + '<p class="src-line">%s</p>' % marker
    return block[:i] + marker + block[i:]


def paras(body):
    out = []
    for b in body or []:
        if isinstance(b, dict) and b.get('list'):
            out.append('<ul class="bullets">%s</ul>' % ''.join('<li>%s</li>' % x for x in b['list']))
        else:
            out.append('<p>%s</p>' % b)
    return ''.join(out)


def table(t):
    if not t:
        return ''
    head = ''.join('<th scope="col">%s</th>' % esc(h) for h in t.get('head', []))
    rows = []
    for r in t['rows']:
        cells = []
        for i, c in enumerate(r):
            lab = esc(t['head'][i]) if t.get('head') and i < len(t['head']) else ''
            cells.append(('<th scope="row">%s</th>' % c) if (i == 0 and not t.get('head')) else ('<td data-l="%s">%s</td>' % (lab, c)))
        rows.append('<tr>%s</tr>' % ''.join(cells))
    cls = 'data-table stack' if t.get('head') else 'data-table'
    return '<div class="table-wrap"><table class="%s">%s%s<tbody>%s</tbody></table></div>%s' % (
        cls, ('<caption>%s</caption>' % esc(t['caption'])) if t.get('caption') else '',
        ('<thead><tr>%s</tr></thead>' % head) if head else '', ''.join(rows),
        ('<p class="tracklist-note">%s</p>' % t['note']) if t.get('note') else '')


def hold_box(items, research):
    if not research or not items:
        return ''
    li = ''.join('<li><b>%s</b> — <span class="muted">%s</span></li>' % (h['text'], esc(h['reason'])) for h in items)
    return ('<div class="hold-box" data-status="draft"><div class="label"><span class="badge badge--draft">연구본 전용</span> 공개 보류 항목</div>'
            '<ul class="bullets">%s</ul></div>' % li)


def figure(f, R):
    if not f:
        return ''
    return ('<figure class="story-figure%s"><img src="%sassets/covers/spitz/%s" alt="%s" width="%d" height="%d" loading="lazy" decoding="async">'
            '<figcaption>%s</figcaption></figure>' % (' story-figure--portrait' if f.get('h', 1) > f.get('w', 1) else '', R, esc(f['src'], quote=True),
                                                     esc(f['alt'], quote=True), f.get('w', 800), f.get('h', 800), f['caption']))


def story(c, refs, R, research):
    s = c.get('story')
    if not s:
        return '', None
    chs = [ch for ch in s['chapters'] if research or not ch.get('hold')]
    idx = ''.join('<li><a href="#%s">%s</a></li>' % (ch['id'], esc(ch['h'])) for ch in chs)
    body = []
    for ch in chs:
        where = '제작 이야기 – ' + ch['h']
        q = ch.get('quote')
        qh = ''
        if q:
            qh = '<figure class="pullquote"><blockquote>%s</blockquote><figcaption>%s</figcaption></figure>' % (q['text'], q['who'])
        body.append('<section class="chapter" id="%s" aria-labelledby="%s-t"%s><h3 id="%s-t">%s</h3>%s%s%s%s%s</section>' % (
            ch['id'], ch['id'], ' data-status="draft"' if ch.get('hold') else '', ch['id'], esc(ch['h']),
            figure(ch.get('figure'), R), attach(paras(ch['body']), refs.line(ch.get('refs'), where)), qh, table(ch.get('table')),
            hold_box(ch.get('holds'), research)))
    voices = ''
    if s.get('voices'):
        vs = []
        for v in s['voices']:
            refs.mark(v.get('refs'), '제작 이야기 – 멤버들의 말')
            src = ''.join('<a class="fn" href="#ref-%d">[%d]</a>' % (refs.num(k), refs.num(k)) for k in v.get('refs', []))
            vs.append('<div class="voice"><span class="av" lang="ja" aria-hidden="true">%s</span><div><p>%s</p><span class="src">%s (%s) · 발언 요약 %s</span></div></div>'
                      % (v['av'], v['t'], v['ko'], v['part'], src))
        voices = '<h3 class="subhead" id="story-voices">멤버들의 말 <small class="muted">발언 요약 · 원문 인용 아님</small></h3><div class="voices">%s</div>' % ''.join(vs)
    lede = ('<p class="lead">%s</p>' % s['lede']) if s.get('lede') else ''
    note = ('<p class="tracklist-note">%s</p>' % s['note']) if s.get('note') else ''
    html_ = ('<section class="section wrap story" id="story" aria-labelledby="h-story"><div class="section-head"><h2 id="h-story">%s</h2><span class="meta">%d개 장</span></div>'
             '%s<nav class="chapter-index" aria-label="제작 이야기 차례"><ol>%s</ol></nav><div class="prose">%s</div>%s%s</section>'
             % (esc(s.get('title', '제작 이야기')), len(chs), lede, idx, ''.join(body), voices, note))
    return html_, ('story', s.get('toc', '제작 이야기'))


def song_story(c, aid, label, refs, research):
    s = (c.get('songs') or {}).get(aid)
    if not s:
        return ''
    if s.get('hold') and not research:
        return ''
    where = label
    return ('<div class="song-story"><div class="label">제작 비화</div><div class="prose">%s%s</div>%s</div>'
            % (attach(paras(s.get('body')), refs.line(s.get('refs'), where)), table(s.get('table')), hold_box(s.get('holds'), research)))


def extra_sections(c, refs, R, research):
    """legacy 섹션 사이에 끼울 추가 섹션: {after: [(id, label, html)]}"""
    out = {}
    for sec in c.get('sections', []):
        if sec.get('hold') and not research:
            continue
        where = sec.get('label', sec['title'])
        subs = []
        for sub in sec.get('subs', []):
            subs.append('<h3 class="subhead" id="%s">%s</h3>%s%s' % (sub['id'], esc(sub['h']),
                        attach(paras(sub.get('body')), refs.line(sub.get('refs'), where + ' – ' + sub['h'])), table(sub.get('table'))))
        h = ('<section class="section wrap" id="%s" aria-labelledby="h-%s"><div class="section-head"><h2 id="h-%s">%s</h2></div>'
             '<div class="prose">%s</div>%s%s%s</section>' % (sec['id'], sec['id'], sec['id'], esc(sec['title']),
                                                            attach(paras(sec.get('body')), refs.line(sec.get('refs'), where)),
                                                            table(sec.get('table')), ''.join(subs), hold_box(sec.get('holds'), research)))
        out.setdefault(sec['after'], []).append((sec['id'], sec.get('label', sec['title']), h))
    return out


def series_for(slug):
    """이 음반이 속한 연결 시리즈(data/series/*.json, steps[].members 기준) — v5.3"""
    out = []
    for f in sorted((HERE / 'data/series').glob('*.json')):
        ser = json.loads(f.read_text(encoding='utf-8'))
        if any(slug in st.get('members', [st.get('slug')]) for st in ser['steps']):
            out.append(ser)
    # 범위가 넓은 시리즈(단계 수가 많은 것)를 먼저
    return sorted(out, key=lambda x: -len(x['steps']))


def connections(c, works, refs, R, slug=None):
    """이어지는 이야기: 음반이 속한 모든 시리즈. 단계 목록은 공유하고 설명 문단은 현재 음반의 것만 보인다."""
    slug = slug or (c or {}).get('slug')
    sers = series_for(slug)
    if not sers:
        return '', None
    by = {w['id']: w for w in works}
    blocks = []
    for ser in sers:
        steps, cur = [], None
        for st in ser['steps']:
            mem = st.get('members', [st.get('slug')])
            me = slug in mem
            anchor = st.get('anchor') or ser.get('anchor', 'overview')
            first = by[mem[0]]
            href = '#%s' % anchor if me else '../%s/index.html#%s' % (mem[0], anchor)
            cover_w = by[slug] if me else first
            img = '<img src="%sassets/covers/spitz/%s" alt="" width="64" height="64" loading="lazy">' % (R, cover_w['cover'])
            if st.get('slug'):            # 음반 단위 단계(재킷 시리즈)
                bold, sub = '<b lang="ja">%s</b>' % esc(first['title']), esc(st['line'])
            else:                          # 시기 단위 단계(프로듀서 시리즈)
                rng = '『%s』' % by[mem[0]]['title'] if len(mem) == 1 else '『%s』~『%s』' % (by[mem[0]]['title'], by[mem[-1]]['title'])
                bold, sub = '<b>%s</b>' % esc(st['line']), '<span lang="ja">%s</span>' % esc(rng)
            steps.append('<li class="series-step"%s data-album="%s"><a href="%s">%s<span><small>%s · %s</small>%s<span class="k">%s</span></span></a></li>'
                         % (' aria-current="true"' if me else '', cover_w['id'], href, img, st['year'], esc(st['label']), bold, sub))
            if me:
                cur = st
        text = attach(paras(cur['body']), refs.line(cur.get('refs'), '이어지는 이야기')) if cur and cur.get('body') else ''
        note = ('<p class="tracklist-note">%s</p>' % ser['note']) if ser.get('note') else ''
        blocks.append('<div class="series" id="series-%s"><h3 class="subhead">%s</h3><p class="series-lede">%s</p><ol class="series-steps">%s</ol>%s%s</div>'
                      % (ser['id'], esc(ser['title']), ser['lede'], ''.join(steps), ('<div class="prose series-now">%s</div>' % text) if text else '', note))
    html_ = ('<section class="section wrap" id="connections" aria-labelledby="h-connections"><div class="section-head"><h2 id="h-connections">이어지는 이야기</h2></div>%s</section>'
             % ''.join(blocks))
    return html_, ('connections', '이어지는 이야기')


def intro(c, refs):
    if not c.get('intro'):
        return ''
    return '<div class="prose intro-more">%s</div>%s' % (attach(paras(c['intro']), refs.line(c.get('introRefs'), '앨범 소개')), table(c.get('introTable')))


def research_holds(c, research):
    """페이지 하단 연구용 보류 목록 (연구 빌드만)"""
    if not research or not c.get('holds'):
        return ''
    return ('<section class="section wrap" id="holds" data-status="draft" aria-labelledby="h-holds"><div class="section-head"><h2 id="h-holds">공개 보류 목록</h2>'
            '<span class="badge badge--draft">연구본 전용</span></div><ul class="bullets">%s</ul></section>'
            % ''.join('<li><b>%s</b> %s — <span class="muted">%s</span></li>' % (esc(h['where']), h['text'], esc(h['reason'])) for h in c['holds']))
