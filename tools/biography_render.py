#!/usr/bin/env python3
"""Biography 모듈 렌더러 및 fail-closed 공개 게이트 (BIO-04A / Hybrid Refined Editorial)

원칙:
- 원고/비공개 데이터를 코드에 포함하지 않는다. 데이터는 외부 JSON(정규화 스키마 v2.0.0)에서 읽는다.
- 공개 빌드에서는 최상위 및 모든 chapter가 approved + site_public 이고
  PUBLICATION_HOLD / LOCAL_PRIVATE_PREVIEW_ONLY / DO_NOT_PUBLISH 가 아닐 때만 활성화된다(fail-closed).
- 안전한 HTML escaping, 안전한 내부 상대 경로 변환(query/fragment 보존), 허용 스킴(http/https) 외부 URL 검증을 강제한다.
- 기존 사이트 토큰(--bg, --surface, --text, --muted, --line, --at-*, --al-*)만 사용한다.
"""
import html, json, pathlib, posixpath, re, urllib.parse

SITE_ORIGIN_PREFIXES = (
    'https://sphilatz.github.io/',
    'http://sphilatz.github.io/',
)

PART_KIND_MAP = {
    '들어가며': 'intro',
    'PART I 결성 이전~2007': 'chronicle',
    'PART II 2008~2017': 'chronicle',
    'PART III 2018~2026': 'chronicle',
    '주제로 읽기': 'theme',
    '부록': 'appendix',
}

TABLE_CAPTIONS = {
    'producers-t1': '스핏츠의 주요 프로듀서와 공동 제작자 변화 (1990~2026)',
    'differences-t1': '같은 사건에 대한 멤버 간 기억의 차이',
    'differences-t2': '회고와 다른 기록의 차이',
    'timeline-t1': '스핏츠 주요 사건 연표 (1986~2026)',
}

ACCESS_GROUPS = (
    ('full_text', '본문 전체 또는 데이터 파일을 읽은 자료'),
    ('page_summary', '쪽을 열어 주요 내용을 확인한 자료(열람 도구의 요약으로 읽음)'),
    ('search_excerpt', '검색 결과에 실린 본문 일부만 확인한 자료'),
    ('via_site', 'SPHILATZ 작품 페이지의 인용으로만 확인한 자료(원문 미열람)'),
)

HOLD_TOKENS = frozenset({
    'PUBLICATION_HOLD',
    'LOCAL_PRIVATE_PREVIEW_ONLY',
    'DO_NOT_PUBLISH',
})

esc = lambda s: html.escape(str(s if s is not None else ''), quote=False)
attr = lambda s: html.escape(str(s if s is not None else ''), quote=True)


def validate_biography_publishable(bio):
    """Fail-closed 공개 가능 여부 검증.

    반환: (is_publishable: bool, reasons: list[str])
    조건 하나라도 어긋나면 False를 반환한다.
    """
    reasons = []
    if not isinstance(bio, dict):
        return False, ['root_not_object']

    pub_status = bio.get('publicationStatus')
    if pub_status in HOLD_TOKENS or (isinstance(pub_status, str) and 'HOLD' in pub_status.upper()):
        reasons.append('top_publicationStatus=%r' % (pub_status,))

    prev_scope = bio.get('previewScope')
    if prev_scope in HOLD_TOKENS or (isinstance(prev_scope, str) and 'PRIVATE' in prev_scope.upper()):
        reasons.append('top_previewScope=%r' % (prev_scope,))

    pub_flag = bio.get('publish')
    if pub_flag in HOLD_TOKENS:
        reasons.append('top_publish=%r' % (pub_flag,))

    if bio.get('editorialStatus') != 'approved':
        reasons.append('top_editorialStatus=%r' % (bio.get('editorialStatus'),))
    if bio.get('publishScope') != 'site_public':
        reasons.append('top_publishScope=%r' % (bio.get('publishScope'),))

    chapters = bio.get('chapters')
    if not isinstance(chapters, list) or not chapters:
        reasons.append('chapters_missing_or_empty')
        return False, reasons

    for idx, ch in enumerate(chapters):
        if not isinstance(ch, dict):
            reasons.append('chapter[%d]_not_object' % idx)
            continue
        cid = ch.get('id') or ('#%d' % idx)
        if ch.get('editorialStatus') != 'approved':
            reasons.append('chapter[%s]_editorialStatus=%r' % (cid, ch.get('editorialStatus')))
        if ch.get('publishScope') != 'site_public':
            reasons.append('chapter[%s]_publishScope=%r' % (cid, ch.get('publishScope')))
        c_pub = ch.get('publicationStatus')
        if c_pub in HOLD_TOKENS or (isinstance(c_pub, str) and 'HOLD' in c_pub.upper()):
            reasons.append('chapter[%s]_publicationStatus=%r' % (cid, c_pub))
        c_prev = ch.get('previewScope')
        if c_prev in HOLD_TOKENS or (isinstance(c_prev, str) and 'PRIVATE' in c_prev.upper()):
            reasons.append('chapter[%s]_previewScope=%r' % (cid, c_prev))

    return (len(reasons) == 0), reasons


def has_hold_markers(bio):
    """문서 최상위 또는 chapter에 PUBLICATION_HOLD / DO_NOT_PUBLISH / LOCAL_PRIVATE_PREVIEW_ONLY가 있는지."""
    if not isinstance(bio, dict):
        return False
    for k in ('publicationStatus', 'previewScope', 'publish'):
        v = bio.get(k)
        if v in HOLD_TOKENS or (isinstance(v, str) and ('HOLD' in v.upper() or 'DO_NOT_PUBLISH' in v.upper())):
            return True
    for ch in bio.get('chapters', []) if isinstance(bio.get('chapters'), list) else []:
        if not isinstance(ch, dict):
            continue
        for k in ('publicationStatus', 'previewScope', 'publish'):
            v = ch.get(k)
            if v in HOLD_TOKENS or (isinstance(v, str) and ('HOLD' in v.upper() or 'DO_NOT_PUBLISH' in v.upper())):
                return True
    return False


def safe_internal_path(raw_path, raw_url, R):
    """내부 사이트 경로 또는 절대 사이트 URL을 안전한 상대 경로(R + path)로 변환한다.
    query/fragment를 보존하고, traversal/외부 호스트/위험 스킴은 None을 반환한다."""
    candidate = (raw_path or '').strip()
    if not candidate and raw_url:
        u = str(raw_url).strip()
        for pref in SITE_ORIGIN_PREFIXES:
            if u.startswith(pref):
                candidate = u[len(pref):]
                break
    if not candidate:
        return None
    if '\\' in candidate or '\x00' in candidate:
        return None
    # Reject scheme-prefixed values (javascript:, data:, https://other, etc.)
    if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', candidate):
        for pref in SITE_ORIGIN_PREFIXES:
            if candidate.startswith(pref):
                candidate = candidate[len(pref):]
                break
        else:
            return None
    if candidate.startswith('//'):
        return None

    # Split fragment and query
    path_q, frag = (candidate.split('#', 1) + [''])[:2]
    path_only, query = (path_q.split('?', 1) + [''])[:2]
    path_only = path_only.lstrip('/')
    norm_p = posixpath.normpath(path_only)
    if not norm_p or norm_p == '.' or norm_p.startswith('..') or '/../' in ('/' + norm_p + '/'):
        return None
    # Validate fragment characters (safe HTML id)
    if frag and not re.fullmatch(r'[A-Za-z0-9._:-]+', frag):
        return None
    out = R + norm_p
    if query:
        out += '?' + query
    if frag:
        out += '#' + frag
    return out


def safe_external_url(url):
    """외부 출처 URL 검증 — http/https 스킴 + 유효 호스트만 허용."""
    if not url or not isinstance(url, str):
        return None
    u = url.strip()
    if not u or any(ch in u for ch in ('\r', '\n', '\x00', ' ')):
        return None
    parsed = urllib.parse.urlparse(u)
    if parsed.scheme not in ('http', 'https'):
        return None
    if not parsed.netloc or '.' not in parsed.netloc:
        return None
    # Block local/loopback or OS path leakage
    host = (parsed.hostname or '').lower()
    if host in ('localhost', '127.0.0.1', '0.0.0.0', '::1'):
        return None
    return u


def parse_artist_top_lead_md(md_text):
    """PUBLIC_CANDIDATE/BIO_ARTIST_TOP_LEAD.md를 구조화된 dict로 파싱한다."""
    sections = {}
    cur = None
    buf = []
    for line in md_text.splitlines():
        m = re.match(r'^##\s+(.+?)\s*$', line)
        if m:
            if cur is not None:
                sections[cur] = '\n'.join(buf).strip()
            cur = m.group(1)
            buf = []
        elif cur is not None:
            buf.append(line)
    if cur is not None:
        sections[cur] = '\n'.join(buf).strip()

    members = []
    anchors = ('players-h1', 'players-h2', 'players-h3', 'players-h4')
    raw_mem = sections.get('네 멤버 (역사로 들어가는 입구)', '')
    for idx, ln in enumerate(raw_mem.splitlines()):
        ln = ln.strip()
        if not ln.startswith('- '):
            continue
        item = ln[2:].strip()
        if ':' in item:
            head_part, desc_part = item.split(':', 1)
        else:
            head_part, desc_part = item, ''
        members.append({
            'label': head_part.strip(),
            'summary': desc_part.strip(),
            'anchor': anchors[idx] if idx < len(anchors) else 'players',
        })

    return {
        'title': sections.get('제목', ''),
        'shortIntro': sections.get('짧은 소개 (카드용)', ''),
        'lead': sections.get('리드 (Artist Top용)', ''),
        'members': members,
        'description': sections.get('설명문 (검색, 공유용)', ''),
        'ctaLabel': sections.get('진입 버튼', '스핏츠의 역사 읽기'),
        'coverageNote': sections.get('수록 범위 표시', ''),
    }


def normalize_v12_to_site(raw_bio, lead_meta=None):
    """sphilatz-biography/1.2 원본 JSON을 사이트 정규화 스키마(v2.0.0)로 변환한다.
    모든 상태·게이트(draft/private/PUBLICATION_HOLD/LOCAL_PRIVATE_PREVIEW_ONLY)와
    원고 텍스트·ID·표·링크·출처를 1글자도 훼손하지 않고 보존한다."""
    top_ed = raw_bio.get('editorialStatus', 'draft')
    top_sc = raw_bio.get('publishScope', 'private')
    top_pub = raw_bio.get('publicationStatus', 'PUBLICATION_HOLD')
    top_prev = raw_bio.get('previewScope', 'LOCAL_PRIVATE_PREVIEW_ONLY')

    refs_map = {}
    ref_order = []
    for r in raw_bio.get('references', []):
        rid = r['id']
        refs_map[rid] = dict(r)
        ref_order.append(rid)

    chapters = []
    for s in raw_bio.get('sections', []):
        part = s.get('part', '')
        ch = {
            'id': s['id'],
            'title': s['title'],
            'part': part,
            'kind': PART_KIND_MAP.get(part, 'chronicle'),
            'period': s.get('period', ''),
            'since': s.get('since', ''),
            'editorialStatus': s.get('editorialStatus', top_ed),
            'publishScope': s.get('publishScope', top_sc),
            'publicationStatus': s.get('publicationStatus', top_pub),
            'previewScope': s.get('previewScope', top_prev),
            'blocks': s.get('blocks', []),
            'relatedWorks': s.get('relatedWorks', []),
            'related': s.get('relatedLinks', []),
            'sources': s.get('sources', []),
        }
        chapters.append(ch)

    out = {
        'schemaVersion': '2.0.0',
        'sourceSchema': raw_bio.get('schema', 'sphilatz-biography/1.2'),
        'compatibleWith': raw_bio.get('compatibleWith', 'sphilatz-biography/1.1'),
        'variant': raw_bio.get('variant', 'full'),
        'version': raw_bio.get('version', '3.0'),
        'artist': raw_bio.get('artist', ''),
        'artistId': raw_bio.get('artistId', ''),
        'lang': raw_bio.get('lang', 'ko'),
        'title': raw_bio.get('title', ''),
        'lede': raw_bio.get('standfirst', ''),
        'period': raw_bio.get('period', {}),
        'updated': raw_bio.get('updated', ''),
        'editorialReviewedAt': raw_bio.get('editorialReviewedAt', ''),
        'latestEvidenceDate': raw_bio.get('latestEvidenceDate', ''),
        'status': raw_bio.get('status', 'candidate'),
        'editorialStatus': top_ed,
        'publishScope': top_sc,
        'publicationStatus': top_pub,
        'previewScope': top_prev,
        'publish': 'DO_NOT_PUBLISH' if top_pub == 'PUBLICATION_HOLD' else '',
        'coverage': raw_bio.get('coverage', []),
        'artistTopLead': lead_meta or {},
        'chapters': chapters,
        'refOrder': ref_order,
        'refs': refs_map,
    }
    return out


def overview_card_html(A, bio, R='../', preview_mode=False):
    """Artist Overview(<artist>/index.html)의 요약 상자 바로 아래 배치되는 Biography 대표 카드."""
    if not isinstance(bio, dict):
        return ''
    lead = bio.get('artistTopLead') or {}
    title = lead.get('title') or bio.get('title') or 'Biography'
    short_intro = lead.get('shortIntro') or ''
    lead_para = lead.get('lead') or bio.get('lede') or ''
    members = lead.get('members') or []
    cta_label = lead.get('ctaLabel') or '스핏츠의 역사 읽기'
    cov_note = lead.get('coverageNote') or ''
    ch_count = len(bio.get('chapters', []))
    ref_count = len(bio.get('refs', {}))

    mem_html = ''
    if members:
        lis = []
        for m in members:
            anc = m.get('anchor') or 'players'
            lis.append(
                '<li><a href="biography/index.html#%s"><b>%s</b></a><span>%s</span></li>'
                % (attr(anc), esc(m.get('label', '')), esc(m.get('summary', '')))
            )
        mem_html = '<ul class="bio-ov-members" aria-label="네 멤버의 시선">%s</ul>' % ''.join(lis)

    preview_pill = '<span class="tag-pill tag-pill--neutral">로컬 프리뷰 · 게시 보류</span>' if preview_mode else ''

    return (
        '<section class="bio-ov-card" id="ov-biography" aria-labelledby="h-ov-biography">'
        '<div class="bio-ov-head">'
        '<div class="bio-ov-kicker"><span class="tag-pill">Biography · 스핏츠의 역사</span>%s</div>'
        '<h2 id="h-ov-biography"><a href="biography/index.html">%s</a></h2>'
        '%s'
        '</div>'
        '<p class="bio-ov-lead">%s</p>'
        '%s'
        '<div class="bio-ov-foot">'
        '<a class="btn btn--primary" href="biography/index.html">%s →</a>'
        '<span class="bio-ov-meta">%s · %d개 장 · 참고문헌 %d건</span>'
        '</div>'
        '</section>'
        % (
            preview_pill,
            esc(title),
            ('<p class="bio-ov-sub">%s</p>' % esc(short_intro)) if short_intro else '',
            esc(lead_para),
            mem_html,
            esc(cta_label),
            esc(cov_note) if cov_note else '1986~2026',
            ch_count,
            ref_count,
        )
    )


def _format_ref_short_label(ref_obj):
    """섹션 말미 근거 줄에 표시할 간결하고 명확한 출처 라벨."""
    rid = ref_obj.get('id', '')
    title = ref_obj.get('title', rid)
    pub = ref_obj.get('publisher', '')
    acc = ref_obj.get('access', '')
    if rid == 'S01':
        return '『旅の途中』'
    if rid == 'S20':
        return 'SPHILATZ 작품 페이지'
    label = title
    if pub and pub not in label and len(label) < 28:
        label = '%s(%s)' % (label, pub)
    if acc == 'search_excerpt':
        label += '(발췌)'
    elif acc == 'via_site':
        label += '(원문 미열람)'
    return label


def _render_sources_line(sources, refs_map):
    """섹션 말미의 '근거:' 줄 — 참고문헌 #ref-Sxx 앵커 연결 + S01 장/화자 + 원문 미열람 보존."""
    if not sources:
        return ''
    s01_parts = []
    other_parts = []
    seen_other = set()

    for item in sources:
        if isinstance(item, dict):
            rid = item.get('ref', '')
            chap = item.get('chapter', '')
            spks = item.get('speakers') or []
        else:
            rid, chap, spks = str(item), '', []
        if not rid:
            continue
        if rid == 'S01':
            if chap and spks:
                s01_parts.append('%s(%s)' % (esc(chap), esc(', '.join(spks))))
            elif chap:
                s01_parts.append(esc(chap))
            elif spks:
                s01_parts.append('(%s)' % esc(', '.join(spks)))
            else:
                s01_parts.append('')
        else:
            if rid in seen_other:
                continue
            seen_other.add(rid)
            ref_obj = refs_map.get(rid, {'id': rid, 'title': rid})
            lbl = _format_ref_short_label(ref_obj)
            other_parts.append(
                '<a href="#ref-%s" class="bio-src-link">%s<span class="bio-src-code">[%s]</span></a>'
                % (attr(rid), esc(lbl), esc(rid))
            )

    segments = []
    if s01_parts:
        non_empty = [p for p in s01_parts if p]
        s01_anchor = '<a href="#ref-S01" class="bio-src-link">『旅の途中』<span class="bio-src-code">[S01]</span></a>'
        if non_empty:
            segments.append(s01_anchor + ' ' + ', '.join(non_empty))
        else:
            segments.append(s01_anchor)
    segments.extend(other_parts)
    if not segments:
        return ''
    return '<p class="bio-sources"><span class="bio-sources-label">근거:</span> %s</p>' % '; '.join(segments)


def _render_related_links(related, R):
    """섹션 말미 관련 작품 링크 바 — VERIFIED만 안전한 상대 경로 링크, 미등록은 일반 텍스트."""
    if not related:
        return ''
    items = []
    for lk in related:
        label = lk.get('label') or ''
        if not label:
            continue
        status = lk.get('linkStatus') or ''
        href = safe_internal_path(lk.get('path'), lk.get('url'), R) if status == 'VERIFIED' else None
        if href:
            items.append('<li><a class="bio-rel-link" href="%s">%s</a></li>' % (attr(href), esc(label)))
        else:
            items.append('<li><span class="bio-rel-plain" title="아카이브 미등록 작품">%s</span></li>' % esc(label))
    if not items:
        return ''
    return (
        '<div class="bio-related" aria-label="관련 작품">'
        '<span class="bio-related-label">관련 작품</span>'
        '<ul class="bio-related-list">%s</ul>'
        '</div>' % ''.join(items)
    )


def _render_table(block):
    """표 블록 렌더링 — caption, scope=col/row, rowIds 보존, 320/375px 카드 스택 지원."""
    bid = block.get('id', '')
    head = block.get('head') or []
    rows = block.get('rows') or []
    row_ids = block.get('rowIds') or []
    is_timeline = (bid == 'timeline-t1' or len(head) == 2)
    tbl_cls = 'data-table bio-table bio-table--timeline' if is_timeline else 'data-table bio-table bio-table--compare'
    caption = TABLE_CAPTIONS.get(bid, '정리 표')

    thead = '<thead><tr>%s</tr></thead>' % ''.join('<th scope="col">%s</th>' % esc(h) for h in head)
    body_rows = []
    for r_idx, row in enumerate(rows):
        rid = row_ids[r_idx] if r_idx < len(row_ids) else ''
        id_attr = (' id="%s"' % attr(rid)) if rid else ''
        cells = []
        for c_idx, val in enumerate(row):
            col_label = head[c_idx] if c_idx < len(head) else ''
            if c_idx == 0:
                cells.append('<th scope="row" class="bio-cell-head" data-l="%s">%s</th>' % (attr(col_label), esc(val)))
            else:
                cells.append('<td data-l="%s">%s</td>' % (attr(col_label), esc(val)))
        body_rows.append('<tr%s>%s</tr>' % (id_attr, ''.join(cells)))

    return (
        '<div class="table-wrap bio-table-wrap">'
        '<table class="%s" id="%s">'
        '<caption>%s</caption>'
        '%s<tbody>%s</tbody>'
        '</table></div>'
        % (tbl_cls, attr(bid), esc(caption), thead, ''.join(body_rows))
    )


def _render_toc_groups(chapters):
    """목차 HTML (데스크톱 고정 목차와 모바일 접이식 목차에서 동일한 계층 구조 사용)."""
    groups = []
    cur_part = None
    cur_items = []
    for ch in chapters:
        p = ch.get('part') or ''
        if p != cur_part:
            if cur_items:
                groups.append((cur_part, cur_items))
            cur_part = p
            cur_items = []
        cur_items.append((ch['id'], ch['title']))
    if cur_items:
        groups.append((cur_part, cur_items))

    # Append references appendix entry under 부록 or standalone
    if groups and groups[-1][0] == '부록':
        groups[-1][1].append(('bio-references', '참고문헌'))
    else:
        groups.append(('부록', [('bio-references', '참고문헌')]))

    out = []
    for part_name, items in groups:
        lis = ''.join(
            '<li><a href="#%s">%s</a></li>' % (attr(cid), esc(title))
            for cid, title in items
        )
        out.append(
            '<div class="bio-toc-group">'
            '<div class="bio-toc-part">%s</div>'
            '<ul>%s</ul>'
            '</div>' % (esc(part_name), lis)
        )
    return ''.join(out)


def _render_references_section(bio):
    """참고문헌 39건 — 열람 방식(access) 4단계로 구분하고 id="ref-Sxx" 부여."""
    refs_map = bio.get('refs') or {}
    ref_order = bio.get('refOrder') or list(refs_map.keys())
    grouped = {k: [] for k, _ in ACCESS_GROUPS}
    other = []
    for rid in ref_order:
        r = refs_map.get(rid)
        if not r:
            continue
        acc = r.get('access', '')
        if acc in grouped:
            grouped[acc].append(r)
        else:
            other.append(r)

    blocks = []
    for acc_key, group_title in ACCESS_GROUPS:
        items = grouped[acc_key]
        if not items:
            continue
        lis = []
        for r in items:
            rid = r['id']
            title = r.get('title', '')
            url = safe_external_url(r.get('url'))
            if url:
                title_html = '<a class="ext" href="%s" target="_blank" rel="noopener noreferrer">%s</a>' % (attr(url), esc(title))
            else:
                title_html = '<span>%s</span>' % esc(title)
            meta_parts = [x for x in (r.get('creator'), r.get('publisher'), r.get('date')) if x]
            meta_str = ', '.join(meta_parts)
            covers = r.get('covers') or ''
            access_note = ' · 원문 미열람' if acc_key == 'via_site' else (' · 검색 발췌' if acc_key == 'search_excerpt' else '')
            lis.append(
                '<li id="ref-%s">'
                '<span class="bio-ref-id">[%s]</span> '
                '<span class="bio-ref-title">%s</span>'
                '%s'
                '%s'
                '</li>'
                % (
                    attr(rid),
                    esc(rid),
                    title_html,
                    ('<span class="bio-ref-meta"> — %s</span>' % esc(meta_str)) if meta_str else '',
                    ('<span class="use">%s%s</span>' % (esc(covers), esc(access_note))) if (covers or access_note) else '',
                )
            )
        blocks.append(
            '<div class="bio-ref-group">'
            '<h3 class="bio-ref-group-h">%s <small class="muted">(%d건)</small></h3>'
            '<ol class="refs bio-refs-list">%s</ol>'
            '</div>' % (esc(group_title), len(items), ''.join(lis))
        )

    if other:
        lis = []
        for r in other:
            rid = r['id']
            lis.append('<li id="ref-%s"><span class="bio-ref-id">[%s]</span> %s</li>' % (attr(rid), esc(rid), esc(r.get('title', ''))))
        blocks.append('<div class="bio-ref-group"><ol class="refs bio-refs-list">%s</ol></div>' % ''.join(lis))

    reviewed = bio.get('editorialReviewedAt') or bio.get('updated') or ''
    return (
        '<section class="bio-section bio-refs-section" id="bio-references" aria-labelledby="h-bio-references">'
        '<div class="bio-sec-head">'
        '<div class="bio-sec-eyebrow">부록 · 참고문헌 %d건</div>'
        '<h2 id="h-bio-references">참고문헌</h2>'
        '</div>'
        '<p class="bio-refs-intro">편집일 %s. 자료를 확인한 방식에 따라 네 묶음으로 나누어 적었습니다. 원문을 직접 읽지 못한 자료는 항목마다 밝혔습니다.</p>'
        '%s'
        '</section>' % (len(ref_order), esc(reviewed.replace('-', '.')), ''.join(blocks))
    )


def render_page(A, bundle, bio, R, rail_html, head_html, header_html, footer_html, mark_ja_fn, preview_mode=False):
    """<artist>/biography/index.html 전체 페이지 렌더링."""
    chapters = bio.get('chapters') or []
    refs_map = bio.get('refs') or {}
    lead_meta = bio.get('artistTopLead') or {}
    title = bio.get('title') or (A.label_ko() + ' Biography')
    lede = bio.get('lede') or ''
    desc = lead_meta.get('description') or lede
    period = bio.get('period') or {}
    period_str = ('%s~%s' % (period.get('from', ''), period.get('to', ''))) if period.get('from') else '1986~2026'
    reviewed = (bio.get('editorialReviewedAt') or bio.get('updated') or '').replace('-', '.')

    toc_inner = _render_toc_groups(chapters)

    sections_html = []
    cur_part = None
    part_idx = 0
    for ch in chapters:
        part = ch.get('part') or ''
        if part and part != cur_part:
            cur_part = part
            part_idx += 1
            sections_html.append(
                '<div class="bio-part-divider" data-part-index="%d"><span>%s</span></div>'
                % (part_idx, esc(part))
            )

        body_blocks = []
        for blk in ch.get('blocks', []):
            btype = blk.get('type')
            bid = blk.get('id', '')
            id_a = (' id="%s"' % attr(bid)) if bid else ''
            if btype == 'paragraph':
                body_blocks.append('<p%s>%s</p>' % (id_a, esc(blk.get('text', ''))))
            elif btype == 'heading3':
                body_blocks.append('<h3 class="bio-h3"%s>%s</h3>' % (id_a, esc(blk.get('text', ''))))
            elif btype == 'table':
                body_blocks.append(_render_table(blk))

        sec_period = ch.get('period') or ''
        eyebrow = ' · '.join(x for x in (part, sec_period) if x)
        rel_html = _render_related_links(ch.get('related') or [], R)
        src_html = _render_sources_line(ch.get('sources') or [], refs_map)

        sections_html.append(
            '<section class="bio-section" id="%s" data-part="%s" aria-labelledby="h-%s">'
            '<div class="bio-sec-head">'
            '<div class="bio-sec-eyebrow">%s</div>'
            '<h2 id="h-%s">%s</h2>'
            '</div>'
            '<div class="bio-prose">%s</div>'
            '%s%s'
            '</section>'
            % (
                attr(ch['id']),
                attr(part),
                attr(ch['id']),
                esc(eyebrow),
                attr(ch['id']),
                esc(ch['title']),
                ''.join(body_blocks),
                rel_html,
                src_html,
            )
        )

    sections_html.append(_render_references_section(bio))

    preview_banner = ''
    if preview_mode:
        preview_banner = (
            '<div class="bio-preview-note" role="note">'
            '<span class="tag-pill tag-pill--neutral">로컬 비공개 프리뷰</span>'
            '<span>게시가 보류된 후보 원고(A안)의 로컬 확인용 화면입니다.</span>'
            '</div>'
        )

    meta_bits = [
        '수록 시기 %s' % period_str,
        '편집일 %s' % reviewed if reviewed else '',
        '%d개 장' % len(chapters),
        '참고문헌 %d건' % len(refs_map),
    ]
    meta_html = ''.join('<li>%s</li>' % esc(x) for x in meta_bits if x)

    html_doc = f'''<!DOCTYPE html>
<html lang="ko" data-root="{R}" data-page-type="biography"{A.html_attr()}>
<head>
{head_html}
<title>{esc(title)} — {esc(A.name)} Biography | SPHILATZ MUSIC ARCHIVE</title>
<meta name="description" content="{attr(desc)}">
<meta property="og:title" content="{attr(title)} — {attr(A.name)} Biography | SPHILATZ MUSIC ARCHIVE"><meta property="og:type" content="article">
<meta property="og:description" content="{attr(desc)}">
</head>
<body>
<div class="bio-progress" id="bio-progress" aria-hidden="true"><div class="bio-progress-bar"></div></div>
{header_html}
<main id="main" class="wrap archive-shell archive-shell--compact bio-shell">
{rail_html}
<div class="bio-workspace">
  <article class="bio-article" aria-labelledby="bio-title">
    <header class="page-head--inline bio-hero">
      <nav class="breadcrumb" aria-label="현재 위치"><a href="{R}index.html">홈</a><span class="sep">/</span><a href="../index.html"{A.lang_attr()}>{esc(A.name)}</a><span class="sep">/</span><span aria-current="page">Biography</span></nav>
      {preview_banner}
      <p class="bio-kicker">BIOGRAPHY · 스핏츠의 역사</p>
      <h1 id="bio-title">{esc(title)}</h1>
      <p class="bio-standfirst">{esc(lede)}</p>
      <ul class="bio-meta-list" aria-label="문서 정보">{meta_html}</ul>
    </header>

    <div class="bio-toc-mobile">
      <button type="button" class="bio-toc-toggle" id="bio-toc-toggle" aria-expanded="false" aria-controls="bio-toc-mobile-panel">
        <span>차례 ({len(chapters)}개 장 · 참고문헌)</span>
        <span class="bio-toc-chevron" aria-hidden="true">▾</span>
      </button>
      <nav class="bio-toc-panel" id="bio-toc-mobile-panel" aria-label="Biography 목차" hidden>
        {toc_inner}
      </nav>
    </div>

    <div class="bio-body">
      {''.join(sections_html)}
    </div>
  </article>

  <aside class="bio-toc-aside" aria-label="Biography 목차">
    <div class="bio-toc-sticky">
      <div class="bio-toc-title">차례</div>
      <nav class="bio-toc-nav" id="bio-toc-nav" aria-label="장 바로가기">
        {toc_inner}
      </nav>
    </div>
  </aside>
</div>
</main>
{footer_html}
</body>
</html>
'''
    return mark_ja_fn(html_doc)
