#!/usr/bin/env python3
"""곡 중심 공식 영상 공유·정렬·대표 선정 공통 모듈 (AG-07 STEP 03)

원칙:
- 아티스트 비의존 공통 구조(スピッツ · Mr.Children · 향후 추가되는 모든 아티스트 동일 적용).
- data/videos/<artist>.json의 공식 확인 영상(action in ('keep', 'replace'), 허용 채널)을
  곡 ID(songId) 기준으로 공유하여 음반마다 중복 저장하지 않는다.
- 작품 유형별 표시 정책:
  - studio      : 기존 공식 MV(및 home 정책 영상) + 대표 공식 라이브 영상 1개 기본 표시.
                  복수 공식 라이브 영상이 있으면 접힌 <details class="mv-more">로 나머지 공연 전체 제공.
  - single      : 공식 MV + 해당 곡의 공식 라이브 영상 전체(공연 시기 순, 1개 제한 금지).
                  타이틀곡·양A면·커플링곡 동일 적용(단, Instrumental/Remix/타 공연 라이브 녹음 트랙 제외).
  - album_other : 베스트·스페셜·EP·미니·인디즈·커플링 모음·기타 공식 음반.
                  공식 MV + 대표 공식 라이브 영상 1개 기본 표시 + 복수 시 접힌 <details class="mv-more">.
  - none        : 라이브 앨범(예: 『1/42』) 등 타 공연 영상·스튜디오 MV 혼용 금지 대상.
- 대표 라이브 영상 선정 우선순위:
  1) 사용자 직접 지정(featured=True & featuredBy='user') — 자동 선정이 절대 덮어쓰지 않음.
  2) 기존 지정 대표 영상(featured=True).
  3) 미지정 시 실제 공연 시기 순(또는 기존 order) 첫 항목.
- 공식 라이브 영상 정렬:
  - 실제 공연 시기 순(오래된 공연 → 최신 공연). YouTube 업로드 날짜는 사용하지 않는다.
  - 정확한 공연일(YYYY-MM-DD) → 공연 연도(YYYY) → 공연 시기 미확인(뒤에 별도 배치).
- 동일 YouTube Video ID 중복 표시 방지.
"""
import html
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent.parent

esc = lambda s: html.escape(str(s), quote=False)
attr = lambda s: html.escape(str(s), quote=True)

# 비-home 트랙에서 곡 중심 공식 영상 자동 공유를 건너뛸 버전 패턴
# (Instrumental·카라오케·특정 타 공연 라이브 녹음·리믹스/영화용 별도 편곡 등 출처 혼용 방지)
SKIP_SHARED_VER_RE = re.compile(
    r'instrumental|karaoke|カラオケ|\blive\b|tour\s*\d|スタジオライブ|remix|tanayamix|for the film',
    re.I,
)

_DATE_RE = re.compile(r'^(\d{4})-(\d{2})-(\d{2})$')
_YEAR_RE = re.compile(r'(\d{4})')


def should_skip_shared(track):
    """비-home 트랙이 Instrumental/리믹스/별도 공연 라이브 녹음이라 공식 영상 공유를 건너뛰어야 하는지 판정."""
    if not track:
        return False
    ver = str(track.get('version') or '')
    title = str(track.get('title') or '')
    if ver and SKIP_SHARED_VER_RE.search(ver):
        return True
    if SKIP_SHARED_VER_RE.search(title):
        # 단, 곡명 자체에 'Live'가 들어갈 가능성을 피하기 위해 괄호·버전 표기 위주로 검사
        if re.search(r'(?:instrumental|karaoke|カラオケ|remix|studio\s+live|\(\s*live\b|（\s*live\b|live\s+version|live\s+from)', title, re.I):
            return True
    return False


def live_period_label(lv):
    """실제 공연 시기 표시 문자열(공연일 우선, 없으면 공연 연도, 둘 다 없으면 '공연 시기 미확인')."""
    if not lv:
        return ''
    d = (lv.get('date') or '').strip()
    if d:
        return d.replace('-', '.')
    y = str(lv.get('year') or '').strip()
    if y:
        if '-' in y or '/' in y or '–' in y:
            return '%s년 공연' % y.replace('/', '–').replace('-', '–')
        return '%s년 공연' % y
    return '공연 시기 미확인'


def live_sort_key(item):
    """실제 공연 시기 순(오래된 공연 → 최신 공연) 정렬 키.

    item은 (vid, record) 튜플 또는 record dict.
    - 정확한 공연일(YYYY-MM-DD) 확인: (0, Y, M, D, 0, order, vid)
    - 공연 연도(YYYY 또는 YYYY-YYYY) 확인: (0, Y, 99, 99, 1, order, vid)
      ※ 같은 연도 안에서 정확한 날짜(예: 2015-09-06)와 연도만 확인된 공연(예: 2015)은
         연도 범위/순서를 유지하되, 연도 오름차순이 항상 우선한다.
    - 공연 시기 불명확: (1, 9999, 99, 99, 2, order, vid) — 확인된 공연 뒤에 배치.
    """
    if isinstance(item, tuple):
        vid, v = item
    else:
        v = item
        vid = v.get('replacement') or v.get('id', '')
    lv = v.get('live') or {}
    order = v.get('order', 99)
    d = (lv.get('date') or '').strip()
    m = _DATE_RE.match(d)
    if m:
        return (0, int(m.group(1)), int(m.group(2)), int(m.group(3)), 0, order, vid)
    y_str = str(lv.get('year') or '').strip()
    ym = _YEAR_RE.search(y_str)
    if ym:
        # 연도만 확인된 경우 같은 해의 정확한 날짜가 있는 공연과 혼선되지 않도록 sortMonth가 있으면 활용
        sm = lv.get('sortMonth')
        sd = lv.get('sortDay')
        if isinstance(sm, int) and 1 <= sm <= 12:
            return (0, int(ym.group(1)), sm, int(sd) if isinstance(sd, int) else 0, 0, order, vid)
        return (0, int(ym.group(1)), 0, 0, 1, order, vid)
    return (1, 9999, 99, 99, 2, order, vid)


def pick_featured_live(live_items):
    """공식 라이브 영상 목록(이미 공연 시기 순 정렬)에서 대표 1개와 나머지를 분리한다.

    우선순위:
      1) 사용자 직접 지정 (featured=True and featuredBy=='user')
      2) 기존 대표 지정 (featured=True)
      3) 미지정 시 order==1 우선, 없으면 공연 시기 순 첫 항목
    """
    if not live_items:
        return None, []
    ordered = sorted(live_items, key=live_sort_key)
    if len(ordered) == 1:
        return ordered[0], []
    feat = next((x for x in ordered if x[1].get('featured') is True and x[1].get('featuredBy') == 'user'), None)
    if feat is None:
        feat = next((x for x in ordered if x[1].get('featured') is True), None)
    if feat is None:
        feat = next((x for x in ordered if x[1].get('order') == 1), ordered[0])
    rest = [x for x in ordered if x[0] != feat[0]]
    return feat, rest


class SongVideoCatalog:
    """아티스트 단위 곡 중심 공식 영상 색인."""

    def __init__(self, artist_id, videos, vtypes, allowed, songs_dict=None):
        self.artist_id = artist_id
        self.videos = videos or []
        self.vtypes = vtypes or {}
        self.allowed = allowed or {}
        self.place_to_song = {}
        self.song_home = {}
        if songs_dict:
            for sid, sg in songs_dict.items():
                h = sg.get('home') or {}
                if h.get('type') == 'release' and h.get('release') and h.get('anchor'):
                    self.song_home[sid] = (h['release'], h['anchor'])
                elif h.get('type') == 'single' and h.get('single') and h.get('anchor'):
                    self.song_home[sid] = (h['single'], h['anchor'])
                for a in sg.get('appearances', []):
                    self.place_to_song[(a['release'], a['anchor'])] = sid
                for x in sg.get('singles', []):
                    self.place_to_song[(x['single'], 'track-%02d' % x['track'])] = sid

        self.by_song = {}       # songId -> [(vid, v), ...] (중복 ID 제거)
        self.by_place = {}      # (slug, track) -> [(vid, v), ...] (중복 ID 제거)
        seen_by_song = {}
        seen_by_place = {}
        for v in self.videos:
            if v.get('action') not in ('keep', 'replace'):
                continue
            vid = v.get('replacement') or v.get('id')
            if not vid or v.get('channelId') not in self.allowed or v.get('type') not in self.vtypes:
                continue
            if v.get('official') is False:
                continue
            place = (v.get('slug'), v.get('track'))
            sid = v.get('songId') or self.place_to_song.get(place)
            if place[0] and place[1]:
                sp = seen_by_place.setdefault(place, set())
                if vid not in sp:
                    sp.add(vid)
                    self.by_place.setdefault(place, []).append((vid, v))
            if sid:
                ss = seen_by_song.setdefault(sid, set())
                if vid not in ss:
                    ss.add(vid)
                    self.by_song.setdefault(sid, []).append((vid, v))

    def has_any_video(self, song_id=None, slug=None, anchor=None):
        """Songs 색인용: 해당 곡에 공식 영상(MV·라이브·음원·Lyric·기타)이 1편 이상 있는지 여부."""
        if song_id and self.by_song.get(song_id):
            return True
        if slug and anchor and self.by_place.get((slug, anchor)):
            return True
        return False

    def official_mv_id(self, song_id=None, slug=None, anchor=None):
        """곡의 대표 공식 MV Video ID 반환 (없으면 None)."""
        cands = list(self.by_song.get(song_id, [])) if song_id else []
        if not cands and slug and anchor:
            cands = list(self.by_place.get((slug, anchor), []))
        mvs = [x for x in cands if x[1]['type'] == 'mv']
        if not mvs:
            return None
        mvs.sort(key=lambda x: x[1].get('order', 1))
        return mvs[0][0]

    def resolve(self, song_id=None, slug=None, anchor=None, mode='studio', is_home=True, skip_shared=False):
        """트랙에 표시할 공식 영상을 작품 유형(mode)에 따라 계산한다.

        반환: (primary_list, more_live_list)
          - primary_list   : 기본 화면에 표시할 [(vid, v), ...] (MV → Live → Audio/Lyric/Other 순)
          - more_live_list : 접힌 펼치기(<details class="mv-more">)에 들어갈 추가 라이브 [(vid, v), ...] (공연 시기 순)
        """
        if mode == 'none':
            return [], []
        if skip_shared and not is_home:
            return [], []

        if not song_id and slug and anchor:
            song_id = self.place_to_song.get((slug, anchor))

        # 1) 곡 단위 공유 풀 + 위치 고유 풀 합산(동일 Video ID 중복 제거)
        pool, seen = [], set()
        if song_id:
            for item in self.by_song.get(song_id, []):
                if item[0] not in seen:
                    seen.add(item[0])
                    pool.append(item)
        if slug and anchor:
            for item in self.by_place.get((slug, anchor), []):
                if item[0] not in seen:
                    seen.add(item[0])
                    pool.append(item)
        if not pool:
            return [], []

        # 2) 유형별 분리
        mvs = sorted([x for x in pool if x[1]['type'] == 'mv'], key=lambda x: x[1].get('order', 1))
        lives = sorted([x for x in pool if x[1]['type'] == 'live'], key=live_sort_key)

        # home 전용 유형(audio=Topic, lyric, other)은 home 위치에서만 기존 정책 유지
        home_only = []
        if is_home:
            place_ids = {x[0] for x in self.by_place.get((slug, anchor), [])}
            for x in pool:
                tp = x[1]['type']
                if tp in ('mv', 'live'):
                    continue
                if place_ids and x[0] not in place_ids:
                    continue
                if tp == 'audio' and (mvs or lives):
                    continue
                home_only.append(x)
            home_only.sort(key=lambda x: (self.vtypes[x[1]['type']].get('order', 9), x[1].get('order', 1)))

        # 3) 작품 유형별 라이브 표시 개수 적용
        if mode == 'single':
            # 싱글(CD·디지털): MV + 확인 가능한 공식 라이브 전체(공연 시기 순, 제한 없음)
            primary_live = lives
            more_live = []
        else:
            # 정규 앨범(studio) · 베스트/스페셜/EP/미니/인디즈/커플링/기타(album_other):
            # 대표 공식 라이브 1개 기본 표시 + 복수 시 나머지 접힘 펼치기
            feat, rest = pick_featured_live(lives)
            primary_live = [feat] if feat else []
            more_live = rest

        # 4) 기본 순서: 공식 MV → 공식 라이브 → (home 전용) 음원/Lyric/기타
        primary = mvs + primary_live + home_only
        return primary, more_live

    def render_html(self, song_name, primary, more_live=(), legacy_vlab=None, legacy_caps=None):
        """공식 영상 카드 HTML 생성 (기존 .mv-item/.mv-group 마크업 + 복수 라이브 .mv-more 접기)."""
        if not primary and not more_live:
            return ''
        VT, AL = self.vtypes, self.allowed
        legacy_vlab = legacy_vlab or {}
        legacy_caps = legacy_caps or {}

        def vlabel(a):
            return VT[a['type']]['label'] + ((' · ' + a['versionNote']) if a.get('versionNote') else '')

        def vinfo(a):
            bits = ['<span class="mv-kind">%s</span>' % VT[a['type']]['label']]
            lv = a.get('live') or {}
            if a['type'] == 'live':
                if lv.get('event'):
                    bits.append('<span>%s</span>' % esc(lv['event']))
                period = live_period_label(lv)
                if period:
                    bits.append('<span>%s</span>' % esc(period))
                if lv.get('venue'):
                    bits.append('<span>%s</span>' % esc(lv['venue']))
            else:
                for k in ('event', 'date', 'venue'):
                    if lv.get(k):
                        bits.append('<span>%s</span>' % esc(lv[k].replace('-', '.') if k == 'date' else lv[k]))
            if a.get('versionNote'):
                bits.append('<span>%s</span>' % esc(a['versionNote']))
            bits.append('<span class="mv-src">출처: %s</span>' % esc(AL[a['channelId']]['name']))
            return '<p class="mv-info">%s</p>' % ''.join(bits)

        def item_html(v, a):
            vl = vlabel(a)
            caps_html = ''
            if legacy_vlab or legacy_caps:
                cap_parts = []
                lb = legacy_vlab.get(v)
                if lb and re.sub(r'<[^>]+>', '', lb).strip() not in ('', VT[a['type']]['label']):
                    cap_parts.append(lb)
                cp = legacy_caps.get(v)
                if cp:
                    cap_parts.append(cp)
                caps_html = ''.join('<p class="mv-cap">%s</p>' % c for c in cap_parts)
            return (
                '<div class="mv-item" data-type="%s">'
                '<div class="mv" data-yt="%s" data-type="%s" data-label="%s" data-play="%s" data-title="%s">'
                '<a href="https://www.youtube.com/watch?v=%s" target="_blank" rel="noopener noreferrer">YouTube에서 %s 보기</a>'
                '</div>%s%s</div>'
                % (a['type'], v, a['type'], attr(vl), attr(VT[a['type']]['play']),
                   attr('%s — %s' % (song_name, vl)), v, esc(vl), vinfo(a), caps_html)
            )

        blocks = [item_html(v, a) for v, a in primary]
        if more_live:
            more_inner = ''.join(item_html(v, a) for v, a in more_live)
            if len(more_live) > 1:
                more_inner = '<div class="mv-group" aria-label="추가 공식 라이브 영상 %d편">%s</div>' % (len(more_live), more_inner)
            blocks.append(
                '<details class="mv-more">'
                '<summary><span>다른 공연 공식 라이브 영상 %d편 보기</span><span class="badge badge--line">+%d</span></summary>'
                '%s</details>' % (len(more_live), len(more_live), more_inner)
            )

        total_vids = len(primary) + len(more_live)
        if len(blocks) > 1 or more_live:
            return '<div class="mv-group" aria-label="공식 영상 %d편">%s</div>' % (total_vids, ''.join(blocks))
        return blocks[0]


def load_catalog(artist_id, songs_dict=None):
    """data/videos/<artist>.json과 data/artists.json(및 songs)으로 SongVideoCatalog 생성."""
    A = json.loads((HERE / 'data/artists.json').read_text(encoding='utf-8'))
    a = next(x for x in A['artists'] if x['id'] == artist_id)
    kinds = set(a.get('channelPolicy', {}).get('allowedKinds', ['artist']))
    allowed = {c['channelId']: c for c in a.get('officialChannels', []) if c.get('kind', 'artist') in kinds}
    vp = HERE / 'data/videos' / (artist_id + '.json')
    videos = json.loads(vp.read_text(encoding='utf-8')).get('videos', []) if vp.exists() else []
    if songs_dict is None:
        sp = HERE / 'data/songs' / (artist_id + '.json')
        if sp.exists():
            songs_dict = {s['id']: s for s in json.loads(sp.read_text(encoding='utf-8')).get('songs', [])}
    return SongVideoCatalog(artist_id, videos, A['videoTypes'], allowed, songs_dict)
