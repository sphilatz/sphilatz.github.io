#!/usr/bin/env python3
"""단일 사이트 패키지 생성기 (STEP AG-04 — public/research 이중 빌드 폐지 → 단일 dist/site)

사용:
  python3 tools/release.py --legacy <기존 v4 저장소> --out <출력 폴더(예: dist/site)>
  (하위 호환: --target site 또는 --target public 도 동일하게 단일 dist/site를 생성한다. --target research는 폐지.)

원칙:
  - 단일 SOURCE → 단일 dist/site 출력.
  - _private/, docs/, data/lyrics/, data/notes/, 연구 전용 도구는 dist/site에 복사하지 않는다.
  - data/publish-policy.json(5튜플)에서 명시적으로 승인된 항목만 dist/site에 렌더링한다.
  - 생성 완료 직후 verify_public.py(경로·내용·5튜플 권한·SOURCE 지문 교차 대조)를 자동 실행한다.
"""
import argparse, json, pathlib, shutil, subprocess, sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / 'tools'))
import migrate_album as M
import render_shell as RS
import release_render as RR
import artist_profile as AP

SITE_TOOLS = [
    'build.py', 'migrate_album.py', 'render_shell.py', 'check_site.py', 'verify_public.py',
    'legacy_cleanup.py', 'release.py', 'test_site.py', 'content_render.py', 'lyrics_render.py',
    'credits_build.py', 'release_render.py', 'research_render.py', 'songs_build.py', 'covers_build.py', 'live_render.py',
    'artist_profile.py', 'biography_render.py', 'test_common.py', 'video_catalog.py',
]


def copy(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def strip_holds(o):
    if isinstance(o, dict):
        return {k: strip_holds(v) for k, v in o.items()
                if k != 'holds' and not (isinstance(v, dict) and v.get('hold'))}
    if isinstance(o, list):
        return [strip_holds(x) for x in o if not (isinstance(x, dict) and x.get('hold'))]
    return o


def find_figures(o):
    if isinstance(o, dict):
        if isinstance(o.get('figure'), dict) and o['figure'].get('src'):
            yield o['figure']['src']
        for v in o.values():
            yield from find_figures(v)
    elif isinstance(o, list):
        for x in o:
            yield from find_figures(x)


def main():
    ap = argparse.ArgumentParser(description='SPHILATZ 단일 사이트 빌드(dist/site)')
    ap.add_argument('--legacy', help='옛(v4) 저장소 사본 경로 — 스핏츠 정규 앨범 18장 변환 원본')
    ap.add_argument('--target', choices=['site', 'public'], default='site', help='단일 사이트 출력(기본: site · research 이중 빌드는 AG-04에서 폐지)')
    ap.add_argument('--out', required=True, help='출력 폴더 (예: dist/site)')
    ap.add_argument('--legacy-base', default='https://sphilatz.github.io/')
    a = ap.parse_args()
    out = pathlib.Path(a.out).resolve()
    if out.exists():
        shutil.rmtree(out)

    artists = AP.active()
    if any(x.legacy for x in artists) and not a.legacy:
        sys.exit('--legacy <옛 v4 저장소 사본>이 필요하다(호환 모드 아티스트: %s)' % ', '.join(x.id for x in artists if x.legacy))

    # 0. Biography 공개 게이트 사전 검증 (fail-closed)
    import biography_render as BR
    for A in artists:
        bp = A.data('biography')
        cfg = A.module_cfg('biography')
        bio_requested = cfg.get('mode') not in ('disabled', 'not_applicable') or bool(cfg.get('publishReady'))
        if bp.exists():
            try:
                bio_obj = json.loads(bp.read_text(encoding='utf-8'))
            except Exception:
                bio_obj = None
            if bio_obj is not None and BR.has_hold_markers(bio_obj) and bio_requested:
                sys.exit('PUBLICATION_HOLD 차단(%s): 게시 보류 상태의 Biography를 공개 빌드할 수 없다.' % A.id)
            if bio_requested:
                ok_bio, reasons = BR.validate_biography_publishable(bio_obj)
                if not ok_bio:
                    sys.exit('Biography 공개 게이트 차단(%s): %s' % (A.id, ', '.join(reasons)))
        elif bio_requested and cfg.get('mode') == 'enabled':
            sys.exit('Biography 공개 게이트 차단(%s): 모듈이 활성화되어 있으나 data/biography/%s.json이 없다.' % (A.id, A.id))

    # 1. 사이트 공통 정적 자산 및 스키마 데이터
    common_files = [
        'assets/v5/tokens-base.css', 'assets/v5/themes.css', 'assets/v5/sphilatz.css',
        'assets/v5/lyrics-card.js', 'assets/v5/sphilatz.js', 'assets/v5/favicon.svg',
        'assets/data/artists.js', 'assets/data/search-index.js',
        'data/ja-terms.json', 'data/artists.json', 'data/legacy-text-rules.json',
        'data/lyrics-public.json', 'data/publish-policy.json',
        '.gitignore', 'README.md',
    ]
    for rel in common_files:
        p = HERE / rel
        if p.exists():
            copy(p, out / rel)

    # Artist photos (published artists only)
    for A in artists:
        if A.photo and (HERE / A.photo).exists():
            copy(HERE / A.photo, out / A.photo)

    # Public persons & memberships (published artists only)
    used_persons = set()
    for A in artists:
        mp = A.data('members')
        if A.module_enabled('members') and mp.exists():
            copy(mp, out / mp.relative_to(HERE))
            for ms in json.loads(mp.read_text(encoding='utf-8')).get('memberships', []):
                used_persons.add(ms['personId'])
    for pid in sorted(used_persons):
        pp = HERE / 'data/persons' / (pid + '.json')
        if pp.exists():
            copy(pp, out / pp.relative_to(HERE))

    for t in SITE_TOOLS:
        tp = HERE / 'tools' / t
        if tp.exists():
            copy(tp, out / 'tools' / t)

    # Unified site-config.js (allowPrivate 이중 분기 폐지, 단일 정책)
    (out / 'assets/data/site-config.js').write_text(
        '/* SPHILATZ 단일 사이트 설정 — release.py가 생성 (AG-04 unified-site) */\n'
        'window.SPHILATZ_CONFIG = {\n'
        '  mode: \'unified-site\',\n'
        '  legacyBase: %s,\n'
        '  themeKey: \'sphilatz-theme\'\n'
        '};\n' % json.dumps(a.legacy_base),
        encoding='utf-8', newline='\n'
    )

    for rel, fn in (('index.html', RS.home), ('design/components.html', RS.components), ('404.html', RS.notfound)):
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        (out / rel).write_text(fn(), encoding='utf-8', newline='\n')

    # 2. 게시 아티스트별 데이터·재킷·안 A 모듈·상세 페이지 렌더링
    for A in artists:
        release_artist(A, a, out)

    print('생성(단일 사이트):', out)
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(HERE / 'tools/verify_public.py'), str(out), '--source', str(HERE)])
    sys.exit(r.returncode)


def release_artist(A, a, out):
    AP.use(A)
    aid = A.id
    data = json.loads(A.data('discography').read_text(encoding='utf-8'))
    suite = HERE / 'tools' / ('test_artist_%s.py' % aid)
    if suite.exists():
        copy(suite, out / 'tools' / suite.name)

    for p in (A.data('discography'), HERE / 'assets/data' / (aid + '-discography.js'),
              A.data('credits'), A.data('credit-sources'), A.data('singles'), A.data('songs'), A.data('overrides'), A.data('covers')):
        if p.exists():
            copy(p, out / p.relative_to(HERE))
    for f in sorted(A.data('releases').glob('*.json')):
        copy(f, out / 'data/releases' / aid / f.name)

    singles = json.loads(A.data('singles').read_text(encoding='utf-8'))['singles'] if A.data('singles').exists() else []
    live = json.loads(A.data('live').read_text(encoding='utf-8')) if A.data('live').exists() else None
    if live is not None:
        (out / 'data/live').mkdir(parents=True, exist_ok=True)
        (out / 'data/live' / (aid + '.json')).write_text(
            json.dumps(strip_holds(live), ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n'
        )
    lv = live['videos'] if live else []
    covers = (
        {v[k] for v in lv for k in ('cover', 'coverLarge') if v.get(k)} |
        {w['cover'] for w in data['works'] if w.get('cover')} |
        {w['coverLarge'] for w in data['works'] if w.get('coverLarge')} |
        {e['cover'] for w in data['works'] for e in w.get('editions', [])} |
        {e['coverLarge'] for w in data['works'] for e in w.get('editions', []) if e.get('coverLarge')} |
        {s['cover'] for s in singles if s.get('cover')} |
        {s['coverLarge'] for s in singles if s.get('coverLarge')}
    )
    for c in sorted(covers):
        copy(A.cover_dir / c, out / 'assets/covers' / aid / c)
    # 영상 작품 하위 개별 아트워크 복사 (V06 — assets/img/videos/...)
    for v_item in lv:
        for d_item in v_item.get('discs', []):
            art_src = (d_item.get('artwork') or {}).get('src')
            if art_src and (HERE / art_src).is_file():
                copy(HERE / art_src, out / art_src)

    # 안 A 활성 모듈 페이지 생성 (Overview, Discography, Songs, Members, Live, Timeline, References)
    RS.render_artist_modules(A, out)
    if A.module_enabled('biography') and A.data('biography').exists():
        copy(A.data('biography'), out / A.data('biography').relative_to(HERE))

    AP.use(A)
    if A.legacy:
        for w in data['works']:
            if w.get('pageStatus') == 'v5' and w['category'] == 'studio':
                M.migrate(a.legacy, w['id'], out, with_notes=False)
    RR.main(out, False, aid)

    # 공식 영상 공개 목록(keep/replace만 · 곡 중심 공유 필드 보존 · 연구 근거/후보 제외)
    if A.data('videos').exists():
        vid = json.loads(A.data('videos').read_text(encoding='utf-8'))
        def pub_live(lv):
            if not isinstance(lv, dict):
                return lv
            return {k: lv[k] for k in ('event', 'date', 'year', 'sortMonth', 'sortDay', 'venue', 'release', 'workSlug') if k in lv}
        pub_items = []
        for v in vid['videos']:
            if v.get('action') not in ('keep', 'replace'):
                continue
            item = {k: v[k] for k in ('slug', 'track', 'songId', 'id', 'url', 'channelId', 'channelName', 'channelKind', 'official', 'type', 'order', 'action', 'versionNote', 'replacement', 'featured', 'featuredBy') if k in v}
            if 'live' in v and v['live'] is not None:
                item['live'] = pub_live(v['live'])
            pub_items.append(item)
        vid_pub = {
            'about': A.site.get('publicVideoAbout') or ('%s 공식 영상 목록(페이지 생성용) — 허용 채널 확인 영상만.' % A.label_ko()),
            'checked': vid['checked'],
            'videos': pub_items,
        }
        (out / 'data/videos').mkdir(parents=True, exist_ok=True)
        (out / 'data/videos' / (aid + '.json')).write_text(json.dumps(vid_pub, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')

    # 해설·시리즈 공개 사본(holds 제거) + 삽화 복사
    for d in (A.content_dir, A.series_dir):
        for f in sorted(d.glob('*.json')):
            obj = strip_holds(json.loads(f.read_text(encoding='utf-8')))
            dst = out / f.relative_to(HERE)
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
            for fig in find_figures(obj):
                copy(A.cover_dir / fig, out / 'assets/covers' / aid / fig)


if __name__ == '__main__':
    main()
