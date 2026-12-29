#!/usr/bin/env python3
"""Mr.Children 등 확장 연구 아카이브 렌더러 (data/research/<artist>/)

- data/research/<artist>/ 가 존재하는 아티스트에만 동작한다(스핏츠 등 기존 아티스트 출력 100% 무변경).
- 작품 상세 페이지(albums/singles): 연구 아카이브 섹션(#research) + 곡별 연구 바로가기 카드(.song-research-callout)
- 전용 곡 연구 페이지(<artist>/songs/<song_slug>/index.html): 277곡 각각의 Refined Archive 상세 페이지
- 일본어·한국어 단락(paragraph_id) 1:1 매핑 · source_ids · claim_ids 보존 · 사실/해석 구분 · 자료 상충 표기
- <micro>, <macro> 등 꺾쇠 문자를 포함한 모든 본문을 html.escape()로 안전하게 이스케이프한다.
"""
import html, json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / 'tools'))
import migrate_album as M
import artist_profile as AP
import lyrics_render as LR

esc = lambda s: html.escape(str(s), quote=False)
attr = lambda s: html.escape(str(s), quote=True)

REL_SECTION_META = [
    ('overview', '작품 개요', '概要'),
    ('production', '제작 배경', '制作背景'),
    ('music', '음악적 특징', '音楽的特徴'),
    ('artwork', '아트워크·디자인', 'アートワーク'),
    ('editions', '발매 및 판본', '発売・形態'),
    ('promotion', '프로모션·타이업', 'プロモーション'),
    ('reception', '차트 및 평가', 'チャート・評価'),
    ('live_video', '공연과 영상', 'ライブ・映像'),
    ('track_notes', '곡별 해설', '全曲解説'),
    ('related', '관련 작품', '関連作品'),
]
REL_SECTION_ORDER = {k: i for i, (k, _, _) in enumerate(REL_SECTION_META)}
REL_SECTION_LABELS = {k: (ko, ja) for k, ko, ja in REL_SECTION_META}

SONG_SECTION_META = [
    ('overview', '곡 개요', '楽曲概要'),
    ('background', '제작 배경', '制作背景'),
    ('music', '음악적 특징', '音楽的特徴'),
    ('tieup', '타이업', 'タイアップ'),
    ('versions', '버전 및 녹음', 'バージョン・録音'),
    ('live_video', '공연과 영상', 'ライブ・映像'),
    ('reception', '차트 및 평가', 'チャート・評価'),
    ('related', '관련 작품', '関連作品'),
]
SONG_SECTION_ORDER = {k: i for i, (k, _, _) in enumerate(SONG_SECTION_META)}
SONG_SECTION_LABELS = {k: (ko, ja) for k, ko, ja in SONG_SECTION_META}

SOURCE_TYPE_LABEL = {
    'official_artist': ('공식(아티스트)', '公式(アーティスト)'),
    'official_label': ('공식(레이블)', '公式(レーベル)'),
    'official_tieup': ('공식(타이업)', '公式(タイアップ)'),
    'official_event': ('공식(공연·행사)', '公式(イベント)'),
    'official_award': ('공식(시상·인증)', '公式(賞・認定)'),
    'official_industry': ('업계·권리 공식', '業界・権利公式'),
    'chart': ('차트·인증', 'チャート・認定'),
    'streaming_service': ('스트리밍·스토어', '配信・ストア'),
    'retailer': ('음반 판매점', '販売店'),
    'specialist_media': ('음악 전문매체', '音楽専門媒体'),
    'news_media': ('뉴스·언론', 'ニュース'),
    'interview': ('인터뷰·대담', 'インタビュー'),
    'book': ('서적·문헌', '書籍・文献'),
    'library': ('도서관 서지', '図書館書誌'),
    'secondary_db': ('백과·음반 DB', '百科・DB'),
    'fan_site': ('팬 기록·DB', 'ファン記録・DB'),
}

EVIDENCE_BASIS_LABEL = {
    'official_or_industry': ('공식·업계', '公式・業界'),
    'press_or_interview': ('매체·인터뷰', '媒体・取材'),
    'encyclopedia_or_database_only': ('백과·DB', '百科・DB'),
    'fan_or_database_only': ('팬·DB', 'ファン・DB'),
}

REC_TYPE_LABEL = {
    'studio': ('스튜디오 녹음', 'スタジオ録音'),
    'live': ('라이브 음원', 'ライブ音源'),
    'studio_live': ('스튜디오 라이브', 'スタジオライブ'),
    'instrumental': ('인스트루멘털', 'インスト'),
    'remix': ('리믹스', 'リミックス'),
    'alternate_version': ('별도 버전', '別バージョン'),
    're_recording': ('재녹음', '再録音'),
    'music_video': ('뮤직비디오', 'MV'),
    'live_video': ('라이브 영상', 'ライブ映像'),
    'video_program': ('영상 프로그램', '映像作品'),
}

REL_TYPE_LABEL = {
    'single_from': ('선행·컷 싱글', 'シングル'),
    'compiled_in': ('베스트·모음 수록', '収録アルバム'),
    'included_in': ('수록 작품', '収録作'),
    'b_side_on': ('커플링 수록', 'カップリング収録'),
    'live_version_of': ('라이브 버전', 'ライブ版'),
    'video_of': ('관련 영상', '関連映像'),
    'tour_of': ('관련 투어·공연', '関連ツアー'),
    'followed_by': ('연속 발매', '関連リリース'),
    'same_title_as': ('동명 별도 발매', '同名別作品'),
    'appears_on': ('수록 발매', '収録リリース'),
}

METRIC_LABEL = {
    'weekly_peak': ('주간 최고', '週間最高'),
    'monthly_rank': ('월간 순위', '月間順位'),
    'yearly_rank': ('연간 순위', '年間順位'),
    'sales': ('판매량', '売上'),
    'weeks': ('차트인 주수', '登場週数'),
    'streams': ('스트리밍', 'ストリーミング'),
    'downloads': ('다운로드', 'ダウンロード'),
}


def fmt_dur(sec):
    if sec is None:
        return '—'
    try:
        s = int(sec)
        return '%d:%02d' % (s // 60, s % 60)
    except Exception:
        return str(sec)


def fmt_num(val, unit=''):
    if val is None:
        return '—'
    if isinstance(val, int):
        s = '{:,}'.format(val)
    elif isinstance(val, float):
        s = '{:,}'.format(val).rstrip('0').rstrip('.')
    else:
        s = str(val)
    return (s + (unit or '')).strip()


def biling(ko, ja):
    return '<span class="rl-ko">%s</span><span class="rl-ja" lang="ja">%s</span>' % (esc(ko), esc(ja))


def biling_html(ko_html, ja_html):
    return '<span class="rl-ko">%s</span><span class="rl-ja" lang="ja">%s</span>' % (ko_html, ja_html)


class ResSources:
    """페이지 단위 연구 출처 번호 매기기 (id="rsrc-1", "rsrc-2", ... — 기존 #sources의 ref-N과 ID 충돌 방지)."""

    def __init__(self, sources_by_id):
        self.by_id = sources_by_id
        self.order = []
        self.index = {}

    def num(self, sid):
        if sid not in self.by_id:
            return None
        if sid not in self.index:
            self.order.append(sid)
            self.index[sid] = len(self.order)
        return self.index[sid]

    def cites_html(self, sids):
        if not sids:
            return ''
        nums = []
        for sid in sids:
            n = self.num(sid)
            if n and n not in nums:
                nums.append((n, sid))
        if not nums:
            return ''
        links = []
        for n, sid in nums:
            src = self.by_id[sid]
            tip = '%s — %s' % (src.get('title', ''), src.get('publisher', ''))
            links.append('<a class="res-cite" href="#rsrc-%d" data-src-ref="%s" title="%s">[%d]</a>' % (
                n, attr(sid), attr(tip), n))
        return '<span class="res-cites">%s</span>' % ''.join(links)

    def section_html(self, open_default=False):
        if not self.order:
            return ''
        items = []
        for sid in self.order:
            n = self.index[sid]
            d = self.by_id[sid]
            title = esc(d.get('title') or sid)
            url = d.get('url') or ''
            t_html = ('<span class="t"><a href="%s" target="_blank" rel="noopener noreferrer">%s</a></span>' % (attr(url), title)) if url else ('<span class="t">%s</span>' % title)
            st = d.get('source_type') or ''
            st_ko, st_ja = SOURCE_TYPE_LABEL.get(st, (st, st))
            pub = esc(d.get('publisher') or '')
            pdate = d.get('published_date')
            adate = d.get('accessed_date')
            meta_ko = ' · '.join(x for x in (pub, ('발행 ' + esc(pdate)) if pdate else '', ('열람 ' + esc(adate)) if adate else '', esc(st_ko)) if x)
            meta_ja = ' · '.join(x for x in (pub, ('公開 ' + esc(pdate)) if pdate else '', ('閲覧 ' + esc(adate)) if adate else '', esc(st_ja)) if x)
            items.append(
                '<li id="rsrc-%d" data-src-ref="%s">'
                '<div class="res-src-title">%s</div>'
                '<div class="res-src-meta"><span class="rl-ko">%s</span><span class="rl-ja" lang="ja">%s</span></div>'
                '</li>' % (n, attr(sid), t_html, meta_ko, meta_ja)
            )
        op = ' open' if open_default else ''
        return (
            '<details class="res-sec res-sec--sources" id="research-sources"%s>'
            '<summary><span class="res-sec-title">%s</span><span class="res-sec-cnt num">%d</span></summary>'
            '<div class="res-sec-body">'
            '<p class="res-src-note"><span class="rl-ko">본문 내 [번호]는 아래 검증 출처 목록과 연결됩니다. 외부 링크는 발행처와 열람일을 함께 기록했습니다.</span>'
            '<span class="rl-ja" lang="ja">本文中の［番号］は以下の確認済み出典一覧に対応します。外部リンクには発行元と閲覧日を併記しています。</span></p>'
            '<ol class="res-src-list">%s</ol>'
            '</div></details>'
            % (op, biling('연구 출처', '出典一覧'), len(self.order), ''.join(items))
        )


class ResearchStore:
    """아티스트 1팀의 data/research/<artist>/ 로더 및 인덱서."""

    def __init__(self, artist_id):
        self.artist_id = artist_id
        self.root = HERE / 'data/research' / artist_id
        self.enabled = (self.root / 'mapping.json').is_file()
        if not self.enabled:
            return
        self.mapping = json.loads((self.root / 'mapping.json').read_text(encoding='utf-8'))
        sources_list = json.loads((self.root / 'sources.json').read_text(encoding='utf-8'))
        self.sources = {s['source_id']: s for s in sources_list}
        recs_list = json.loads((self.root / 'recordings.json').read_text(encoding='utf-8'))
        self.recordings = {r['recording_id']: r for r in recs_list}
        self.recs_by_song = {}
        for r in recs_list:
            if r.get('song_id'):
                self.recs_by_song.setdefault(r['song_id'], []).append(r)
        rels_data = json.loads((self.root / 'relationships.json').read_text(encoding='utf-8'))
        self.external_works = {e['external_id']: e for e in rels_data.get('external_works', [])}
        self.rels_by_entity = {}
        for rel in rels_data.get('relationships', []):
            f_id = rel.get('from')
            t_id = rel.get('to') or rel.get('to_external')
            if f_id:
                self.rels_by_entity.setdefault(f_id, []).append(('out', rel))
            if t_id and not rel.get('to_external'):
                self.rels_by_entity.setdefault(t_id, []).append(('in', rel))
        self.claims_meta = json.loads((self.root / 'claims_meta.json').read_text(encoding='utf-8'))

        self.rel_by_site = {x['site_id']: x for x in self.mapping.get('releases', [])}
        self.rel_by_incoming = {x['release_id']: x for x in self.mapping.get('releases', [])}
        self.song_by_incoming = {x['song_id']: x for x in self.mapping.get('songs', [])}
        self.song_by_site_id = {x['site_id']: x for x in self.mapping.get('songs', [])}
        self.song_by_slug = {x['song_slug']: x for x in self.mapping.get('songs', [])}
        self._rel_cache = {}
        self._song_cache = {}

    def get_release(self, site_id):
        if not self.enabled or site_id not in self.rel_by_site:
            return None
        if site_id not in self._rel_cache:
            p = self.root / 'releases' / (site_id + '.json')
            self._rel_cache[site_id] = json.loads(p.read_text(encoding='utf-8')) if p.is_file() else None
        return self._rel_cache[site_id]

    def get_song_by_slug(self, slug):
        if not self.enabled or slug not in self.song_by_slug:
            return None
        if slug not in self._song_cache:
            p = self.root / 'songs' / (slug + '.json')
            self._song_cache[slug] = json.loads(p.read_text(encoding='utf-8')) if p.is_file() else None
        return self._song_cache[slug]

    def get_song_by_site_id(self, site_song_id):
        m = self.song_by_site_id.get(site_song_id) if self.enabled else None
        return self.get_song_by_slug(m['song_slug']) if m else None

    def has_conflict(self, claim_ids):
        return any((self.claims_meta.get(cid) or {}).get('status') == 'CONFLICT' for cid in (claim_ids or []))

    def entity_link(self, R, eid, is_external=False):
        """엔티티 ID(release_id / song_id / external_id) → (제목, href 또는 None, 분류 라벨)"""
        if is_external or eid in self.external_works:
            ew = self.external_works.get(eid)
            if not ew:
                return eid, None, ('외부 작품', '関連作')
            href = (R + ew['site_path']) if ew.get('site_path') else None
            cat_l = {'video': ('영상 작품', '映像作品'), 'album': ('관련 음반', '関連アルバム'), 'compilation': ('베스트', 'ベスト'), 'single': ('싱글', 'シングル')}.get(ew.get('category', ''), ('관련 작품', '関連作'))
            return ew.get('title_ja', eid), href, cat_l
        if eid in self.rel_by_incoming:
            rm = self.rel_by_incoming[eid]
            return rm['title_ja'], R + rm['site_path'], ('발매 작품', '作品')
        if eid in self.song_by_incoming:
            sm = self.song_by_incoming[eid]
            return sm['site_title'], R + sm['song_page'], ('곡', '楽曲')
        return eid, None, ('관련 항목', '関連')


def _render_controls_bar(title_ko, title_ja, stats_ko, stats_ja, toc_chips):
    chips = ''.join(
        '<a class="res-chip" href="#%s">%s</a>' % (attr(cid), biling(lko, lja))
        for cid, lko, lja in toc_chips
    )
    return (
        '<div class="res-bar" data-res-bar>'
        '<div class="res-bar-top">'
        '<div class="res-bar-meta">%s</div>'
        '<div class="res-bar-actions">'
        '<div class="seg res-lang-seg" role="group" aria-label="연구 본문 언어 전환">'
        '<button type="button" data-res-lang="ko" aria-pressed="true">한국어</button>'
        '<button type="button" data-res-lang="ja" aria-pressed="false" lang="ja">日本語</button>'
        '<button type="button" data-res-lang="both" aria-pressed="false">한·일 병기</button>'
        '</div>'
        '<button type="button" class="res-toggle-all" data-res-expand-all aria-expanded="false">'
        '<span class="rl-ko">섹션 모두 펼치기</span><span class="rl-ja" lang="ja">すべて開く</span>'
        '</button>'
        '</div>'
        '</div>'
        '<div class="res-legend">'
        '<span class="res-legend-item"><span class="res-badge res-badge--fact">%s</span> %s</span>'
        '<span class="res-legend-item"><span class="res-badge res-badge--interp">%s</span> %s</span>'
        '<span class="res-legend-item"><span class="res-badge res-badge--conflict">%s</span> %s</span>'
        '</div>'
        '%s'
        '</div>'
        % (
            biling(stats_ko, stats_ja),
            biling('사실', '事実'), biling('출처 기반 확인 사실', '出典確認済みの事実'),
            biling('해석', '分析'), biling('비평·음악적 분석(사실과 구분)', '音楽的分析・考察'),
            biling('자료 상충', '資料相違'), biling('자료 간 수치·내용 차이 병기', '資料間の相違を併記'),
            ('<nav class="res-chips" aria-label="연구 섹션 빠른 이동">%s</nav>' % chips) if chips else '',
        )
    )


def _render_paragraph(store, p, rsrc, R, current_release_site_id=None, track_anchor_by_song=None):
    pid = p['paragraph_id']
    kind = p.get('kind') or 'fact'
    cids = p.get('claim_ids') or []
    sids = p.get('source_ids') or []
    is_interp = kind == 'interpretation'
    is_conflict = store.has_conflict(cids)
    badges = []
    if is_interp:
        badges.append('<span class="res-badge res-badge--interp">%s</span>' % biling('해석', '分析'))
    if is_conflict:
        badges.append('<span class="res-badge res-badge--conflict">%s</span>' % biling('자료 상충', '資料相違'))
    # Link to song page if track_notes paragraph has song_id
    song_link = ''
    if p.get('song_id') and p['song_id'] in store.song_by_incoming:
        sm = store.song_by_incoming[p['song_id']]
        song_href = R + sm['song_page']
        song_link = '<a class="res-song-pill" href="%s">「<span lang="ja">%s</span>」 <span aria-hidden="true">→</span></a>' % (
            attr(song_href), esc(sm['site_title']))
        if track_anchor_by_song and sm['site_id'] in track_anchor_by_song:
            anc = track_anchor_by_song[sm['site_id']]
            song_link += ' <a class="res-track-pill" href="#%s">#%s</a>' % (attr(anc), esc(anc))
    head_html = ''
    if badges or song_link:
        head_html = '<div class="res-para-head">%s%s</div>' % (''.join(badges), song_link)
    cites = rsrc.cites_html(sids)
    ko_txt = M.mark_ja(esc(p.get('ko') or ''))
    ja_txt = esc(p.get('ja') or '')
    return (
        '<div class="res-para%s" id="%s" data-para-key="%s" data-kind="%s" data-claim-ids="%s" data-source-ids="%s">'
        '%s'
        '<p class="rl-ko">%s%s</p>'
        '<p class="rl-ja" lang="ja">%s%s</p>'
        '</div>'
        % (
            ' res-para--interp' if is_interp else '',
            attr(pid), attr(pid), attr(kind), attr(','.join(cids)), attr(','.join(sids)),
            head_html,
            ko_txt, cites,
            ja_txt, cites,
        )
    )


def _render_credits_details(credits_list, rsrc, sec_id='res-credits'):
    if not credits_list:
        return '', None
    rows = []
    for c in credits_list:
        role_ko = c.get('role_ko') or c.get('role_ja') or ''
        role_ja = c.get('role_ja') or role_ko
        names = ', '.join('<span lang="ja">%s</span>' % esc(n) for n in (c.get('names') or []))
        cites = rsrc.cites_html(c.get('source_ids'))
        rows.append('<tr><td data-l="곡명"><span class="res-cr-role">%s</span></td><td>%s%s</td></tr>' % (biling(role_ko, role_ja), names, cites))
    html_ = (
        '<details class="res-sec" id="%s">'
        '<summary><span class="res-sec-title">%s</span><span class="res-sec-cnt num">%d</span></summary>'
        '<div class="res-sec-body"><div class="table-wrap"><table class="data-table res-table"><tbody>%s</tbody></table></div></div>'
        '</details>'
        % (attr(sec_id), biling('크레디트 상세', 'クレジット詳細'), len(rows), ''.join(rows))
    )
    return html_, (sec_id, '크레디트', 'クレジット')


def _render_charts_certs_details(charts, certs, rsrc, sec_id='res-charts'):
    if not charts and not certs:
        return '', None
    parts = []
    if charts:
        rows = []
        for ch in charts:
            cko = ch.get('chart_ko') or ch.get('chart_ja') or ''
            cja = ch.get('chart_ja') or cko
            mko, mja = METRIC_LABEL.get(ch.get('metric', ''), (ch.get('metric', ''), ch.get('metric', '')))
            val = fmt_num(ch.get('value'), ch.get('unit') or '')
            per = ch.get('period') or ch.get('as_of') or '—'
            eb = ch.get('evidence_basis') or ''
            eb_ko, eb_ja = EVIDENCE_BASIS_LABEL.get(eb, (eb, eb))
            badges = []
            if ch.get('conflict'):
                badges.append('<span class="res-badge res-badge--conflict">%s</span>' % biling('상충', '相違'))
            if eb_ko:
                badges.append('<span class="res-badge res-badge--basis">%s</span>' % biling(eb_ko, eb_ja))
            cites = rsrc.cites_html(ch.get('source_ids'))
            rows.append(
                '<tr><th scope="row" data-l="차트">%s</th>'
                '<td data-l="항목">%s</td>'
                '<td data-l="기록" class="num"><b>%s</b></td>'
                '<td data-l="기준">%s</td>'
                '<td data-l="근거">%s%s</td></tr>'
                % (biling(cko, cja), biling(mko, mja), esc(val), esc(per), ' '.join(badges), cites)
            )
        parts.append(
            '<h4 class="res-subh">%s</h4>'
            '<div class="table-wrap"><table class="data-table stack res-table">'
            '<thead><tr><th scope="col">%s</th><th scope="col">%s</th><th scope="col">%s</th><th scope="col">%s</th><th scope="col">%s</th></tr></thead>'
            '<tbody>%s</tbody></table></div>'
            % (biling('차트 기록', 'チャート記録'), biling('차트', 'チャート'), biling('지표', '指標'),
               biling('기록', '記録'), biling('시기', '時期'), biling('근거·출처', '根拠・出典'), ''.join(rows))
        )
    if certs:
        rows = []
        for ct in certs:
            body = esc(ct.get('body') or '')
            tko = ct.get('type_ko') or ct.get('type_ja') or ''
            tja = ct.get('type_ja') or tko
            lko = ct.get('level_ko') or ct.get('level') or ''
            lja = ct.get('level') or lko
            dt = esc(ct.get('date') or '—')
            eb = ct.get('evidence_basis') or ''
            eb_ko, eb_ja = EVIDENCE_BASIS_LABEL.get(eb, (eb, eb))
            cites = rsrc.cites_html(ct.get('source_ids'))
            rows.append(
                '<tr><th scope="row" data-l="기관">%s</th>'
                '<td data-l="구분">%s</td>'
                '<td data-l="등급·수상"><b>%s</b></td>'
                '<td data-l="시기" class="num">%s</td>'
                '<td data-l="근거"><span class="res-badge res-badge--basis">%s</span>%s</td></tr>'
                % (body, biling(tko, tja), biling(lko, lja), dt, biling(eb_ko, eb_ja), cites)
            )
        parts.append(
            '<h4 class="res-subh">%s</h4>'
            '<div class="table-wrap"><table class="data-table stack res-table">'
            '<thead><tr><th scope="col">%s</th><th scope="col">%s</th><th scope="col">%s</th><th scope="col">%s</th><th scope="col">%s</th></tr></thead>'
            '<tbody>%s</tbody></table></div>'
            % (biling('인증 및 수상', '認定・受賞'), biling('기관', '機関'), biling('부문', '区分'),
               biling('등급·내용', '等級・内容'), biling('시기', '時期'), biling('근거·출처', '根拠・出典'), ''.join(rows))
        )
    cnt = len(charts or []) + len(certs or [])
    html_ = (
        '<details class="res-sec" id="%s">'
        '<summary><span class="res-sec-title">%s</span><span class="res-sec-cnt num">%d</span></summary>'
        '<div class="res-sec-body">%s</div>'
        '</details>'
        % (attr(sec_id), biling('차트 · 인증 · 수상', 'チャート・認定・受賞'), cnt, ''.join(parts))
    )
    return html_, (sec_id, '차트·인증', 'チャート・認定')


def _render_tieups_videos_details(store, tieups, videos, rsrc, R, sec_id='res-tieups'):
    if not tieups and not videos:
        return '', None
    parts = []
    if tieups:
        rows = []
        for tu in tieups:
            dko = M.mark_ja(esc(tu.get('desc_ko') or tu.get('desc_ja') or ''))
            dja = esc(tu.get('desc_ja') or '')
            per = esc(tu.get('period') or '—')
            song_cell = ''
            if tu.get('song_id') and tu['song_id'] in store.song_by_incoming:
                sm = store.song_by_incoming[tu['song_id']]
                song_cell = '<a href="%s" lang="ja">「%s」</a>' % (attr(R + sm['song_page']), esc(sm['site_title']))
            cites = rsrc.cites_html(tu.get('source_ids'))
            if song_cell:
                rows.append('<tr><th scope="row" data-l="곡">%s</th><td data-l="타이업">%s%s</td><td data-l="시기" class="num">%s</td></tr>' % (
                    song_cell, biling_html(dko, dja), cites, per))
            else:
                rows.append('<tr><td data-l="타이업">%s%s</td><td data-l="시기" class="num">%s</td></tr>' % (
                    biling_html(dko, dja), cites, per))
        has_song_col = any(tu.get('song_id') and tu['song_id'] in store.song_by_incoming for tu in tieups)
        thead = ('<thead><tr><th scope="col">%s</th><th scope="col">%s</th><th scope="col">%s</th></tr></thead>' % (
            biling('수록곡', '楽曲'), biling('타이업', 'タイアップ'), biling('시기', '時期'))) if has_song_col else (
            '<thead><tr><th scope="col">%s</th><th scope="col">%s</th></tr></thead>' % (biling('타이업', 'タイアップ'), biling('시기', '時期')))
        parts.append(
            '<h4 class="res-subh">%s</h4><div class="table-wrap"><table class="data-table stack res-table">%s<tbody>%s</tbody></table></div>'
            % (biling('타이업 기록', 'タイアップ記録'), thead, ''.join(rows))
        )
    if videos:
        rows = []
        for v in videos:
            vt = esc(v.get('title') or '—')
            if v.get('song_id') and v['song_id'] in store.song_by_incoming:
                sm = store.song_by_incoming[v['song_id']]
                vt = '<a href="%s" lang="ja">「%s」</a>' % (attr(R + sm['song_page']), vt)
            else:
                vt = '「%s」' % vt
            director = esc(v.get('director') or '—')
            yr = esc(v.get('year') or '—')
            cites = rsrc.cites_html(v.get('source_ids'))
            rows.append('<tr><th scope="row" data-l="영상">%s</th><td data-l="감독"><span lang="ja">%s</span></td><td data-l="연도" class="num">%s%s</td></tr>' % (
                vt, director, yr, cites))
        parts.append(
            '<h4 class="res-subh">%s</h4><div class="table-wrap"><table class="data-table stack res-table">'
            '<thead><tr><th scope="col">%s</th><th scope="col">%s</th><th scope="col">%s</th></tr></thead>'
            '<tbody>%s</tbody></table></div>'
            % (biling('뮤직비디오·영상 기록', 'MV・映像記録'), biling('제목', 'タイトル'), biling('감독', '監督'), biling('연도', '年'), ''.join(rows))
        )
    cnt = len(tieups or []) + len(videos or [])
    html_ = (
        '<details class="res-sec" id="%s">'
        '<summary><span class="res-sec-title">%s</span><span class="res-sec-cnt num">%d</span></summary>'
        '<div class="res-sec-body">%s</div>'
        '</details>'
        % (attr(sec_id), biling('타이업 · 뮤직비디오', 'タイアップ・MV'), cnt, ''.join(parts))
    )
    return html_, (sec_id, '타이업·영상', 'タイアップ・MV')


def _render_editions_details(store, editions, rsrc, R, sec_id='res-editions'):
    if not editions:
        return '', None
    cards = []
    for ed in editions:
        nko = ed.get('name_ko') or ed.get('name_ja') or ed.get('edition_id', '')
        nja = ed.get('name_ja') or nko
        fmt = esc(ed.get('format') or '—')
        cat = esc(ed.get('catalog') or '—')
        rdate = esc(ed.get('release_date') or '—')
        price = esc(ed.get('price_text') or '—')
        notes_ko = M.mark_ja(esc(ed.get('notes_ko') or ''))
        notes_ja = esc(ed.get('notes_ja') or '')
        cites = rsrc.cites_html(ed.get('source_ids'))
        notes_h = ('<p class="res-ed-note">%s%s</p>' % (biling_html(notes_ko, notes_ja), cites)) if (notes_ko or notes_ja) else (('<p class="res-ed-note">%s</p>' % cites) if cites else '')

        tracks = ed.get('tracks') or []
        tr_html = ''
        if tracks:
            trows = []
            for tr in tracks:
                disc = tr.get('disc') or 1
                order = tr.get('order') or 0
                d_label = '%d-%02d' % (disc, order) if any((x.get('disc') or 1) > 1 for x in tracks) else '%02d' % order
                title = esc(tr.get('title_as_printed') or '')
                rec_id = tr.get('recording_id')
                rec = store.recordings.get(rec_id) if rec_id else None
                rec_badge = ''
                song_href = None
                if rec:
                    rt_ko, rt_ja = REC_TYPE_LABEL.get(rec.get('recording_type', ''), (rec.get('recording_type', ''), rec.get('recording_type', '')))
                    vlab = (' · ' + esc(rec['version_label'])) if rec.get('version_label') else ''
                    rec_badge = '<span class="res-badge res-badge--rec">%s%s</span>' % (biling(rt_ko, rt_ja), vlab)
                    if rec.get('song_id') and rec['song_id'] in store.song_by_incoming:
                        song_href = R + store.song_by_incoming[rec['song_id']]['song_page']
                t_cell = ('<a href="%s" lang="ja">「%s」</a>' % (attr(song_href), title)) if song_href else ('<span lang="ja">「%s」</span>' % title)
                hid = ' <span class="res-badge res-badge--basis">%s</span>' % biling('히든', '隠し') if tr.get('hidden') else ''
                for tsid in (tr.get('source_ids') or []):
                    rsrc.num(tsid)
                trows.append(
                    '<tr><td class="num muted" data-l="#">%s</td>'
                    '<td data-l="곡명">%s%s</td>'
                    '<td data-l="녹음 구분">%s</td>'
                    '<td class="r num" data-l="길이">%s</td></tr>'
                    % (d_label, t_cell, hid, rec_badge or '—', esc(fmt_dur(tr.get('duration_sec'))))
                )
            tr_html = (
                '<details class="res-ed-tracks"><summary>%s <span class="num muted">(%d)</span></summary>'
                '<div class="table-wrap"><table class="data-table stack res-table">'
                '<thead><tr><th scope="col">#</th><th scope="col">%s</th><th scope="col">%s</th><th scope="col" class="r">%s</th></tr></thead>'
                '<tbody>%s</tbody></table></div></details>'
                % (biling('판본 수록곡 · 녹음 연결 보기', '収録曲・録音リンクを見る'), len(tracks),
                   biling('수록 표기', '表記'), biling('녹음·버전', '録音・版'), biling('시간', '時間'), ''.join(trows))
            )
        cards.append(
            '<div class="res-ed-card" id="%s">'
            '<div class="res-ed-head"><h4>%s</h4><span class="res-badge res-badge--basis">%s</span></div>'
            '<div class="res-ed-meta"><span><b>%s</b> <span class="num">%s</span></span><span><b>%s</b> <span class="num">%s</span></span><span><b>%s</b> %s</span></div>'
            '%s%s</div>'
            % (attr(ed.get('edition_id') or ''), biling(nko, nja), fmt,
               biling('발매일', '発売日'), rdate, biling('품번', '品番'), cat, biling('정가', '価格'), price,
               notes_h, tr_html)
        )
    html_ = (
        '<details class="res-sec" id="%s">'
        '<summary><span class="res-sec-title">%s</span><span class="res-sec-cnt num">%d</span></summary>'
        '<div class="res-sec-body"><div class="res-ed-grid">%s</div></div>'
        '</details>'
        % (attr(sec_id), biling('발매 판본 · 녹음 상세', '形態・録音詳細'), len(editions), ''.join(cards))
    )
    return html_, (sec_id, '판본·녹음', '形態・録音')


def _render_related_details(store, entity_id, rsrc, R, sec_id='res-related-links'):
    rels = store.rels_by_entity.get(entity_id) or []
    if not rels:
        return '', None
    seen = set()
    rows = []
    for direction, rel in rels:
        rtype = rel.get('type') or ''
        if rtype == 'appears_on':
            continue  # shown in release_refs / tracklists
        target = (rel.get('to') or rel.get('to_external')) if direction == 'out' else rel.get('from')
        is_ext = bool(direction == 'out' and rel.get('to_external'))
        if not target or target == entity_id:
            continue
        k = (rtype, target)
        if k in seen:
            continue
        seen.add(k)
        title, href, cat_l = store.entity_link(R, target, is_external=is_ext)
        r_ko, r_ja = REL_TYPE_LABEL.get(rtype, (rtype, rtype))
        cites = rsrc.cites_html(rel.get('source_ids'))
        t_cell = ('<a href="%s" lang="ja"><b>「%s」</b></a>' % (attr(href), esc(title))) if href else ('<span lang="ja">「%s」</span>' % esc(title))
        rows.append(
            '<tr><th scope="row" data-l="관계">%s</th><td data-l="작품">%s</td><td data-l="분류">%s%s</td></tr>'
            % (biling(r_ko, r_ja), t_cell, biling(cat_l[0], cat_l[1]), cites)
        )
    if not rows:
        return '', None
    html_ = (
        '<details class="res-sec" id="%s">'
        '<summary><span class="res-sec-title">%s</span><span class="res-sec-cnt num">%d</span></summary>'
        '<div class="res-sec-body"><div class="table-wrap"><table class="data-table stack res-table">'
        '<thead><tr><th scope="col">%s</th><th scope="col">%s</th><th scope="col">%s</th></tr></thead>'
        '<tbody>%s</tbody></table></div></div>'
        '</details>'
        % (attr(sec_id), biling('연결 작품 · 관계', '関連作品リンク'), len(rows),
           biling('관계', '関係'), biling('작품·곡', '作品・楽曲'), biling('구분', '区分'), ''.join(rows))
    )
    return html_, (sec_id, '연결 작품', '関連作品')


def render_release_dossier(store, site_id, R, track_anchor_by_song=None):
    """작품 상세 페이지용 연구 아카이브 섹션(#research) + 연구 출처(#research-sources) 렌더링.
    (dossier_html, sources_html, ('research', '연구 아카이브')) 반환."""
    rec = store.get_release(site_id)
    if not rec:
        return '', '', None
    rsrc = ResSources(store.sources)
    for msid in (rec.get('metadata_source_ids') or []):
        rsrc.num(msid)
    toc_chips = []

    # 1. Summary banner
    sum_ko = M.mark_ja(esc(rec.get('summary_ko') or ''))
    sum_ja = esc(rec.get('summary_ja') or '')
    title_gloss = ''
    if rec.get('title_ko') and rec.get('title_ko_status') == 'unofficial_gloss':
        title_gloss = (
            '<div class="res-gloss"><span class="rl-ko">원제 <b lang="ja">%s</b> · 비공식 뜻풀이: %s</span>'
            '<span class="rl-ja" lang="ja">原題 <b>%s</b>（非公式韓国語訳：%s）</span></div>'
            % (esc(rec['title_ja']), esc(rec['title_ko']), esc(rec['title_ja']), esc(rec['title_ko']))
        )
    summary_html = (
        '<div class="res-summary">'
        '%s'
        '<p class="lead rl-ko">%s</p>'
        '<p class="lead rl-ja" lang="ja">%s</p>'
        '</div>'
        % (title_gloss, sum_ko, sum_ja)
    )

    # 2. Narrative sections in canonical order (overview open by default, rest collapsible)
    secs = sorted(
        rec.get('sections') or [],
        key=lambda s: REL_SECTION_ORDER.get(s['section_id'].split('.')[-1], 99)
    )
    sec_blocks = []
    n_paras = 0
    for sec in secs:
        sk = sec['section_id'].split('.')[-1]
        lko, lja = REL_SECTION_LABELS.get(sk, (sec.get('heading_ko') or sk, sec.get('heading_ja') or sk))
        paras = sec.get('paragraphs') or []
        if not paras:
            continue
        n_paras += len(paras)
        p_html = ''.join(_render_paragraph(store, p, rsrc, R, site_id, track_anchor_by_song) for p in paras)
        is_open = ' open' if sk == 'overview' else ''
        sec_blocks.append(
            '<details class="res-sec" id="%s" data-res-section="%s"%s>'
            '<summary><span class="res-sec-title">%s</span><span class="res-sec-cnt num">%d</span></summary>'
            '<div class="res-sec-body prose">%s</div>'
            '</details>'
            % (attr(sec['section_id']), attr(sk), is_open, biling(lko, lja), len(paras), p_html)
        )
        toc_chips.append((sec['section_id'], lko, lja))

    # 3. Structured research panels
    for fn_res in (
        _render_credits_details(rec.get('credits'), rsrc, 'res-credits'),
        _render_charts_certs_details(rec.get('charts'), rec.get('certifications'), rsrc, 'res-charts'),
        _render_tieups_videos_details(store, rec.get('tieups'), rec.get('videos'), rsrc, R, 'res-tieups'),
        _render_editions_details(store, rec.get('editions'), rsrc, R, 'res-editions'),
        _render_related_details(store, rec['release_id'], rsrc, R, 'res-related-links'),
    ):
        if fn_res[0]:
            sec_blocks.append(fn_res[0])
            toc_chips.append(fn_res[1])

    # 4. Research Sources (placed inside #sources section by caller so bibliography preserves original external titles)
    src_html = rsrc.section_html(open_default=False)
    if src_html:
        toc_chips.append(('research-sources', '연구 출처', '出典'))

    stats_ko = '검증 연구 단락 %d개 · 출처 %d건 · 판본 %d종' % (n_paras, len(rsrc.order), len(rec.get('editions') or []))
    stats_ja = '確認済み研究段落 %d件・出典 %d件・形態 %d種' % (n_paras, len(rsrc.order), len(rec.get('editions') or []))
    bar = _render_controls_bar('연구 아카이브', '研究アーカイブ', stats_ko, stats_ja, toc_chips)

    full_html = (
        '<section class="section wrap research-dossier" id="research" data-research-lang="ko" aria-labelledby="h-research">'
        '<div class="section-head"><h2 id="h-research">%s</h2><span class="meta num">%d개 단락 · %d 출처</span></div>'
        '%s%s<div class="res-stack">%s</div>'
        '</section>'
        % (biling('연구 아카이브', '研究アーカイブ'), n_paras, len(rsrc.order), bar, summary_html, ''.join(sec_blocks))
    )
    return full_html, src_html, ('research', '연구 아카이브')


def render_song_callout(store, site_song_id, R):
    """작품 상세 페이지의 <article class="song"> 하단에 표시하는 곡 연구 바로가기 카드."""
    if not store or not store.enabled or not site_song_id:
        return ''
    sg = store.get_song_by_site_id(site_song_id)
    if not sg:
        # Special case: B-SIDE 「花」 links to hana-memento-mori
        if site_song_id == '花' and 'hana-memento-mori' in store.song_by_slug:
            sm = store.song_by_slug['hana-memento-mori']
            return (
                '<div class="song-research-callout">'
                '<div class="src-co-meta">연계 곡 연구 · <span lang="ja">%s</span> (B-SIDE 별도 녹음 포함)</div>'
                '<a class="src-co-btn" href="%s">곡 연구 페이지 보기 →</a>'
                '</div>'
                % (esc(sm['site_title']), attr(R + sm['song_page']))
            )
        return ''
    n_paras = sum(len(s.get('paragraphs') or []) for s in (sg.get('sections') or []))
    n_recs = len(sg.get('recording_ids') or [])
    ov = next((s for s in (sg.get('sections') or []) if s['section_id'].endswith('.overview')), None)
    teaser = ''
    if ov and ov.get('paragraphs'):
        raw_t = ov['paragraphs'][0].get('ko') or ''
        # First sentence up to 130 chars
        m = re.match(r'^(.{1,130}?[.。])(?:\s|$)', raw_t)
        teaser = m.group(1) if m else (raw_t[:125] + ('…' if len(raw_t) > 125 else ''))
    href = R + sg['site_path']
    return (
        '<div class="song-research-callout">'
        '<div class="src-co-body">'
        '<div class="src-co-meta">곡 연구 아카이브 · 단락 <span class="num">%d</span>개 · 녹음 <span class="num">%d</span>종</div>'
        '%s'
        '</div>'
        '<a class="src-co-btn" href="%s">곡 상세 연구 보기 →</a>'
        '</div>'
        % (n_paras, n_recs, ('<p class="src-co-teaser">%s</p>' % M.mark_ja(esc(teaser))) if teaser else '', attr(href))
    )


def _work_type_short(cx, kind, wid):
    """작품 분류 짧은 표기 (예: 33rd Single, Digital Single 14, Studio Album 15, Best Album, Live Video)."""
    if kind == 'single' and wid in cx.singles:
        s = cx.singles[wid]
        if s.get('seqLabel'):
            return s['seqLabel']
        n = s['no']
        suf = {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10 if n % 100 not in (11, 12, 13) else 0, 'th')
        return '%d%s Single' % (n, suf)
    if kind == 'album' and wid in cx.works:
        w = cx.works[wid]
        if w['category'] == 'studio':
            return 'Studio Album %d' % w['seq']
        if w['category'] == 'live':
            return 'Live Album'
        return w.get('type') or w['category']
    if kind == 'video' and cx.live:
        v = next((x for x in cx.live.get('videos', []) if x['slug'] == wid), None)
        if v:
            sub_map = {st['id']: st.get('labelKo') or st.get('label') for st in cx.live.get('subtypes', [])}
            return sub_map.get(v.get('subtype'), '영상 작품')
    return '작품'


def _format_pos_list(positions):
    """['d1t01', 'd1t03'] -> 'Track 01 · 03' 또는 ['d2t07'] -> 'Disc 2 · Track 07'."""
    parsed = []
    seen = set()
    for p in positions:
        if not p:
            continue
        pm = re.match(r'^d(\d+)t(\d+)$', str(p))
        if pm:
            key = (int(pm.group(1)), int(pm.group(2)))
            if key not in seen:
                seen.add(key)
                parsed.append(key)
    if not parsed:
        return ''
    parsed.sort()
    discs = {d for d, _ in parsed}
    if len(discs) == 1 and next(iter(discs)) == 1:
        return 'Track ' + ' · '.join('%02d' % t for _, t in parsed)
    return ' · '.join('Disc %d Track %02d' % (d, t) for d, t in parsed)


def _pos_to_anchor(cx, kind, wid, pos_raw):
    """검증된 타겟 페이지 트랙 앵커 반환(존재가 보장될 때만)."""
    if not pos_raw:
        return ''
    pm = re.match(r'^d(\d+)t(\d+)$', str(pos_raw))
    if not pm:
        return ''
    dno, tno = int(pm.group(1)), int(pm.group(2))
    if kind == 'single' and wid in cx.singles:
        if any(t['no'] == tno for t in cx.singles[wid].get('tracks', [])):
            return 'track-%02d' % tno
        return ''
    if kind == 'album' and wid in cx.rel:
        discs = cx.rel[wid].get('discs', [])
        multi = len(discs) > 1
        if 1 <= dno <= len(discs) and any(t['no'] == tno for t in discs[dno - 1].get('tracks', [])):
            return ('d%d-track-%02d' % (dno, tno)) if multi else ('track-%02d' % tno)
    return ''


def resolve_song_primary_cover(cx, store, sg):
    """곡 상세 페이지의 대표 커버·색상 테마 공통 결정 로직 (Home과 역할 분리).

    우선순위 (최초 발매일 기준):
      1. 최초 발매 싱글 타이틀곡 또는 양A면 곡 → 해당 싱글 커버
      2. 싱글 커플링곡 → 최초 수록 싱글 커버
      3. 디지털 싱글 최초 공개곡 → 해당 디지털 싱글 커버
      4. 정규 앨범 최초 공개곡 → 해당 정규 앨범 커버
      5. 베스트·스페셜 앨범 최초 공개 신곡 → 해당 작품 커버
      6. 라이브 앨범 최초 공개곡 → 해당 작품 커버
    최초 발매 작품에 공식 커버가 없을 때만 검증된 수록 작품 커버로 대체하고 사유를 기록한다.
    """
    site_song_id = sg.get('site_id') or ''
    ss = cx.songs.get(site_song_id) or {}
    fr = sg.get('first_release') or {}
    fr_site_id = fr.get('site_id') or ''

    # Collect all audio release candidates from first_release, release_refs, and site_songs registry
    cands = {}

    def add_cand(kind, wid, track_no=None, role=None, disc_no=1, pos_raw=None):
        if not wid:
            return
        if kind == 'single' and wid in cx.singles:
            s = cx.singles[wid]
            if wid not in cands:
                is_dig = bool(s.get('digitalOnly'))
                # Inspect role from singles registry if not passed
                roles_here = [t.get('role') for t in s.get('tracks', [])
                              if (cx.by_single.get((wid, t['no'])) or {}).get('id') == site_song_id]
                if role:
                    roles_here.append(role)
                if is_dig:
                    tier, rule = 3, 'digital-single'
                elif any(r in ('title', 'double-a') for r in roles_here):
                    tier = 1
                    rule = 'single-double-a' if 'double-a' in roles_here else 'single-title'
                else:
                    tier, rule = 2, 'single-coupling'
                cands[wid] = {
                    'kind': 'single', 'site_id': wid, 'title': s['title'], 'date': s.get('date') or '9999',
                    'category': 'digital_single' if is_dig else 'single',
                    'type_label': _work_type_short(cx, 'single', wid),
                    'tier': tier, 'rule': rule,
                    'cover_hd': s.get('coverLarge') or s.get('cover'),
                    'cover_list': s.get('cover') or s.get('coverLarge'),
                    'page': '%s/singles/%s/index.html' % (cx.A.page_dir, wid),
                    'positions': [], 'anchors': [],
                }
            if pos_raw:
                cands[wid]['positions'].append(pos_raw)
                anc = _pos_to_anchor(cx, 'single', wid, pos_raw)
                if anc and anc not in cands[wid]['anchors']:
                    cands[wid]['anchors'].append(anc)
            elif track_no:
                pr = 'd1t%02d' % int(track_no)
                cands[wid]['positions'].append(pr)
                anc = _pos_to_anchor(cx, 'single', wid, pr)
                if anc and anc not in cands[wid]['anchors']:
                    cands[wid]['anchors'].append(anc)
        elif kind == 'album' and wid in cx.works:
            w = cx.works[wid]
            if wid not in cands:
                cat = w.get('category') or ''
                if cat == 'studio':
                    tier, rule = 4, 'studio-album'
                elif cat in ('special', 'compilation', 'other'):
                    tier, rule = 5, 'compilation-special'
                else:
                    tier, rule = 6, 'live-album'
                cands[wid] = {
                    'kind': 'album', 'site_id': wid, 'title': w['title'], 'date': w.get('date') or '9999',
                    'category': cat,
                    'type_label': _work_type_short(cx, 'album', wid),
                    'tier': tier, 'rule': rule,
                    'cover_hd': w.get('coverLarge') or w.get('cover'),
                    'cover_list': w.get('cover') or w.get('coverLarge'),
                    'page': w.get('page') or ('%s/albums/%s/index.html' % (cx.A.page_dir, wid)),
                    'positions': [], 'anchors': [],
                }
            if pos_raw:
                cands[wid]['positions'].append(pos_raw)
                anc = _pos_to_anchor(cx, 'album', wid, pos_raw)
                if anc and anc not in cands[wid]['anchors']:
                    cands[wid]['anchors'].append(anc)
            elif track_no:
                pr = 'd%dt%02d' % (int(disc_no or 1), int(track_no))
                cands[wid]['positions'].append(pr)
                anc = _pos_to_anchor(cx, 'album', wid, pr)
                if anc and anc not in cands[wid]['anchors']:
                    cands[wid]['anchors'].append(anc)

    if fr_site_id:
        add_cand('single' if fr_site_id in cx.singles else 'album', fr_site_id)
    for rr in sg.get('release_refs') or []:
        sid = rr.get('site_id')
        if sid:
            add_cand('single' if sid in cx.singles else 'album', sid, pos_raw=rr.get('position'))
    for x in ss.get('singles', []):
        add_cand('single', x.get('single'), track_no=x.get('track'), role=x.get('role'))
    for a in ss.get('appearances', []):
        add_cand('album', a.get('release'), track_no=a.get('no'), disc_no=a.get('disc') or 1)

    if not cands:
        # Defensive fallback (should not happen for any of the 277 songs)
        return {
            'origin': None, 'cover_work': None, 'theme_key': cx.A.theme_key('everything'),
            'is_fallback': False, 'fallback_reason': '', 'candidates': {},
        }

    # 1. Identify origin work: earliest release date, tie-broken by priority tier 1..6 (Rule 1 beats Rule 4 on simultaneous release)
    min_date = min(c['date'] for c in cands.values())
    earliest = [c for c in cands.values() if c['date'] == min_date]
    earliest.sort(key=lambda c: (c['tier'], 0 if c['site_id'] == fr_site_id else 1, c['site_id']))
    origin = earliest[0]

    # 2. Select primary cover work: origin if it has a verified cover, otherwise earliest verified cover fallback
    is_fallback = False
    fallback_reason = ''
    if origin.get('cover_hd'):
        cover_work = origin
    else:
        with_cov = [c for c in cands.values() if c.get('cover_hd')]
        if with_cov:
            with_cov.sort(key=lambda c: (0 if c['category'] in ('studio', 'single', 'digital_single') else 1, c['date'], c['tier'], c['site_id']))
            cover_work = with_cov[0]
            is_fallback = True
            fallback_reason = '최초 발매 작품(%s · %s)의 공식 커버 미제공으로 수록 작품 『%s』 커버로 대체' % (
                origin['type_label'], origin['date'].replace('-', '.'), cover_work['title']
            )
        else:
            cover_work = origin

    theme_key = cx.A.theme_key(cover_work['site_id'])
    return {
        'origin': origin,
        'cover_work': cover_work,
        'theme_key': theme_key,
        'is_fallback': is_fallback,
        'fallback_reason': fallback_reason,
        'candidates': cands,
    }


def render_included_works_section(cx, store, sg, primary, R):
    """곡 상세 페이지의 보조 수록 작품 커버 갤러리(#included-works).
    - 동일 작품 중복 카드 제거(작품 단위 1장)
    - 대표 수록 작품 우선 표시(최대 6장), 초과분은 접기(<details class="iw-more">)
    - 실제 커버가 없는 외부 작품의 임의 이미지 생성 금지
    """
    origin = primary.get('origin')
    cover_work = primary.get('cover_work')
    origin_id = origin['site_id'] if origin else ''
    cover_id = cover_work['site_id'] if cover_work else ''
    origin_date = origin['date'] if origin else ''
    cands = primary.get('candidates') or {}
    site_song_id = sg.get('site_id') or ''

    # Build deduplicated audio release cards
    audio_cards = []
    for wid, c in cands.items():
        is_orig = (wid == origin_id)
        is_cov = (wid == cover_id)
        cat = c['category']
        # Determine clear relationship badge
        rel_badges = []
        if is_orig:
            rel_badges.append(('최초 발매', 'primary'))
        if is_cov and primary.get('is_fallback'):
            rel_badges.append(('대체 커버', 'primary'))
        elif is_cov and not is_orig:
            rel_badges.append(('대표 커버', 'primary'))

        if cat == 'studio':
            if not is_orig:
                rel_badges.append(('정규 앨범 수록', 'std'))
            else:
                rel_badges.append(('정규 앨범', 'std'))
        elif cat == 'single':
            if is_orig:
                rel_badges.append(('양A면' if c['rule'] == 'single-double-a' else ('커플링' if c['rule'] == 'single-coupling' else '타이틀곡'), 'std'))
            else:
                # Cut single or later single B-side/live
                s_obj = cx.singles.get(wid) or {}
                s_roles = [t.get('role') for t in s_obj.get('tracks', [])
                           if (cx.by_single.get((wid, t['no'])) or {}).get('id') == site_song_id]
                rel_badges.append(('싱글 컷' if any(r in ('title', 'double-a') for r in s_roles) else '싱글 수록', 'std'))
        elif cat == 'digital_single':
            rel_badges.append(('디지털 싱글', 'std'))
        elif cat == 'live':
            rel_badges.append(('라이브 앨범', 'muted'))
        elif cat == 'compilation':
            rel_badges.append(('커플링 모음' if wid == 'b-side' else '베스트 수록', 'muted'))
        else:
            rel_badges.append(('수록 음반', 'muted'))

        # Editorial priority sort: origin -> fallback cover -> studio -> other singles -> compilation/special/live chronologically
        if is_orig:
            sort_group = 0
        elif is_cov:
            sort_group = 1
        elif cat == 'studio':
            sort_group = 2
        elif cat in ('single', 'digital_single'):
            sort_group = 3
        elif cat == 'compilation' and wid == 'b-side':
            sort_group = 4
        elif cat == 'compilation':
            sort_group = 5
        else:
            sort_group = 6

        anc = c['anchors'][0] if len(c['anchors']) == 1 else ''
        href = R + c['page'] + (('#' + anc) if anc else '')
        pos_txt = _format_pos_list(c['positions'])
        audio_cards.append({
            'sort_key': (sort_group, c['date'], wid),
            'kind': c['kind'],
            'site_id': wid,
            'is_primary_cover': is_cov,
            'title': c['title'],
            'date': c['date'],
            'type_label': c['type_label'],
            'pos_txt': pos_txt,
            'badges': rel_badges,
            'cover_url': cx.A.cover_url(R, c['cover_list']) if c.get('cover_list') else None,
            'href': href,
        })

    # Collect deduplicated verified video works (only existing site video pages with verified covers!)
    video_cards = []
    seen_vids = set()
    vids_by_slug = {v['slug']: v for v in (cx.live.get('videos', []) if cx.live else [])}
    candidate_vslugs = []
    for ex in sg.get('external_refs') or []:
        exid = ex.get('external_id') if isinstance(ex, dict) else str(ex)
        ew = store.external_works.get(exid) or {}
        if ew.get('site_kind') == 'video' and ew.get('site_id') in vids_by_slug:
            candidate_vslugs.append(ew['site_id'])
    for lv_ent in (cx.live_idx.get(site_song_id) or []):
        vslug = lv_ent.get('video') if isinstance(lv_ent, dict) else None
        if vslug and vslug in vids_by_slug:
            candidate_vslugs.append(vslug)
    for vslug in candidate_vslugs:
        if vslug in seen_vids:
            continue
        seen_vids.add(vslug)
        v = vids_by_slug[vslug]
        cov = v.get('cover') or v.get('coverLarge')
        if not cov:
            continue  # Never fabricate cover for imageless external/video works
        vdate = v.get('date') or v.get('sortDate') or '9999'
        video_cards.append({
            'sort_key': (10, vdate, vslug),
            'kind': 'video',
            'site_id': vslug,
            'is_primary_cover': False,
            'title': v['title'],
            'date': vdate,
            'type_label': _work_type_short(cx, 'video', vslug),
            'pos_txt': '',
            'badges': [('영상 수록', 'muted')],
            'cover_url': cx.A.cover_url(R, cov),
            'href': '%s%s/videos/%s/index.html' % (R, cx.A.page_dir, vslug),
        })

    audio_cards.sort(key=lambda x: x['sort_key'])
    video_cards.sort(key=lambda x: x['sort_key'])
    all_cards = audio_cards + video_cards
    if not all_cards:
        return ''

    def card_html(c):
        if c['cover_url']:
            cov = '<div class="iw-cover"><img src="%s" alt="%s 커버" width="240" height="240" loading="lazy" decoding="async"></div>' % (
                attr(c['cover_url']), attr(c['title']))
        else:
            cov = '<div class="iw-cover iw-cover--empty" aria-hidden="true"><span>공식 커버 없음</span></div>'
        bdgs = ''.join('<span class="iw-badge iw-badge--%s">%s</span>' % (st, esc(lb)) for lb, st in c['badges'])
        meta_bits = [c['date'].replace('-', '.') if c['date'] != '9999' else '', c['type_label'], c['pos_txt']]
        meta = ' · '.join(esc(x) for x in meta_bits if x)
        cls = 'iw-card iw-card--primary' if c['is_primary_cover'] else 'iw-card'
        return (
            '<a class="%s" href="%s" data-album="%s">'
            '%s'
            '<div class="iw-body">'
            '<div class="iw-badges">%s</div>'
            '<h3 class="iw-title" lang="ja">%s</h3>'
            '<div class="iw-meta">%s</div>'
            '</div></a>'
            % (cls, attr(c['href']), attr(cx.A.theme_key(c['site_id'])), cov, bdgs, esc(c['title']), meta)
        )

    # Show up to 6 representative cards first (audio releases first), fold the rest cleanly
    PRIMARY_LIMIT = 6
    primary_list = all_cards[:PRIMARY_LIMIT]
    rest_list = all_cards[PRIMARY_LIMIT:]
    more_html = ''
    if rest_list:
        rest_audio = sum(1 for x in rest_list if x['kind'] != 'video')
        rest_video = sum(1 for x in rest_list if x['kind'] == 'video')
        parts_lbl = []
        if rest_audio:
            parts_lbl.append('음반·싱글 %d' % rest_audio)
        if rest_video:
            parts_lbl.append('영상 작품 %d' % rest_video)
        more_html = (
            '<details class="iw-more">'
            '<summary><span>나머지 수록 작품 %d종 더 보기</span><small class="muted">%s</small></summary>'
            '<div class="iw-grid iw-grid--more">%s</div>'
            '</details>'
            % (len(rest_list), ' · '.join(parts_lbl), ''.join(card_html(c) for c in rest_list))
        )

    n_audio, n_video = len(audio_cards), len(video_cards)
    meta_cnt = '음반·싱글 %d종%s' % (n_audio, (' · 영상 %d종' % n_video) if n_video else '')
    return (
        '<section class="section wrap included-works" id="included-works" aria-labelledby="h-included-works">'
        '<div class="section-head"><h2 id="h-included-works">수록 작품</h2><span class="meta">%s</span></div>'
        '<div class="iw-grid">%s</div>'
        '%s'
        '</section>'
        % (meta_cnt, ''.join(card_html(c) for c in primary_list), more_html)
    )


def render_song_page(cx, store, slug, prev_m, next_m, out_root):
    """전용 곡 연구 페이지(<artist>/songs/<slug>/index.html) 렌더링 — Refined Archive 레이아웃."""
    sg = store.get_song_by_slug(slug)
    if not sg:
        return None
    R = '../../../'
    A = cx.A
    rsrc = ResSources(store.sources)

    # 1. Resolve Primary Cover & Color Theme using common first-release policy (separate from Home!)
    primary = resolve_song_primary_cover(cx, store, sg)
    origin = primary.get('origin')
    cover_work = primary.get('cover_work')
    theme_key = primary.get('theme_key') or A.theme_key('everything')
    hero_cover = A.cover_url(R, cover_work['cover_hd']) if (cover_work and cover_work.get('cover_hd')) else None
    hero_work_title = cover_work['title'] if cover_work else ''
    hero_work_anc = (cover_work['anchors'][0] if (cover_work and len(cover_work.get('anchors') or []) == 1) else '')
    hero_work_href = (R + cover_work['page'] + (('#' + hero_work_anc) if hero_work_anc else '')) if cover_work else None

    # Preserve existing Home relationship separately (unchanged URL & track anchor)
    home = sg.get('site_home') or {}
    home_type = home.get('type')
    home_id = home.get('release') or home.get('single') or ''
    home_anchor = home.get('anchor') or ''
    home_title = ''
    home_href = None
    if home_type == 'single' and home_id in cx.singles:
        home_title = cx.singles[home_id]['title']
        home_href = '%s%s/singles/%s/index.html%s' % (R, A.page_dir, home_id, ('#' + home_anchor) if home_anchor else '')
    elif home_id in cx.works:
        home_title = cx.works[home_id]['title']
        home_href = '%s%s%s' % (R, cx.works[home_id]['page'], ('#' + home_anchor) if home_anchor else '')

    # Hero metadata table
    title = sg.get('site_title') or sg.get('title_ja') or slug
    fr = sg.get('first_release') or {}
    fr_href = (R + fr['site_path']) if fr.get('site_path') else None
    fr_title = (store.rel_by_incoming.get(fr.get('release_id', '')) or {}).get('title_ja') or fr.get('release_id', '')
    info_rows = []
    if sg.get('reading_ja'):
        info_rows.append(('읽기', '<span lang="ja">%s</span>' % esc(sg['reading_ja'])))
    if sg.get('title_ko') and sg.get('title_ko_status') == 'unofficial_gloss':
        info_rows.append(('한국어 뜻풀이', '%s <small class="muted">(비공식 뜻풀이 · 공식 제목 아님)</small>' % esc(sg['title_ko']), '곡명'))
    elif sg.get('title_ko') and sg.get('title_ko') != title:
        info_rows.append(('한국어 표기', esc(sg['title_ko']), '곡명'))
    if fr.get('date'):
        fr_cell = '<span class="num">%s</span>' % esc(fr['date'].replace('-', '.'))
        if fr_title:
            fr_is_sgl = fr.get('site_path', '').find('/singles/') != -1
            fr_disp = ('「%s」' % esc(fr_title)) if fr_is_sgl else ('『%s』' % esc(fr_title))
            fr_lbl = (' <small class="muted">(%s)</small>' % esc(origin['type_label'])) if origin else ''
            fr_cell += ' · ' + (('<a href="%s" lang="ja">%s</a>' % (attr(fr_href), fr_disp)) if fr_href else ('<span lang="ja">%s</span>' % fr_disp)) + fr_lbl
        info_rows.append(('최초 발매', fr_cell))
    if home_title and home_href:
        home_is_sgl = (home_type == 'single')
        home_disp = ('「%s」' % esc(home_title)) if home_is_sgl else ('『%s』' % esc(home_title))
        info_rows.append(('대표 수록 (Home)', '<a href="%s" lang="ja">%s</a> <small class="muted">(%s)</small>' % (attr(home_href), home_disp, esc(home_anchor))))
    if primary.get('is_fallback') and primary.get('fallback_reason'):
        info_rows.append(('대표 커버 안내', '<span class="muted">%s</span>' % esc(primary['fallback_reason'])))
    # Brief credits summary (lyrics/music/arrangement)
    cr_bits = []
    for c in (sg.get('credits') or [])[:4]:
        rk = c.get('role_ko') or c.get('role_ja') or ''
        ns = ', '.join('<span lang="ja">%s</span>' % esc(x) for x in (c.get('names') or []))
        if rk and ns:
            cr_bits.append('%s %s' % (esc(rk), ns))
    if cr_bits:
        info_rows.append(('주요 크레디트', ' · '.join(cr_bits)))
    n_recs = len(sg.get('recording_ids') or [])
    n_refs = len(sg.get('release_refs') or []) + len(sg.get('external_refs') or [])
    info_rows.append(('녹음 · 수록 기록', '녹음 <span class="num">%d</span>종 · 수록 <span class="num">%d</span>건' % (n_recs, n_refs)))

    # Included Works cover gallery (below Hero, before Research Dossier)
    included_works_html = render_included_works_section(cx, store, sg, primary, R)

    # Public Lyrics Card (5-tuple publish-policy allowlist)
    lyrics_sec_html = ''
    m_entry = store.song_by_slug.get(slug) or {}
    site_sg = cx.songs.get(m_entry.get('site_id')) if m_entry.get('site_id') else cx.song(title)
    if site_sg:
        def _resolve_song_lyr(sl, anc, wt):
            if not (sl and anc):
                return None
            rec = cx.lyrics(sl).get(anc)
            cur_sl, cur_anc, cur_wt = sl, anc, wt
            if rec and rec.get('status') == 'ref' and isinstance(rec.get('ref'), dict):
                cur_sl, cur_anc = rec['ref'].get('file', ''), rec['ref'].get('track', '')
                cur_wt = 'single' if cur_sl in cx.singles else ('video' if (cx.live and any(v['slug'] == cur_sl for v in cx.live.get('videos', []))) else 'album')
                rec = cx.lyrics(cur_sl).get(cur_anc)
            if rec and rec.get('status') == 'lyrics' and rec.get('stanzas'):
                return (cur_wt, cur_sl, cur_anc, rec)
            return None

        resolved_lyr = None
        sh = site_sg.get('home') or {}
        if sh:
            ht = sh.get('type')
            hsl = sh.get('release') if ht == 'release' else (sh.get('single') if ht == 'single' else sh.get('video'))
            hwt = 'album' if ht == 'release' else (ht or 'album')
            resolved_lyr = _resolve_song_lyr(hsl, sh.get('anchor'), hwt)
        if not resolved_lyr:
            for app in site_sg.get('appearances', []):
                resolved_lyr = _resolve_song_lyr(app.get('release'), app.get('anchor'), 'album')
                if resolved_lyr:
                    break
        if not resolved_lyr:
            for sx in site_sg.get('singles', []):
                resolved_lyr = _resolve_song_lyr(sx.get('single'), 'track-%02d' % sx['track'], 'single')
                if resolved_lyr:
                    break
        if resolved_lyr:
            l_wt, l_sl, l_anc, l_rec = resolved_lyr
            if LR.is_lyrics_allowed(A.id, l_wt, l_sl, l_anc):
                sref = '%s:%s:%s:%s' % (A.id, l_wt, l_sl, l_anc)
                l_card = LR.card('song-lyrics', title, l_rec['stanzas'], edition=l_rec.get('edition', ''), source_ref=sref)
                lyrics_sec_html = (
                    '<section class="section wrap" id="song-lyrics" aria-labelledby="h-song-lyrics">'
                    '<div class="section-head"><h2 id="h-song-lyrics">가사</h2></div>'
                    '%s</section>\n' % l_card
                )

    # Narrative sections in canonical order
    secs = sorted(
        sg.get('sections') or [],
        key=lambda s: SONG_SECTION_ORDER.get(s['section_id'].split('.')[-1], 99)
    )
    sec_blocks = []
    toc_chips = []
    n_paras = 0
    for sec in secs:
        sk = sec['section_id'].split('.')[-1]
        lko, lja = SONG_SECTION_LABELS.get(sk, (sec.get('heading_ko') or sk, sec.get('heading_ja') or sk))
        paras = sec.get('paragraphs') or []
        if not paras:
            continue
        n_paras += len(paras)
        p_html = ''.join(_render_paragraph(store, p, rsrc, R) for p in paras)
        is_open = ' open' if sk == 'overview' else ''
        sec_blocks.append(
            '<details class="res-sec" id="%s" data-res-section="%s"%s>'
            '<summary><span class="res-sec-title">%s</span><span class="res-sec-cnt num">%d</span></summary>'
            '<div class="res-sec-body prose">%s</div>'
            '</details>'
            % (attr(sec['section_id']), attr(sk), is_open, biling(lko, lja), len(paras), p_html)
        )
        toc_chips.append((sec['section_id'], lko, lja))

    # Structured panels: Credits, Tie-ups/Videos, Recordings, Release/External appearances, Related, Sources
    cr_h, cr_t = _render_credits_details(sg.get('credits'), rsrc, 'res-credits')
    if cr_h:
        sec_blocks.append(cr_h); toc_chips.append(cr_t)
    tv_h, tv_t = _render_tieups_videos_details(store, sg.get('tieups'), sg.get('videos'), rsrc, R, 'res-tieups')
    if tv_h:
        sec_blocks.append(tv_h); toc_chips.append(tv_t)

    # Recordings table (from recordings.json)
    rec_objs = [store.recordings[rid] for rid in (sg.get('recording_ids') or []) if rid in store.recordings]
    if rec_objs:
        rrows = []
        for ro in rec_objs:
            rt_ko, rt_ja = REC_TYPE_LABEL.get(ro.get('recording_type', ''), (ro.get('recording_type', ''), ro.get('recording_type', '')))
            vlab = esc(ro.get('version_label') or '기본 스튜디오 녹음') if ro.get('recording_type') == 'studio' and not ro.get('version_label') else esc(ro.get('version_label') or '—')
            rel_links = []
            for rrid in ro.get('related_release_ids') or []:
                t_, h_, _ = store.entity_link(R, rrid, is_external=False)
                rel_links.append(('<a href="%s" lang="ja">「%s」</a>' % (attr(h_), esc(t_))) if h_ else ('<span lang="ja">「%s」</span>' % esc(t_)))
            for exid in ro.get('related_external_ids') or []:
                t_, h_, _ = store.entity_link(R, exid, is_external=True)
                rel_links.append(('<a href="%s" lang="ja">「%s」</a>' % (attr(h_), esc(t_))) if h_ else ('<span lang="ja">「%s」</span>' % esc(t_)))
            cites = rsrc.cites_html(ro.get('source_ids'))
            rrows.append(
                '<tr><th scope="row" data-l="유형"><span class="res-badge res-badge--rec">%s</span></th>'
                '<td data-l="버전·공연"><span lang="ja">%s</span></td>'
                '<td data-l="길이" class="num">%s</td>'
                '<td data-l="수록 작품">%s%s</td></tr>'
                % (biling(rt_ko, rt_ja), vlab, esc(fmt_dur(ro.get('duration_sec'))), ', '.join(rel_links) or '—', cites)
            )
        sec_blocks.append(
            '<details class="res-sec" id="res-recordings">'
            '<summary><span class="res-sec-title">%s</span><span class="res-sec-cnt num">%d</span></summary>'
            '<div class="res-sec-body"><div class="table-wrap"><table class="data-table stack res-table">'
            '<thead><tr><th scope="col">%s</th><th scope="col">%s</th><th scope="col">%s</th><th scope="col">%s</th></tr></thead>'
            '<tbody>%s</tbody></table></div></div></details>'
            % (biling('녹음 및 버전 목록', '録音・バージョン一覧'), len(rrows),
               biling('유형', '種別'), biling('버전·공연', '版・公演'), biling('시간', '時間'), biling('수록 작품', '収録作品'), ''.join(rrows))
        )
        toc_chips.append(('res-recordings', '녹음·버전', '録音・版'))

    # Release appearances + External refs
    app_rows = []
    for rr in sg.get('release_refs') or []:
        t_, h_, _ = store.entity_link(R, rr.get('release_id', ''), is_external=False)
        rm = store.rel_by_incoming.get(rr.get('release_id', '')) or {}
        dt = esc((rm.get('release_date') or '').replace('-', '.'))
        pos_raw = rr.get('position') or ''
        pm = re.match(r'^d(\d+)t(\d+)$', pos_raw)
        if pm:
            dno, tno = int(pm.group(1)), int(pm.group(2))
            pos = ('Disc %d · Track %02d' % (dno, tno)) if dno > 1 else ('Track %02d' % tno)
        elif rr.get('order'):
            dno = rr.get('disc') or 1
            pos = ('Disc %d · Track %02d' % (dno, rr['order'])) if dno > 1 else ('Track %02d' % rr['order'])
        else:
            pos = pos_raw or '—'
        if rr.get('edition_scope'):
            pos += ' (%s)' % rr['edition_scope']
        rec_tag = ''
        ro = store.recordings.get(rr.get('recording_id') or '')
        if ro:
            rt_ko, rt_ja = REC_TYPE_LABEL.get(ro.get('recording_type', ''), (ro.get('recording_type', ''), ro.get('recording_type', '')))
            vlab = (' · ' + esc(ro['version_label'])) if ro.get('version_label') else ''
            rec_tag = ' <span class="res-badge res-badge--rec">%s%s</span>' % (biling(rt_ko, rt_ja), vlab)
        cites = rsrc.cites_html(rr.get('source_ids'))
        t_cell = ('<a href="%s" lang="ja"><b>「%s」</b></a>' % (attr(h_), esc(t_))) if h_ else ('<span lang="ja">「%s」</span>' % esc(t_))
        app_rows.append('<tr><td class="num" data-l="발매일">%s</td><td data-l="대표 수록">%s</td><td data-l="수록 위치">%s%s%s</td></tr>' % (dt or '—', t_cell, esc(pos), rec_tag, cites))
    for ex in sg.get('external_refs') or []:
        exid = ex.get('external_id') if isinstance(ex, dict) else str(ex)
        t_, h_, cl = store.entity_link(R, exid, is_external=True)
        ew = store.external_works.get(exid) or {}
        dt = esc(((ex.get('date') if isinstance(ex, dict) else None) or ew.get('release_date') or '').replace('-', '.'))
        note = esc(ex.get('note_ko') or ex.get('note_ja') or cl[0]) if isinstance(ex, dict) else esc(cl[0])
        cites = rsrc.cites_html(ex.get('source_ids')) if isinstance(ex, dict) else ''
        t_cell = ('<a href="%s" lang="ja"><b>%s</b></a>' % (attr(h_), esc(t_))) if h_ else ('<span lang="ja">%s</span>' % esc(t_))
        app_rows.append('<tr><td class="num" data-l="발매일">%s</td><td data-l="작품">%s</td><td data-l="구분">%s%s</td></tr>' % (dt or '—', t_cell, note, cites))
    if app_rows:
        sec_blocks.append(
            '<details class="res-sec" id="res-appearances">'
            '<summary><span class="res-sec-title">%s</span><span class="res-sec-cnt num">%d</span></summary>'
            '<div class="res-sec-body"><div class="table-wrap"><table class="data-table stack res-table">'
            '<thead><tr><th scope="col">%s</th><th scope="col">%s</th><th scope="col">%s</th></tr></thead>'
            '<tbody>%s</tbody></table></div></div></details>'
            % (biling('수록 음반 · 영상 작품', '収録作品・映像一覧'), len(app_rows),
               biling('발매일', '発売日'), biling('작품', '作品'), biling('위치·구분', '位置・区分'), ''.join(app_rows))
        )
        toc_chips.append(('res-appearances', '수록 목록표', '収録一覧'))

    rel_h, rel_t = _render_related_details(store, sg['song_id'], rsrc, R, 'res-related-links')
    if rel_h:
        sec_blocks.append(rel_h); toc_chips.append(rel_t)

    src_html = rsrc.section_html(open_default=False)
    if src_html:
        toc_chips.append(('research-sources', '연구 출처', '出典'))

    stats_ko = '검증 연구 단락 %d개 · 녹음 %d종 · 출처 %d건' % (n_paras, len(rec_objs), len(rsrc.order))
    stats_ja = '確認済み研究段落 %d件・録音 %d種・出典 %d件' % (n_paras, len(rec_objs), len(rsrc.order))
    bar = _render_controls_bar('곡 연구', '楽曲研究', stats_ko, stats_ja, toc_chips)

    # Assemble page shell matching SPHILATZ Refined Archive detail pages
    info_html = ''.join(
        '<tr><th scope="row">%s</th><td%s>%s</td></tr>' % (
            esc(row[0]), (' data-l="%s"' % attr(row[2])) if len(row) > 2 else '', row[1]
        )
        for row in info_rows
    )
    if hero_cover:
        cov_alt = '%s — %s 커버' % (title, hero_work_title) if hero_work_title else ('%s 대표 커버' % title)
        cov_img = '<img src="%s" alt="%s" width="800" height="800" fetchpriority="high">' % (attr(hero_cover), attr(cov_alt))
        cov_inner = ('<a href="%s" class="cover cover--hero is-contain" style="display:block">%s</a>' % (attr(hero_work_href), cov_img)) if hero_work_href else ('<div class="cover cover--hero is-contain">%s</div>' % cov_img)
    else:
        cov_inner = '<div class="cover cover--hero is-empty" role="img" aria-label="%s"><span lang="ja">%s<small>Song Archive</small></span></div>' % (attr(title), esc(title))
    if hero_work_title and hero_work_href and cover_work:
        hw_disp = ('「%s」' % esc(hero_work_title)) if cover_work.get('kind') == 'single' else ('『%s』' % esc(hero_work_title))
        cap_prefix = '대체 커버' if primary.get('is_fallback') else '최초 발매 커버'
        cov_cap = '<figcaption>%s: <a href="%s" lang="ja">%s</a> <small class="muted">(%s · %s)</small></figcaption>' % (
            cap_prefix, attr(hero_work_href), hw_disp, esc(cover_work.get('type_label') or ''), esc((cover_work.get('date') or '').replace('-', '.'))
        )
    else:
        cov_cap = ''

    breadcrumb = (
        '<nav class="breadcrumb" aria-label="현재 위치">'
        '<a href="%sindex.html">홈</a><span class="sep">/</span>'
        '<a href="%s%s"%s>%s</a><span class="sep">/</span>'
        '<a href="../index.html">Songs</a><span class="sep">/</span>'
        '<span aria-current="page" lang="ja">「%s」</span></nav>'
        % (R, R, A.href, A.lang_attr(), esc(A.name), esc(title))
    )
    toc_prefix = '<a href="#included-works">수록 작품</a>' if included_works_html else ''
    if lyrics_sec_html:
        toc_prefix += '<a href="#song-lyrics">가사</a>'
    toc_html = toc_prefix + ''.join('<a href="#%s">%s</a>' % (attr(cid), esc(lko)) for cid, lko, _ in toc_chips)

    prev_html = ('<a class="prev" href="../%s/index.html"><span><small>← 이전 곡 · %s</small><b lang="ja">%s</b></span></a>' % (
        attr(prev_m['song_slug']), esc((prev_m.get('first_date') or '')[:4]), esc(prev_m['site_title']))) if prev_m else '<span class="end">첫 번째 곡</span>'
    next_html = ('<a class="next" href="../%s/index.html"><span><small>다음 곡 → · %s</small><b lang="ja">%s</b></span></a>' % (
        attr(next_m['song_slug']), esc((next_m.get('first_date') or '')[:4]), esc(next_m['site_title']))) if next_m else '<span class="end">마지막 곡</span>'

    desc = '%s — %s 곡 연구 아카이브. 제작 배경, 음악적 특징, 타이업, 녹음·버전, 공연 기록과 출처.' % (title, A.label_ko())
    ko_sub = '곡 연구 아카이브 · %s' % ((fr.get('date') or '')[:4] or 'Song')

    page = (
        '<!DOCTYPE html>\n'
        '<html lang="ko" data-root="{R}" data-album="{tkey}" data-page-type="song-detail"{art}>\n'
        '<head>\n{HEAD}\n'
        '<title>{t} | Songs | {an} | SPHILATZ MUSIC ARCHIVE</title>\n'
        '<meta name="description" content="{desc}">\n'
        '<meta property="og:type" content="music.song"><meta property="og:title" content="{t} — {an}">\n'
        '<meta property="og:description" content="{desc}">\n'
        '</head>\n'
        '<body class="is-album-page is-song-page">\n'
        '{header}\n{subnav}\n'
        '<main id="main">\n'
        '<section class="album-hero album-hero--song" aria-labelledby="song-title"><div class="wrap">\n'
        '<figure class="cover-stack" style="margin:0">{cov}{cov_cap}</figure>\n'
        '<div>\n{bc}\n'
        '<p class="eyebrow"><a href="{R}{ahref}"{alang}>{an}</a> · <a href="../index.html">Songs</a></p>\n'
        '<h1 id="song-title" lang="ja">{t}</h1>\n'
        '<p class="ko">{ko_sub}</p>\n'
        '<table class="info-table"><caption class="sr-only">곡 기본 정보</caption>{info}</table>\n'
        '</div>\n</div></section>\n'
        '<nav class="toc" aria-label="곡 연구 목차"><div class="wrap">{toc}</div></nav>\n'
        '{included_works}\n'
        '{lyrics_sec}'
        '<section class="section wrap research-dossier" id="research" data-research-lang="ko" aria-labelledby="h-research">\n'
        '<div class="section-head"><h2 id="h-research">{h2}</h2><span class="meta num">{np}개 단락 · {ns} 출처</span></div>\n'
        '{bar}<div class="res-stack">{secs}</div>\n'
        '</section>\n'
        '{sources_sec}'
        '<nav class="wrap pager" data-pager="song-{slug}" aria-label="이전·다음 곡">{prev}{nxt}</nav>\n'
        '</main>\n{footer}\n</body>\n</html>\n'
    ).format(
        R=R, tkey=attr(theme_key), art=A.html_attr(), HEAD=M.head_for(R, A),
        t=esc(title), an=esc(A.name), ahref=A.href, alang=A.lang_attr(), desc=attr(desc),
        header=M.header(R, A.id, 'songs'), subnav=M.artist_subnav(R, A, 'songs'),
        cov=cov_inner, cov_cap=cov_cap, bc=breadcrumb, ko_sub=esc(ko_sub), info=info_html,
        toc=toc_html, included_works=included_works_html, lyrics_sec=lyrics_sec_html,
        h2=biling('곡 연구 아카이브', '楽曲研究アーカイブ'), np=n_paras, ns=len(rsrc.order),
        bar=bar, secs=''.join(sec_blocks),
        sources_sec=('<section class="section wrap research-dossier research-dossier--sources" id="sources" data-research-lang="ko" aria-labelledby="h-sources"><div class="section-head"><h2 id="h-sources">%s</h2><span class="meta num">%d건</span></div>%s</section>\n' % (biling('참고 출처', '出典一覧'), len(rsrc.order), src_html)) if src_html else '',
        slug=attr(slug), prev=prev_html, nxt=next_html,
        footer=M.footer_html(R),
    )

    out = pathlib.Path(out_root) / A.page_dir / 'songs' / slug / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding='utf-8', newline='\n')
    return {
        'slug': slug, 'paragraphs': n_paras, 'sources': len(rsrc.order), 'recordings': len(rec_objs),
        'cover_work': cover_work['site_id'] if cover_work else None,
        'origin_work': origin['site_id'] if origin else None,
        'is_fallback': primary.get('is_fallback', False),
    }


def render_all_songs(cx, out_root):
    """아티스트의 모든 연구 곡 페이지(예: Mr.Children 277곡) 일괄 생성."""
    store = ResearchStore(cx.A.id)
    if not store.enabled:
        return []
    # Sort songs chronologically by first_release date then title for clean prev/next pager
    entries = []
    for m in store.mapping.get('songs', []):
        sg = store.get_song_by_slug(m['song_slug'])
        fd = (sg.get('first_release') or {}).get('date') or '9999'
        entries.append(dict(m, first_date=fd))
    entries.sort(key=lambda x: (x['first_date'], x['site_title']))
    out = []
    for i, m in enumerate(entries):
        prev_m = entries[i - 1] if i > 0 else None
        next_m = entries[i + 1] if i + 1 < len(entries) else None
        r = render_song_page(cx, store, m['song_slug'], prev_m, next_m, out_root)
        if r:
            out.append(r)
    return out
