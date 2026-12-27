#!/usr/bin/env python3
"""아티스트 프로필 (v2.0 · STEP AG-04) — 다중 아티스트 공통 경로·이름공간·선택적 모듈 규칙을 한 곳에 모은다.

기준 데이터: data/artists.json (schemaVersion 2.0.0; 1.0.0 하위 호환)
- publishStatus == "published" (또는 1.0 status == "active") 인 아티스트만 공개 사이트에 생성한다.
- entityType == "solo" 이면 members 모듈은 자동으로 not_applicable 처리한다.
- 선택적 모듈 4단계 활성화 규칙(AG-02 §6.2):
    1) artist.is_published
    2) module.mode not in ("disabled", "not_applicable")
    3) module.publishReady == True
    4) has_publishable_data(module) == True
"""
import html, json, pathlib

HERE = pathlib.Path(__file__).resolve().parent.parent
REG_PATH = HERE / 'data/artists.json'
LEGACY = 'legacy-v6'
DEFAULT_ARTIST = 'spitz'
MODULE_ORDER = ('overview', 'biography', 'discography', 'songs', 'members', 'live', 'library', 'timeline', 'references')


def registry():
    return json.loads(REG_PATH.read_text(encoding='utf-8'))


class Artist:
    def __init__(self, entry):
        self.entry = entry
        self.id = entry['id']
        s = entry.get('site') or {}
        self.site = s
        self.layout = s.get('layout', 'standard')
        self.legacy = self.layout == LEGACY
        self.name = entry['name']
        self.name_en = entry.get('nameEn') or ''
        self.name_ko = entry.get('nameKo') or ''
        self.name_lang = s.get('nameLang', '')
        self.status = entry.get('status')
        self.entity_type = entry.get('entityType') or 'band'
        self.activity_status = entry.get('activityStatus') or ('active' if self.status == 'active' else 'unknown')
        self.publish_status = entry.get('publishStatus') or ('published' if self.status == 'active' else (self.status or 'planned'))
        self.visible = bool(entry.get('visible', self.publish_status == 'published'))
        self.href = entry.get('href') or ('%s/index.html' % self.id)
        self.discography_href = '%s/discography/index.html' % self.id
        self.formed = entry.get('formed') or ''
        self.major_debut = entry.get('majorDebut') or ''
        self.label = entry.get('label') or ''
        self.summary = entry.get('summary') or ''
        self.photo = entry.get('photo') or ''
        self.photo_position = entry.get('photoPosition') or 'center 25%'
        self.theme = entry.get('theme') or {'accent': '#3E3A46', 'soft': '#ECEAF0'}
        self._modules = entry.get('modules') or {}

    @property
    def is_published(self):
        return self.publish_status == 'published'

    # ---- 경로 ------------------------------------------------------------
    @property
    def page_dir(self):
        return self.id

    def cover_url(self, R, file):
        return '%sassets/covers/%s/%s' % (R, self.id, file)

    @property
    def cover_dir(self):
        return HERE / 'assets/covers' / self.id

    @property
    def cover_originals(self):
        return HERE / '_private/cover_originals' if self.legacy else HERE / '_private/cover_originals' / self.id

    def content_path(self, slug):
        return (HERE / 'data/content' / (slug + '.json')) if self.legacy else (HERE / 'data/content' / self.id / (slug + '.json'))

    @property
    def content_dir(self):
        return HERE / 'data/content' if self.legacy else HERE / 'data/content' / self.id

    @property
    def series_dir(self):
        return HERE / 'data/series' if self.legacy else HERE / 'data/series' / self.id

    def data(self, kind):
        """kind: discography · singles · songs · overrides · credits · credit-sources · videos · live · covers ·
        releases(dir) · lyrics(dir) · members · persons(dir) · biography · sources · research(dir) · timeline · media"""
        a = self.id
        return {
            'discography': HERE / 'data' / (a + '-discography.json'),
            'singles': HERE / 'data/singles' / (a + '.json'),
            'songs': HERE / 'data/songs' / (a + '.json'),
            'overrides': HERE / 'data/songs' / (a + '-overrides.json'),
            'credits': HERE / 'data/credits' / (a + '.json'),
            'credit-sources': HERE / 'data/credits' / (a + '-sources.json'),
            'videos': HERE / 'data/videos' / (a + '.json'),
            'live': HERE / 'data/live' / (a + '.json'),
            'covers': HERE / 'data/covers' / (a + '-covers.json'),
            'releases': HERE / 'data/releases' / a,
            'lyrics': HERE / 'data/lyrics' / a,
            'members': HERE / 'data/members' / (a + '.json'),
            'persons': HERE / 'data/persons',
            'biography': HERE / 'data/biography' / (a + '.json'),
            'sources': HERE / 'data/sources' / (a + '.json'),
            'research': HERE / 'data/research' / a,
            'timeline': HERE / 'data/timeline' / (a + '.json'),
            'media': HERE / 'data/media' / (a + '-assets.json'),
        }[kind]

    # ---- 선택적 모듈 4단계 활성화 규칙 (AG-02 §6.2) -------------------------
    def module_cfg(self, key):
        default_mode = 'enabled' if key in ('overview', 'discography') else ('not_applicable' if (key == 'members' and self.entity_type == 'solo') else 'auto')
        default_ready = key in ('overview', 'discography')
        cfg = dict(self._modules.get(key) or {'mode': default_mode, 'publishReady': default_ready})
        if key == 'members' and self.entity_type == 'solo':
            cfg['mode'] = 'not_applicable'
            cfg['publishReady'] = False
        return cfg

    def has_publishable_data(self, key):
        if key == 'overview':
            return self.data('discography').exists()
        if key == 'discography':
            if not self.data('discography').exists():
                return False
            d = json.loads(self.data('discography').read_text(encoding='utf-8'))
            return len(d.get('works', [])) > 0
        if key == 'songs':
            p = self.data('songs')
            return p.exists() and len(json.loads(p.read_text(encoding='utf-8')).get('songs', [])) > 0
        if key == 'members':
            if self.entity_type == 'solo':
                return False
            p = self.data('members')
            return p.exists() and len(json.loads(p.read_text(encoding='utf-8')).get('memberships', [])) > 0
        if key == 'live':
            p = self.data('live')
            if not p.exists():
                return False
            lv = json.loads(p.read_text(encoding='utf-8'))
            return bool(lv.get('videos') or lv.get('concerts') or lv.get('tours'))
        if key == 'biography':
            p = self.data('biography')
            if not p.exists():
                return False
            try:
                bio = json.loads(p.read_text(encoding='utf-8'))
            except Exception:
                return False
            import biography_render as BR
            ok, _ = BR.validate_biography_publishable(bio)
            return ok
        if key == 'library':
            p = self.data('sources')
            if not p.exists():
                return False
            src = json.loads(p.read_text(encoding='utf-8'))
            return any(s.get('publishScope') == 'site_public' and s.get('kind') in ('book', 'interview', 'liner_voice', 'radio', 'magazine') for s in src.get('sources', []))
        if key == 'timeline':
            return self.data('discography').exists() or self.data('timeline').exists()
        if key == 'references':
            return self.data('discography').exists() or self.data('sources').exists()
        return False

    def module_enabled(self, key):
        if not self.is_published:
            return False
        cfg = self.module_cfg(key)
        if cfg.get('mode') in ('disabled', 'not_applicable'):
            return False
        if not cfg.get('publishReady'):
            return False
        return self.has_publishable_data(key)

    def active_modules(self):
        return [m for m in MODULE_ORDER if self.module_enabled(m)]

    # ---- 이름공간 ------------------------------------------------------------
    def theme_key(self, work_id):
        return work_id if self.legacy else '%s--%s' % (self.id, work_id)

    def html_attr(self):
        """<html>에 넣을 아티스트 속성. 호환 모드는 data-artist 없이 data-artist-theme만 부여하거나 하위 호환 유지."""
        # AG-04: data-artist-theme는 모든 아티스트에 부여(Tier 2 테마). data-artist는 legacy-v6 호환성을 위해 유지
        theme_attr = ' data-artist-theme="%s"' % html.escape(self.id, quote=True)
        return theme_attr if self.legacy else (' data-artist="%s"%s' % (html.escape(self.id, quote=True), theme_attr))

    def lang_attr(self):
        return (' lang="%s"' % self.name_lang) if self.name_lang else ''

    def name_html(self):
        return '<span%s>%s</span>' % (self.lang_attr(), html.escape(self.name)) if self.name_lang else html.escape(self.name)

    def label_ko(self):
        return self.name_ko or self.name

    def __repr__(self):
        return 'Artist(%s, %s, %s)' % (self.id, self.layout, self.publish_status)


def get(aid):
    e = next((x for x in registry()['artists'] if x['id'] == aid), None)
    if e is None:
        raise SystemExit('data/artists.json에 없는 아티스트: %s' % aid)
    return Artist(e)


def active():
    """공개 페이지를 만드는 아티스트(publishStatus == 'published' 또는 하위호환 status == 'active') — 등록 순서대로"""
    return [Artist(e) for e in registry()['artists'] if Artist(e).is_published]


_CUR = [None]


def use(artist):
    _CUR[0] = artist if isinstance(artist, Artist) else get(artist)
    return _CUR[0]


def cur():
    if _CUR[0] is None:
        use(DEFAULT_ARTIST)
    return _CUR[0]
