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
import html, json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / 'tools'))
import artist_profile as AP
esc = html.escape
# v8.0: 경로는 지금 렌더링 중인 아티스트(artist_profile.cur())를 따른다.
#   스핏츠(호환 모드) data/content/<slug>.json · data/series/<id>.json — 새 아티스트 data/content/<artist>/<slug>.json · data/series/<artist>/<id>.json


def load(slug):
    p = AP.cur().content_path(slug)
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else None


def load_series(sid):
    p = AP.cur().series_dir / (sid + '.json')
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


_UNSAFE_HTML_RE = re.compile(
    r'<\s*/?\s*(?:script|iframe|object|embed|style|form|input|svg|math|base|meta|link)\b'
    r'|\bon[a-z]+\s*='
    r'|\b(?:javascript|vbscript|data)\s*:',
    re.I,
)


def assert_safe_html(s, where=''):
    """공개 본문·표 HTML의 위험 태그·이벤트 핸들러·위험 스킴(javascript:/data:) 차단 (fail-closed)."""
    if not isinstance(s, str) or not s:
        return s
    m = _UNSAFE_HTML_RE.search(s)
    if m:
        raise ValueError('위험 HTML/URI 검출(%s): %r' % (where or 'content', m.group(0)))
    return s


def paras(body):
    out = []
    for b in body or []:
        if isinstance(b, dict) and b.get('list'):
            out.append('<ul class="bullets">%s</ul>' % ''.join('<li>%s</li>' % assert_safe_html(x, 'list') for x in b['list']))
        else:
            out.append('<p>%s</p>' % assert_safe_html(b, 'para'))
    return ''.join(out)


def table(t):
    if not t:
        return ''
    head = ''.join('<th scope="col">%s</th>' % esc(h) for h in t.get('head', []))
    rows = []
    for r in t['rows']:
        cells = []
        for i, c in enumerate(r):
            c = assert_safe_html(c, 'table-cell')
            lab = esc(t['head'][i]) if t.get('head') and i < len(t['head']) else ''
            cells.append(('<th scope="row">%s</th>' % c) if (i == 0 and not t.get('head')) else ('<td data-l="%s">%s</td>' % (lab, c)))
        rows.append('<tr>%s</tr>' % ''.join(cells))
    cls = 'data-table stack' if t.get('head') else 'data-table'
    return '<div class="table-wrap"><table class="%s">%s%s<tbody>%s</tbody></table></div>%s' % (
        cls, ('<caption>%s</caption>' % esc(t['caption'])) if t.get('caption') else '',
        ('<thead><tr>%s</tr></thead>' % head) if head else '', ''.join(rows),
        ('<p class="tracklist-note">%s</p>' % assert_safe_html(t['note'], 'table-note')) if t.get('note') else '')


def hold_box(items, research):
    if not research or not items:
        return ''
    li = ''.join('<li><b>%s</b> — <span class="muted">%s</span></li>' % (h['text'], esc(h['reason'])) for h in items)
    return ('<div class="hold-box" data-status="draft"><div class="label"><span class="badge badge--draft">연구본 전용</span> 공개 보류 항목</div>'
            '<ul class="bullets">%s</ul></div>' % li)


def figure(f, R):
    if not f:
        return ''
    return ('<figure class="story-figure%s"><img src="%sassets/covers/%s/%s" alt="%s" width="%d" height="%d" loading="lazy" decoding="async">'
            '<figcaption>%s</figcaption></figure>' % (' story-figure--portrait' if f.get('h', 1) > f.get('w', 1) else '', R, AP.cur().id, esc(f['src'], quote=True),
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
        more_tbls = ''.join(table(mt) for mt in (ch.get('moreTables') or []))
        body.append('<section class="chapter" id="%s" aria-labelledby="%s-t"%s><h3 id="%s-t">%s</h3>%s%s%s%s%s%s</section>' % (
            ch['id'], ch['id'], ' data-status="draft"' if ch.get('hold') else '', ch['id'], esc(ch['h']),
            figure(ch.get('figure'), R), attach(paras(ch['body']), refs.line(ch.get('refs'), where)), qh, table(ch.get('table')),
            more_tbls, hold_box(ch.get('holds'), research)))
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
    for f in sorted(AP.cur().series_dir.glob('*.json')):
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
            # v8.0: 새 아티스트 기본 앵커는 각 음반 페이지에 반드시 생기는 「이어지는 이야기」(#connections) — 소개가 없는 음반도 있으므로
            anchor = st.get('anchor') or ser.get('anchor') or ('overview' if AP.cur().legacy else 'connections')
            first = by[mem[0]]
            href = '#%s' % anchor if me else '../%s/index.html#%s' % (mem[0], anchor)
            cover_w = by[slug] if me else first
            # v8.0: 재킷이 없는 작품은 이미지 없이(빈 경로를 만들지 않는다)
            img = ('<img src="%s" alt="" width="64" height="64" loading="lazy">' % AP.cur().cover_url(R, cover_w['cover'])) if cover_w.get('cover') else ''
            if st.get('slug'):            # 음반 단위 단계(재킷 시리즈)
                bold, sub = '<b lang="ja">%s</b>' % esc(first['title']), esc(st['line'])
            else:                          # 시기 단위 단계(프로듀서 시리즈)
                rng = '『%s』' % by[mem[0]]['title'] if len(mem) == 1 else '『%s』~『%s』' % (by[mem[0]]['title'], by[mem[-1]]['title'])
                bold, sub = '<b>%s</b>' % esc(st['line']), '<span lang="ja">%s</span>' % esc(rng)
            steps.append('<li class="series-step"%s data-album="%s"><a href="%s">%s<span><small>%s · %s</small>%s<span class="k">%s</span></span></a></li>'
                         % (' aria-current="true"' if me else '', AP.cur().theme_key(cover_w['id']), href, img, st['year'], esc(st['label']), bold, sub))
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


def messages_section(obj, refs):
    """공통 메시지 카드 섹션(부클릿 메시지·라이너 노트·제작 후기·기고문 등 재사용 컴포넌트).
    data/live/<artist>.json 작품 항목 또는 data/content/<artist>/<slug>.json 의 'messages' 필드를 렌더링한다."""
    m = (obj or {}).get('messages')
    if not m or not m.get('items'):
        return '', None
    sec_id = m.get('id') or 'messages'
    title = m.get('title') or '부클릿 메시지'
    toc_label = m.get('toc') or title
    items = [it for it in m['items'] if not it.get('hold')]
    if not items:
        return '', None
    cards = []
    for idx, it in enumerate(items, 1):
        cid = it.get('id') or ('msg-%02d' % idx)
        where = '%s – %s' % (title, it.get('author') or ('메시지 %d' % idx))
        head_h = ('<h3 class="msg-title" id="%s-t">%s</h3>' % (esc(cid, quote=True), esc(it['title']))) if it.get('title') else ''
        body_p = ''.join('<p>%s</p>' % p for p in it.get('body', []))
        quote_h = ''
        if it.get('quote'):
            q = it['quote']
            if isinstance(q, dict):
                qt = esc(q.get('text', ''))
                ql = ('<span class="msg-quote-note">%s</span>' % esc(q['note'])) if q.get('note') else ''
                quote_h = '<blockquote class="msg-quote"><p>%s</p>%s</blockquote>' % (qt, ql)
            else:
                quote_h = '<blockquote class="msg-quote"><p>%s</p></blockquote>' % esc(str(q))
        author = esc(it.get('author', ''))
        author_ko = (' <span class="msg-author-ko">(%s)</span>' % esc(it['authorKo'])) if it.get('authorKo') else ''
        role = ('<span class="msg-role">%s</span>' % esc(it['role'])) if it.get('role') else ''
        ref_marks = refs.line(it.get('refs'), where) if refs else ''
        src_txt = esc(it.get('sourceNote') or '')
        src_h = ('<span class="msg-src">%s%s</span>' % (src_txt, (' ' + ref_marks) if (src_txt and ref_marks) else ref_marks)) if (src_txt or ref_marks) else ''
        foot = ('<footer class="msg-foot">'
                '<span class="msg-sign"><span class="msg-dash" aria-hidden="true">―</span> <span lang="ja">%s</span>%s</span>'
                '%s%s</footer>') % (author, author_ko, role, src_h)
        aria = (' aria-labelledby="%s-t"' % esc(cid, quote=True)) if it.get('title') else (' aria-label="%s 메시지"' % esc(it.get('author', ''), quote=True))
        cards.append('<article class="msg-card" id="%s"%s>%s<div class="msg-body">%s%s</div>%s</article>' % (
            esc(cid, quote=True), aria, head_h, body_p, quote_h, foot))
    lede = ('<p class="tracklist-note msg-lede">%s</p>' % esc(m['lede'])) if m.get('lede') else ''
    note = ('<p class="tracklist-note msg-note">%s</p>' % esc(m['note'])) if m.get('note') else ''
    html_ = ('<section class="section wrap messages-sec" id="%s" aria-labelledby="h-%s">'
             '<div class="section-head"><h2 id="h-%s">%s</h2><span class="meta">%d편</span></div>'
             '%s<div class="msg-stack">%s</div>%s</section>') % (
        esc(sec_id, quote=True), esc(sec_id, quote=True), esc(sec_id, quote=True),
        esc(title), len(cards), lede, ''.join(cards), note)
    return html_, (sec_id, toc_label)


CREDIT_CATEGORIES = {
    'core-staff': '주요 제작진',
    'musicians': '참여 음악가',
    'support-musicians': '서포트 뮤지션',
    'recording-sound': '녹음 및 음향',
    'cinematography-post': '촬영 및 후반 제작',
    'artwork-design': '아트워크 및 디자인',
    'production-distribution': '제작 및 배급',
}
_JA_RE = re.compile(r'[\u3040-\u30ff\u4e00-\u9fff]')


def _fmt_credit_entry(ent):
    """단일 인물/단체 크레딧 항목 렌더링: 한국어 인명 중심 + 원어명·소속사·담당·참여작은 보조 텍스트로 분리."""
    name = esc(ent.get('name', ''))
    name_lang = ' lang="ja"' if (not ent.get('original') and _JA_RE.search(ent.get('name', ''))) else ''
    name_h = '<span class="cr-name"%s>%s</span>' % (name_lang, name)
    sub_parts = []
    orig = ent.get('original')
    if orig:
        olang = ent.get('originalLang') or ('ja' if _JA_RE.search(orig) else '')
        sub_parts.append('<span class="cr-orig"%s>%s</span>' % ((' lang="%s"' % esc(olang, quote=True)) if olang else '', esc(orig)))
    aff = ent.get('affiliation')
    if aff:
        alang = ' lang="ja"' if _JA_RE.search(aff) else ''
        sub_parts.append('<span class="cr-affil"%s>%s</span>' % (alang, esc(aff)))
    sub_h = ('<span class="cr-sub">%s</span>' % '<span class="cr-sep" aria-hidden="true"> · </span>'.join(sub_parts)) if sub_parts else ''
    meta_parts = []
    if ent.get('instrument'):
        meta_parts.append('<span class="cr-meta-item"><b>담당</b> %s</span>' % esc(ent['instrument']))
    if ent.get('works'):
        wval = ', '.join(ent['works']) if isinstance(ent['works'], list) else str(ent['works'])
        meta_parts.append('<span class="cr-meta-item"><b>참여</b> %s</span>' % esc(wval))
    if ent.get('note'):
        meta_parts.append('<span class="cr-meta-item">%s</span>' % esc(ent['note']))
    meta_h = ('<div class="cr-meta">%s</div>' % ''.join(meta_parts)) if meta_parts else ''
    return '<div class="cr-entry"><div class="cr-person-main">%s%s</div>%s</div>' % (name_h, sub_h, meta_h)


def credits_section(obj, refs):
    """공통 제작진·참여진 섹션 (AG-06 R1).
    data/live/<artist>.json 작품 항목 또는 data/content/<artist>/<slug>.json 의 'creditsSection' 필드를 렌더링한다.
    자료가 없는 분류는 생성하지 않으며, 직책·한국어 인명을 중심으로 원어명·소속사·담당·참여작·출처를 보조 표기로 분리한다."""
    c = (obj or {}).get('creditsSection')
    if not isinstance(c, dict) or not c.get('groups'):
        return '', None
    sec_id = c.get('id') or 'credits'
    title = c.get('title') or '제작진'
    toc_label = c.get('toc') or title
    groups_html = []
    total_items = 0
    for gi, grp in enumerate(c.get('groups', []), 1):
        if not isinstance(grp, dict) or grp.get('hold'):
            continue
        items = [it for it in (grp.get('items') or []) if isinstance(it, dict) and not it.get('hold')]
        if not items:
            continue
        cat_id = grp.get('category') or grp.get('id') or ('group-%02d' % gi)
        g_id = grp.get('id') or cat_id
        g_title = grp.get('title') or CREDIT_CATEGORIES.get(cat_id, cat_id)
        where = '%s – %s' % (title, g_title)
        g_refs = refs.line(grp.get('refs'), where) if (refs and grp.get('refs')) else ''
        rows = []
        for it in items:
            total_items += 1
            role_ko = esc(it.get('role', ''))
            role_orig = ('<span class="cr-role-orig">%s</span>' % esc(it['roleOriginal'])) if it.get('roleOriginal') else ''
            entries = it.get('entries')
            if not entries:
                entries = [it]
            ent_html = ''.join(_fmt_credit_entry(e) for e in entries)
            item_refs = refs.line(it.get('refs'), where) if (refs and it.get('refs')) else ''
            src_note = esc(it.get('sourceNote') or '')
            src_h = ('<div class="cr-src">%s%s</div>' % (src_note, (' ' + item_refs) if (src_note and item_refs) else item_refs)) if (src_note or item_refs) else ''
            rows.append(
                '<tr>'
                '<th scope="row" class="cr-role"><span class="cr-role-ko">%s</span>%s</th>'
                '<td class="cr-person">%s%s</td>'
                '</tr>' % (role_ko, role_orig, ent_html, src_h)
            )
        g_note = ('<p class="tracklist-note cr-group-note">%s</p>' % esc(grp['note'])) if grp.get('note') else ''
        groups_html.append(
            '<div class="credit-group" id="%s-%s">'
            '<h3 class="subhead credit-group-h"><span>%s</span><span class="credit-group-meta">%d항목%s</span></h3>'
            '%s'
            '<div class="table-wrap"><table class="data-table credit-table"><caption class="sr-only">%s</caption><tbody>%s</tbody></table></div>'
            '</div>' % (
                esc(sec_id, quote=True), esc(g_id, quote=True),
                esc(g_title), len(items), (' ' + g_refs) if g_refs else '',
                g_note, esc(g_title), ''.join(rows)
            )
        )
    if not groups_html:
        return '', None
    lede = ('<p class="tracklist-note credits-lede">%s</p>' % esc(c['lede'])) if c.get('lede') else ''
    note_refs = refs.line(c.get('refs'), title) if (refs and c.get('refs')) else ''
    note = ('<p class="tracklist-note credits-note">%s%s</p>' % (esc(c['note']), (' ' + note_refs) if note_refs else '')) if c.get('note') else (
        ('<p class="tracklist-note credits-note">%s</p>' % note_refs) if note_refs else ''
    )
    meta_txt = '%d개 분류 · %d항목' % (len(groups_html), total_items) if len(groups_html) > 1 else '%d항목' % total_items
    html_ = ('<section class="section wrap credits-sec" id="%s" aria-labelledby="h-%s">'
             '<div class="section-head"><h2 id="h-%s">%s</h2><span class="meta">%s</span></div>'
             '%s<div class="credit-groups">%s</div>%s</section>') % (
        esc(sec_id, quote=True), esc(sec_id, quote=True), esc(sec_id, quote=True),
        esc(title), meta_txt, lede, ''.join(groups_html), note)
    return html_, (sec_id, toc_label)
