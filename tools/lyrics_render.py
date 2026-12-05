"""가사 카드 — 사이트 공통 컴포넌트 (v5.5)

어느 아티스트·음반에서도 같은 마크업을 쓴다. 데이터 형식은 data/lyrics/<artist>/<slug>.json 의 tracks[].stanzas
( [[ [원문, 발음, 번역], ... ], ... ] ). 원문에 {한자|かんじ} 로 적힌 부분은 후리가나(<ruby>)로 표시한다.

공개 범위
  · 연구용 빌드 : 가사가 있는 모든 곡에 카드를 넣는다.
  · 공개용 빌드 : data/lyrics-public.json 에 올라 있는(공개 권한이 확인된) 곡만 카드를 넣는다. 나머지 곡은 카드 자체가 없다.
"""
import html, json, pathlib, re

HERE = pathlib.Path(__file__).resolve().parent.parent
RUBY = re.compile(r'\{([^{}|]+)\|([^{}|]+)\}')
LAYERS = (('o', '원문', '일본어 원문'), ('r', '발음', '한글 발음'), ('k', '번역', '한국어 번역'))


def load(artist, slug):
    p = HERE / 'data/lyrics' / artist / (slug + '.json')
    if not p.exists():
        return {}
    return {t['track']: t for t in json.loads(p.read_text(encoding='utf-8'))['tracks']}


def public_allowlist():
    p = HERE / 'data/lyrics-public.json'
    if not p.exists():
        return set()
    return {(t['artist'], t['slug'], t['track']) for t in json.loads(p.read_text(encoding='utf-8')).get('tracks', [])}


def ja(s):
    """원문 한 줄: HTML 이스케이프 + 후리가나 표기({기본|읽기}) → <ruby>"""
    out, pos = [], 0
    for m in RUBY.finditer(s):
        out.append(html.escape(s[pos:m.start()]))
        out.append('<ruby>%s<rp>(</rp><rt>%s</rt><rp>)</rp></ruby>' % (html.escape(m.group(1)), html.escape(m.group(2))))
        pos = m.end()
    out.append(html.escape(s[pos:]))
    return ''.join(out)


def card(aid, title, stanzas, legend_note='', title_lang='ja', edition=''):
    """곡 하나의 가사 카드. 조작 버튼은 스크립트가 켜질 때만 보인다(스크립트가 없으면 세 줄 모두 펼친 상태).
    edition: 표시 판본(final·site·txt·source) — 화면에는 나오지 않고 data-edition 속성으로만 남긴다(검증·추적용).
    v5.6: 발음·번역 자료가 없는 줄은 빈 칸을 만들지 않는다(원문만 표시). 없는 줄 수는 legend_note로 알린다."""
    cid = 'lyrics-' + aid
    body = ''.join('<div class="stanza">%s</div>' % ''.join(
        '<p class="ln"><span class="o" lang="ja">%s</span>%s%s</p>'
        % (ja(l[0]), ('<span class="r">%s</span>' % html.escape(l[1])) if l[1] else '', ('<span class="k">%s</span>' % html.escape(l[2])) if l[2] else '')
        for l in st) for st in stanzas)
    n = sum(len(st) for st in stanzas)
    tools = ('<div class="lyrics-tools" hidden><div class="seg lyrics-layers" role="group" aria-label="가사 표시 항목">%s</div>'
             '<button class="lyrics-fold" type="button" aria-expanded="true" aria-controls="%s-body">접기</button></div>'
             % (''.join('<button type="button" data-layer="%s" aria-pressed="true" title="%s 표시">%s</button>' % (k, full, short) for k, short, full in LAYERS), cid))
    ed = (' data-edition="%s"' % html.escape(edition)) if edition else ''
    return ('<section class="lyrics" id="%s" aria-labelledby="%s-h" data-lyrics-card data-lines="%d"%s>'
            '<div class="lyrics-head"><h4 class="lyrics-title" id="%s-h">가사<span class="sr-only"> — <span lang="%s">%s</span></span>'
            '<small>일본어 원문 · 한글 발음 · 한국어 번역%s</small></h4>%s</div>'
            '<div class="lyrics-body" id="%s-body">%s</div></section>'
            % (cid, cid, n, ed, cid, title_lang, html.escape(title), legend_note, tools, cid, body))


def meta_label(rec):
    """가사가 없는 곡(연주곡·스캣)의 곡 정보 표기. 빈 카드는 만들지 않는다."""
    if rec and rec.get('status') in ('instrumental', 'no-lyrics'):
        return rec.get('label', '연주곡')
    return ''
