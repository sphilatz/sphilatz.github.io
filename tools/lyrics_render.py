"""가사 카드 v2 — 사이트 공통 컴포넌트 (STEP AG-04 · Hybrid Refined Editorial)

어느 아티스트·음반에서도 같은 마크업을 쓴다. 데이터 형식은 data/lyrics/<artist>/<slug>.json 의 tracks[].stanzas
( [[ [원문, 발음, 번역], ... ], ... ] ). 원문에 {한자|かんじ} 로 적힌 부분은 후리가나(<ruby>)로 표시한다.

공개 범위 (단일 사이트 게시 권한 5튜플):
  · data/publish-policy.json 의 (contentKind='lyrics', artist, workType, slug, itemId) 에 명시적으로 승인된 곡만
    dist/site HTML에 카드를 렌더링한다.
  · 기존 data/lyrics-public.json (3튜플)도 하위 호환으로 함께 참조한다.
  · 승인되지 않은 곡은 CSS 숨김이 아니라 dist/site HTML 출력 자체에서 제외한다.
"""
import html, json, pathlib, re

HERE = pathlib.Path(__file__).resolve().parent.parent
RUBY = re.compile(r'\{([^{}|]+)\|([^{}|]+)\}')
LAYERS = (('o', '원문', '일본어 원문'), ('r', '발음', '한글 발음'), ('k', '번역', '한국어 번역'))
SVG_CHECK = '<svg class="ic ic--xs" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 13l4 4L19 7"/></svg>'
SVG_CIRCLE = '<svg class="ic ic--xs" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="7"/></svg>'
SVG_CHEVRON = '<svg class="ic ic--sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>'


def load(artist, slug):
    p = HERE / 'data/lyrics' / artist / (slug + '.json')
    if not p.exists():
        return {}
    return {t['track']: t for t in json.loads(p.read_text(encoding='utf-8'))['tracks']}


_POLICY_CACHE = {'key': None, 'p5': set(), 'p3': set()}


def _load_policy_sets():
    pp = HERE / 'data/publish-policy.json'
    po = HERE / 'data/lyrics-public.json'
    key = (
        (pp.stat().st_mtime_ns, pp.stat().st_size) if pp.exists() else None,
        (po.stat().st_mtime_ns, po.stat().st_size) if po.exists() else None,
    )
    if _POLICY_CACHE['key'] == key:
        return _POLICY_CACHE['p5'], _POLICY_CACHE['p3']
    p5 = set()
    if pp.exists():
        raw = json.loads(pp.read_text(encoding='utf-8'))
        for r in raw.get('rules', []):
            if not isinstance(r, dict):
                continue
            vals = (r.get('contentKind'), r.get('artist'), r.get('workType'), r.get('slug'), r.get('itemId'))
            if all(isinstance(v, str) and v.strip() for v in vals) and r.get('rightsBasis') and r.get('confirmedOn'):
                p5.add(vals)
    p3 = {(a, sl, tr) for ck, a, wt, sl, tr in p5 if ck == 'lyrics'}
    if po.exists():
        for t in json.loads(po.read_text(encoding='utf-8')).get('tracks', []):
            if isinstance(t, dict) and t.get('artist') and t.get('slug') and t.get('track') and t.get('rightsBasis') and t.get('confirmedOn'):
                p3.add((t['artist'], t['slug'], t['track']))
    _POLICY_CACHE['key'] = key
    _POLICY_CACHE['p5'] = p5
    _POLICY_CACHE['p3'] = p3
    return p5, p3


def public_policy_5tuple():
    """data/publish-policy.json 의 5튜플 (contentKind, artist, workType, slug, itemId) 집합."""
    return set(_load_policy_sets()[0])


def public_allowlist():
    """하위 호환 3튜플 (artist, slug, track) 집합 — publish-policy.json + lyrics-public.json 통합."""
    return set(_load_policy_sets()[1])


def is_lyrics_allowed(artist, work_type, slug, track):
    """5튜플 게시 권한 확인 (하위 호환 3튜플 포함)."""
    p5, p3 = _load_policy_sets()
    if ('lyrics', artist, work_type, slug, track) in p5:
        return True
    return (artist, slug, track) in p3


def ja(s):
    """원문 한 줄: HTML 이스케이프 + 후리가나 표기({기본|읽기}) → <ruby>"""
    out, pos = [], 0
    for m in RUBY.finditer(s):
        out.append(html.escape(s[pos:m.start()]))
        out.append('<ruby>%s<rp>(</rp><rt>%s</rt><rp>)</rp></ruby>' % (html.escape(m.group(1)), html.escape(m.group(2))))
        pos = m.end()
    out.append(html.escape(s[pos:]))
    return ''.join(out)


def card(aid, title, stanzas, legend_note='', title_lang='ja', edition='', source_ref='', extra_style=''):
    """곡 하나의 가사 카드 v2 (AG-03 R2 규격 승격).
    - .lyrics-meta-group + .lyrics-track-ref(접힘 상태에서도 곡명 상시 표시) + .lyrics-legend
    - 독립 3버튼 토글(✓/○ 아이콘 병기, 색상 비의존) + 접기 버튼(회전 화살표)
    - 발음/번역 부분 누락 시 빈 span 미생성 + 하단 .lyrics-notice-bar 안내
    - edition은 data-edition 속성으로 추적 보존."""
    cid = 'lyrics-' + aid
    total_lines, has_o, has_r, has_k = 0, 0, 0, 0
    stanza_html = []
    for si, st in enumerate(stanzas):
        lns = []
        for li, l in enumerate(st):
            total_lines += 1
            o = l[0] if len(l) > 0 and l[0] else ''
            r = l[1] if len(l) > 1 and l[1] else ''
            k = l[2] if len(l) > 2 and l[2] else ''
            if o:
                has_o += 1
            if r:
                has_r += 1
            if k:
                has_k += 1
            lns.append('<p class="ln" data-stanza="%d" data-line="%d">%s%s%s</p>' % (
                si, li,
                ('<span class="o" lang="ja">%s</span>' % ja(o)) if o else '',
                ('<span class="r">%s</span>' % html.escape(r)) if r else '',
                ('<span class="k">%s</span>' % html.escape(k)) if k else '',
            ))
        stanza_html.append('<div class="stanza">%s</div>' % ''.join(lns))
    body = ''.join(stanza_html)

    avail = {'o': has_o > 0, 'r': has_r > 0, 'k': has_k > 0}
    missing_names = []
    if not avail['r']:
        missing_names.append('한글 발음')
    if not avail['k']:
        missing_names.append('한국어 번역')

    notice = ''
    if missing_names:
        notice = '<div class="lyrics-notice-bar" role="note">%s 데이터가 아직 등록되지 않아 제공 가능한 항목만 표시합니다.</div>' % html.escape(' · '.join(missing_names))
    elif has_r < total_lines or has_k < total_lines:
        parts = []
        if total_lines - has_r > 0:
            parts.append('발음 %d줄' % (total_lines - has_r))
        if total_lines - has_k > 0:
            parts.append('번역 %d줄' % (total_lines - has_k))
        notice = '<div class="lyrics-notice-bar" role="note">일부 행(%s)은 원문만 수록되어 있습니다.</div>' % html.escape(' · '.join(parts))

    legend_parts = []
    if avail['o']:
        legend_parts.append('일본어 원문')
    if avail['r']:
        legend_parts.append('한글 발음')
    if avail['k']:
        legend_parts.append('한국어 번역')
    legend_text = ' · '.join(legend_parts)

    btns = []
    for k, short, full in LAYERS:
        if not avail[k]:
            btns.append('<button type="button" data-layer="%s" data-unavailable="true" aria-pressed="false" disabled title="%s 데이터 없음"><span class="lyr-chk" aria-hidden="true">%s</span><span>%s</span></button>' % (k, full, SVG_CIRCLE, short))
        else:
            btns.append('<button type="button" data-layer="%s" aria-pressed="true" title="%s 표시 전환"><span class="lyr-chk" aria-hidden="true">%s</span><span>%s</span></button>' % (k, full, SVG_CHECK, short))

    tools = (
        '<div class="lyrics-tools" hidden>'
        '<div class="lyrics-layers" role="group" aria-label="가사 표시 항목 독립 선택">%s</div>'
        '<button class="lyrics-fold" type="button" aria-expanded="false" aria-controls="%s-body">'
        '<span class="fold-label">펼치기</span><span class="fold-chevron" aria-hidden="true">%s</span></button>'
        '</div>' % (''.join(btns), cid, SVG_CHEVRON)
    )
    avail_attr = ''.join(k for k in ('o', 'r', 'k') if avail[k])
    ed = (' data-edition="%s"' % html.escape(edition)) if edition else ''
    sref = (' data-lyrics-src="%s"' % html.escape(source_ref, quote=True)) if source_ref else ''
    st_attr = (' style="%s"' % html.escape(extra_style, quote=True)) if extra_style else ''
    tref = ('<span class="lyrics-track-ref" lang="%s">%s</span>' % (html.escape(title_lang, quote=True), html.escape(title))) if title else ''
    return (
        '<section class="lyrics is-folded" id="%s" aria-labelledby="%s-h" data-lyrics-card data-lines="%d" data-stanzas="%d" data-avail="%s"%s%s%s>'
        '<div class="lyrics-head">'
        '<div class="lyrics-meta-group">'
        '<h4 class="lyrics-title" id="%s-h"><span>가사</span>%s</h4>'
        '<span class="lyrics-legend">%s%s</span>'
        '</div>%s</div>'
        '<div class="lyrics-body" id="%s-body" hidden>%s</div>%s</section>'
        % (cid, cid, total_lines, len(stanzas), avail_attr, ed, sref, st_attr, cid, tref, html.escape(legend_text), legend_note, tools, cid, body, notice)
    )


def meta_label(rec):
    """가사가 없는 곡(연주곡·스캣)의 곡 정보 표기. 빈 카드는 만들지 않는다."""
    if rec and rec.get('status') in ('instrumental', 'no-lyrics'):
        return rec.get('label', '연주곡')
    return ''
