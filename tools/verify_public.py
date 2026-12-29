#!/usr/bin/env python3
"""단일 사이트 게시 안전성 게이트 (STEP AG-04) — 비공개 자료·초안·가사/전사 원문·로컬 경로·외부 글꼴 유출 차단.

사용:
  python3 tools/verify_public.py <dist/site 폴더> [--source <SOURCE/site 폴더>] [--git]

강화 항목 (AG-02/AG-04):
  1) 5튜플 (contentKind, artist, workType, slug, itemId) 게시 권한(data/publish-policy.json) 엄격 대조
  2) 하위 호환 3튜플(data/lyrics-public.json) 동시 검증
  3) 원시 OS 경로(C:\\, /Users/), 로컬 전용 뷰어 코드(/__local_api), 저서·전사 원문 경로 차단
  4) SOURCE 원본 지문(Mr.Children 21 TXT + Liner Voice+ Ep1~3 + 스핏츠 Ep3 + 스핏츠 29 가사 JSON) ↔ dist/site 0줄 교차 대조

종료 코드: 현재 파일에 문제가 있으면 1 (이력 경고만 있으면 0)
"""
import json, pathlib, re, subprocess, sys
sys.dont_write_bytecode = True

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

PATH_RULES = [
    (r'(^|/)_private(/|$)', '비공개 폴더'),
    (r'(^|/)data/notes(/|$)', '연구 초안 데이터'),
    (r'(^|/)docs(/|$)', '내부 문서'),
    (r'MASTER[^/]*\.md$', '연구 MASTER 문서'),
    (r'\.(ttf|otf|ttc|woff2?|eot)$', '글꼴 파일'),
    (r'(^|/)RESEARCH_README\.md$', '연구 패키지 안내'),
    (r'(전사|transcript|Liner_?Voice|V\.I\.P)[^/]*\.txt$', '인터뷰 전사 원문'),
    (r'(^|/)data/lyrics(/|$)', '가사 데이터(연구용)'),
    (r'번역본[^/]*\.txt$', '가사·번역 원본 파일'),
    (r'vault-manifest\.json$', '로컬 보관소 매니페스트'),
    (r'future_video_assets', '로컬 향후 자산 등록부'),
    (r'(^|/)PUBLIC_CANDIDATE(/|$)', 'Biography 공개 후보 원고 폴더'),
    (r'(^|/)PUBLIC_CORE_CANDIDATE(/|$)', 'Biography 핵심 후보 원고 폴더'),
    (r'BIO_(PRIVATE|EVENT_INDEX|CLAIM_VALIDATION|PUBLIC_CONTENT|CORE_CONTENT|PUBLIC_MANUSCRIPT|ARTIST_TOP_LEAD)', 'Biography 후보·비공개 산출물'),
]
CONTENT_RULES = [
    (r'개인 열람용|GitHub에 업로드하지 마세요', '비공개 안내 배너'),
    (r'data-status="draft"', '연구 초안 섹션'),
    (r'class="verse"', '가사 블록(기존 형식)'),
    (r'SPHILATZ_LYRICS\[', '가사 데이터'),
    (r'fonts\.(googleapis|gstatic)\.com', '외부 웹폰트 요청'),
    (r'allowPrivate:\s*true', '비공개 모드 허용 설정'),
    (r'/__local_api/', '로컬 전용 열람 API 참조'),
    (r'C:\\SPHILATZ|C:/SPHILATZ|C:\\Users\\|/Users/[A-Za-z0-9._-]+/', '원시 로컬 OS 파일 경로'),
    (r'\[(T19|T23V|T23LV|T26V|T26E[123]|X1[6-8]-\d+|[VCE]-1[6-8]-\d+)\b', '연구용 전사·검증 ID'),
    (r'SPITZ_1[6-8]_\S*MASTER', '연구 MASTER 문서 참조'),
    (r'class="hold-box"', '보류 항목 상자'),
    (r'"holds"\s*:', '보류 항목 데이터'),
    (r'첨부 자료:|사용자 제공|사용자 첨부|보완할 예정입니다|공개 권한 확인 후 게시', '내부 작업 문구'),
    (r'"action":\s*"remove"|"status":\s*"unverifiable"', '비공식·미확인 영상 검수 기록'),
    (r'"stanzas"\s*:|lyrics_sources', '가사 데이터·원본 경로'),
    (r'PUBLICATION_HOLD|LOCAL_PRIVATE_PREVIEW_ONLY|DO_NOT_PUBLISH', '게시 보류·비공개 프리뷰 표식'),
    (r'BIO_PRIVATE|BIO_EVENT_INDEX|BIO_CLAIM_VALIDATION|PUBLIC_CANDIDATE|PUBLIC_CORE_CANDIDATE', 'Biography 비공개·후보 경로/파일명'),
]
READER_HTML_RULES = [
    (r'원본 그대로 표시|원본 비율 그대로|권리 미확인|아카이브 표시용|가사 공개 권한 미확인|웹 가져오기 도구의 추출 결과|이번 빌드에서 재검증|운영자 제공|운영자 검증|운영자 직접 검증|아카이브 운영자|fetched \(summary\)|search snippet', '독자용 HTML 내부 관리 문구'),
]
TEXT = {'.html', '.js', '.css', '.json', '.md', '.txt', '.py', '.xml', '.map'}
SELF = {
    'verify_public.py', 'verify_source_data.py', 'release.py', 'legacy_cleanup.py', 'migrate_album.py',
    'extract_private.py', 'check_site.py', 'test_site.py', 'content_render.py', 'legacy-text-rules.json',
    'lyrics_render.py', 'lyrics_import.py', 'lyrics_report.py', 'lyrics_review.py', 'lyrics_ref.py',
    'credits_build.py', 'video_report.py', 'release_render.py', 'songs_build.py', 'covers_build.py',
    'lyrics_import56.py', 'live_render.py', 'test_common.py', 'test_artist_spitz.py', 'artist_profile.py',
    'biography_render.py', 'render_shell.py', 'build.py',
}
ALLOWED_CONTENT_KINDS = {'lyrics', 'translation', 'book_excerpt', 'interview_transcript'}
ALLOWED_WORK_TYPES = {'album', 'single', 'video', 'book', 'interview'}
DIR_TO_WORKTYPE = {'albums': 'album', 'singles': 'single', 'videos': 'video', 'library': 'book', 'songs': 'song'}


def scan_tree(root):
    bad = []
    for f in sorted(p for p in root.rglob('*') if p.is_file() and '.git' not in p.parts):
        rel = f.relative_to(root).as_posix()
        for pat, why in PATH_RULES:
            if re.search(pat, rel):
                bad.append((rel, why))
        if f.suffix in TEXT and f.name not in SELF and not re.fullmatch(r'test_artist_[\w-]+\.py', f.name):
            s = f.read_text(encoding='utf-8', errors='ignore')
            for pat, why in CONTENT_RULES:
                n = len(re.findall(pat, s))
                if n:
                    bad.append((rel, '%s ×%d' % (why, n)))
            if f.suffix == '.html':
                for pat, why in READER_HTML_RULES:
                    n = len(re.findall(pat, s))
                    if n:
                        bad.append((rel, '%s ×%d' % (why, n)))
    return bad


def scan_lyrics(root):
    """5튜플 (contentKind, artist, workType, slug, itemId) + 하위 호환 3튜플 가사 카드/줄 검사."""
    reg_p = root / 'data/artists.json'
    registered = {a['id'] for a in json.loads(reg_p.read_text(encoding='utf-8')).get('artists', []) if a.get('id')} if reg_p.exists() else set()
    allow5 = set()
    allow3 = set()
    bad = []

    pp = root / 'data/publish-policy.json'
    if pp.exists():
        raw_pp = json.loads(pp.read_text(encoding='utf-8'))
        for i, r in enumerate(raw_pp.get('rules', [])):
            if not isinstance(r, dict):
                bad.append(('data/publish-policy.json', '잘못된 규칙 #%d(객체 아님)' % (i + 1)))
                continue
            ck, aid, wt, slug, item = r.get('contentKind'), r.get('artist'), r.get('workType'), r.get('slug'), r.get('itemId')
            basis, conf = r.get('rightsBasis'), r.get('confirmedOn')
            if not all(isinstance(v, str) and v.strip() for v in (ck, aid, wt, slug, item, basis, conf)):
                bad.append(('data/publish-policy.json', '필수 필드 누락 규칙 #%d' % (i + 1)))
                continue
            if ck not in ALLOWED_CONTENT_KINDS or wt not in ALLOWED_WORK_TYPES:
                bad.append(('data/publish-policy.json', '유효하지 않은 contentKind/workType #%d' % (i + 1)))
                continue
            if registered and aid not in registered:
                bad.append(('data/publish-policy.json', '미등록 아티스트 규칙: %s/%s/%s' % (aid, slug, item)))
                continue
            allow5.add((ck, aid, wt, slug, item))

    pub = root / 'data/lyrics-public.json'
    if pub.exists():
        raw_pub = json.loads(pub.read_text(encoding='utf-8'))
        for i, t in enumerate(raw_pub.get('tracks', [])):
            if not isinstance(t, dict):
                bad.append(('data/lyrics-public.json', '잘못된 허용 항목 #%d(객체 아님)' % (i + 1)))
                continue
            aid, slug, trk = t.get('artist'), t.get('slug'), t.get('track')
            basis, conf = t.get('rightsBasis'), t.get('confirmedOn')
            if not all(isinstance(v, str) and v.strip() for v in (aid, slug, trk, basis, conf)):
                bad.append(('data/lyrics-public.json', '필수 필드 누락 허용 항목 #%d' % (i + 1)))
                continue
            if registered and aid not in registered:
                bad.append(('data/lyrics-public.json', '미등록 아티스트 허용 항목: %s/%s/%s' % (aid, slug, trk)))
                continue
            allow3.add((aid, slug, trk))

    page_re = re.compile(r'^([^/]+)/(albums|singles|videos|library|songs)/([^/]+)/index\.html$')
    card_re = re.compile(r'<section class="lyrics(?:\s+[^"]*)?" id="lyrics-([\w-]+)"([^>]*)>(.*?)</section>', re.S)
    src_attr_re = re.compile(r'data-lyrics-src="([^"]+)"')
    ln_re = re.compile(r'<p class="ln(?:\s|>)')
    for f in sorted(root.rglob('*.html')):
        if '.git' in f.parts:
            continue
        s = f.read_text(encoding='utf-8', errors='ignore')
        rel = f.relative_to(root).as_posix()
        m = page_re.match(rel)
        if m and (not registered or m.group(1) in registered):
            artist, wt, slug = m.group(1), DIR_TO_WORKTYPE[m.group(2)], m.group(3)
        else:
            artist, wt, slug = '', '', ''
        ok_lines, n_bad = 0, 0
        for cid, attrs, body in card_re.findall(s):
            sm = src_attr_re.search(attrs)
            src_allowed = False
            if sm:
                sparts = sm.group(1).split(':')
                if len(sparts) == 4:
                    sa, swt, ssl, strk = sparts
                    src_allowed = (('lyrics', sa, swt, ssl, strk) in allow5 or (sa, ssl, strk) in allow3)
            allowed_here = (
                (rel == 'design/components.html' and cid == 'demo')
                or src_allowed
                or (artist and slug and (('lyrics', artist, wt, slug, cid) in allow5 or (artist, slug, cid) in allow3))
            )
            if allowed_here:
                ok_lines += len(ln_re.findall(body))
            else:
                n_bad += 1
        stray = len(ln_re.findall(s)) - ok_lines
        if n_bad:
            bad.append((rel, '공개 권한 미확인 가사 카드 ×%d' % n_bad))
        elif stray > 0:
            bad.append((rel, '카드 밖 가사 줄 ×%d' % stray))
    return bad


def scan_fingerprints(root, source_site):
    """SOURCE의 미허용 가사·전사 원문 지문이 dist/site에 1줄도 유출되지 않았는지 교차 대조."""
    if not source_site or not source_site.is_dir():
        return []
    # Build allowlisted lyrics set from dist publish-policy.json + lyrics-public.json
    allow_lyrics = set()
    pp = root / 'data/publish-policy.json'
    if pp.exists():
        for r in json.loads(pp.read_text(encoding='utf-8')).get('rules', []):
            if isinstance(r, dict) and r.get('contentKind') == 'lyrics' and r.get('artist') and r.get('slug') and r.get('itemId') and r.get('rightsBasis') and r.get('confirmedOn'):
                allow_lyrics.add((r['artist'], r['slug'], r['itemId']))
    pub = root / 'data/lyrics-public.json'
    if pub.exists():
        for t in json.loads(pub.read_text(encoding='utf-8')).get('tracks', []):
            if isinstance(t, dict) and t.get('artist') and t.get('slug') and t.get('track') and t.get('rightsBasis') and t.get('confirmedOn'):
                allow_lyrics.add((t['artist'], t['slug'], t['track']))

    fingerprints = set()
    # Collect distinctive long lines (>= 18 chars) from private transcripts & non-allowlisted lyrics JSONs (excluding song titles)
    known_titles = set()
    for sp in (source_site / 'data/songs').glob('*.json'):
        if sp.stem.endswith('-overrides'):
            continue
        for sg in json.loads(sp.read_text(encoding='utf-8')).get('songs', []):
            known_titles.add(sg['title'].strip())

    # 1) Liner Voice+ transcripts (Mr.Children Ep1-3 + Spitz Ep3) — ALWAYS protected
    for tp in (source_site / '_private/research_inputs').rglob('*.txt'):
        if 'liner_voice' not in tp.as_posix().lower():
            continue
        for line in tp.read_text(encoding='utf-8-sig', errors='ignore').splitlines():
            s = line.strip()
            if len(s) >= 24 and s not in known_titles:
                fingerprints.add(s)

    # 2) Non-allowlisted lyrics lines (translation/pronunciation lines >= 22 chars)
    for lp in (source_site / 'data/lyrics').rglob('*.json'):
        if 'review' in lp.parts or 'compare' in lp.parts:
            continue
        art_id = lp.parent.name
        sl_id = lp.stem
        d = json.loads(lp.read_text(encoding='utf-8'))
        for tr in d.get('tracks', []):
            if (art_id, sl_id, tr.get('track')) in allow_lyrics:
                continue
            for st in tr.get('stanzas', []):
                for ln in st:
                    for col in (1, 2):
                        if len(ln) > col and ln[col]:
                            s = ln[col].strip()
                            if len(s) >= 22 and s not in known_titles:
                                fingerprints.add(s)

    if not fingerprints:
        return []

    bad = []
    # Check HTML + JS + JSON in dist/site (excluding tools/ and design/components.html demo)
    for f in sorted(root.rglob('*')):
        if not f.is_file() or f.suffix not in ('.html', '.js', '.json'):
            continue
        rel = f.relative_to(root).as_posix()
        if rel.startswith('tools/') or rel == 'design/components.html':
            continue
        txt = f.read_text(encoding='utf-8', errors='ignore')
        hits = [fp for fp in fingerprints if fp in txt]
        if hits:
            bad.append((rel, f'SOURCE 비공개 가사/전사 지문 유출 ×{len(hits)} (예: {hits[0][:28]})'))
    return bad


def scan_biography(root, source_site):
    """Biography 공개 게이트 및 유출 차단 검증 (fail-closed)."""
    bad = []
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    try:
        import biography_render as BR
    except Exception:
        BR = None

    reg_p = root / 'data/artists.json'
    artists = json.loads(reg_p.read_text(encoding='utf-8')).get('artists', []) if reg_p.exists() else []
    pub_enabled_aids = set()

    for a in artists:
        aid = a.get('id', '')
        if not aid:
            continue
        is_pub = a.get('publishStatus', 'published' if a.get('status') == 'active' else 'planned') == 'published'
        bcfg = (a.get('modules') or {}).get('biography') or {'mode': 'disabled', 'publishReady': False}
        wants_bio = is_pub and bcfg.get('mode') not in ('disabled', 'not_applicable') and bool(bcfg.get('publishReady'))

        # Check biography data file in dist or source
        dist_bp = root / 'data/biography' / (aid + '.json')
        src_bp = (source_site / 'data/biography' / (aid + '.json')) if source_site else None
        bp = dist_bp if dist_bp.exists() else (src_bp if (src_bp and src_bp.exists()) else None)

        bio_ok = False
        if wants_bio:
            if not bp:
                bad.append(('data/artists.json', 'Biography 활성화(%s)되었으나 data/biography/%s.json 없음' % (aid, aid)))
            else:
                try:
                    bio_obj = json.loads(bp.read_text(encoding='utf-8'))
                except Exception as exc:
                    bad.append((bp.name, 'Biography JSON 파싱 오류(%s): %s' % (aid, exc)))
                    bio_obj = None
                if bio_obj is not None and BR is not None:
                    ok_bio, reasons = BR.validate_biography_publishable(bio_obj)
                    if ok_bio:
                        bio_ok = True
                    else:
                        bad.append(('data/biography/%s.json' % aid, 'Biography 공개 게이트 미충족: %s' % '; '.join(reasons[:5])))

        if bio_ok:
            pub_enabled_aids.add(aid)
        else:
            # Must NOT have any biography page or data file in dist
            bdir = root / aid / 'biography'
            if bdir.exists():
                for bf in sorted(bdir.rglob('*')):
                    if bf.is_file():
                        bad.append((bf.relative_to(root).as_posix(), '비활성/미승인 아티스트의 잔존 Biography 파일(%s)' % aid))
            if dist_bp.exists():
                bad.append((dist_bp.relative_to(root).as_posix(), '비활성/미승인 아티스트의 Biography 데이터 파일(%s)' % aid))

    # For disabled artists, ensure ZERO biography links/references/sentinels across dist HTML/JS/XML/JSON
    sentinels = (
        '2007년까지의 이야기는 네 사람이 번갈아 화자로 나서는 밴드의 자서전',
        '이 글은 책 『旅の途中』의 회고를 쓰지 않고',
        '스핏츠, 네 개의 기억 1986~2026',
    )
    for f in sorted(root.rglob('*')):
        if not f.is_file() or '.git' in f.parts:
            continue
        rel = f.relative_to(root).as_posix()
        if rel.startswith('tools/') or f.name in SELF:
            continue
        if f.suffix not in ('.html', '.js', '.json', '.xml', '.txt', '.map'):
            continue
        txt = f.read_text(encoding='utf-8', errors='ignore')
        # Check disabled artist biography links
        if rel == 'assets/data/artists.js':
            m_art = re.search(r'window\.SPHILATZ_DATA\.artists\s*=\s*(\[.*?\]);', txt, re.S)
            if m_art:
                try:
                    for item in json.loads(m_art.group(1)):
                        iaid = item.get('id', '')
                        if iaid and iaid not in pub_enabled_aids and 'biography' in (item.get('activeModules') or []):
                            bad.append((rel, '비활성 Biography 메타 노출(%s)' % iaid))
                except Exception:
                    bad.append((rel, 'artists.js 파싱 오류'))
        for a in artists:
            aid = a.get('id', '')
            if not aid or aid in pub_enabled_aids:
                continue
            if rel.startswith(aid + '/') and 'biography/index.html' in txt:
                bad.append((rel, '비활성 Biography 링크 잔존(%s)' % aid))
            if rel == 'assets/data/search-index.js' or rel.endswith('.xml'):
                if ('%s/biography/' % aid) in txt:
                    bad.append((rel, '비활성 Biography 색인/사이트맵 노출(%s)' % aid))
        if not pub_enabled_aids:
            for snt in sentinels:
                if snt in txt:
                    bad.append((rel, '미승인 Biography 본문/제목 표지 문장 유출'))
    return bad


def artist_rules(root):
    p = root / 'data/artists.json'
    if not p.exists():
        return
    for a in json.loads(p.read_text(encoding='utf-8')).get('artists', []):
        for pat in (a.get('site') or {}).get('researchIdPatterns', []):
            CONTENT_RULES.append((pat, '연구용 자료 ID(%s)' % a['id']))


if __name__ == '__main__':
    root = pathlib.Path(sys.argv[1]).resolve()
    source_site = None
    if '--source' in sys.argv:
        source_site = pathlib.Path(sys.argv[sys.argv.index('--source') + 1]).resolve()
    else:
        cand = pathlib.Path(__file__).resolve().parent.parent
        if (cand / '_private').is_dir() and (cand / 'data/lyrics').is_dir():
            source_site = cand
    artist_rules(root)
    bad = scan_tree(root) + scan_lyrics(root) + scan_biography(root, source_site) + scan_fingerprints(root, source_site)
    print('[단일 사이트 게시 안전성 검사] 문제 %d건' % len(bad))
    for r in bad[:200]:
        print('  ✗', *r)
    sys.exit(1 if bad else 0)
