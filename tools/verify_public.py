#!/usr/bin/env python3
"""공개 배포 전 검사 — 비공개 자료·초안·외부 글꼴·안내 배너가 섞이지 않았는지 확인한다. 파일을 수정하지 않는다.

  python3 tools/verify_public.py <폴더>            # 배포할 폴더(예: dist/public) 검사
  python3 tools/verify_public.py <저장소> --git    # + Git 추적 파일과 전체 이력 검사 (이력은 보고만, 수정하지 않음)

종료 코드: 현재 파일에 문제가 있으면 1 (이력 경고만 있으면 0)
"""
import json, pathlib, re, subprocess, sys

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
]
CONTENT_RULES = [
    (r'개인 열람용|GitHub에 업로드하지 마세요', '비공개 안내 배너'),
    (r'data-status="draft"', '연구 초안 섹션'),
    (r'class="verse"', '가사 블록(기존 형식)'),
    (r'SPHILATZ_LYRICS\[', '가사 데이터'),
    (r'fonts\.(googleapis|gstatic)\.com', '외부 웹폰트 요청'),
    (r'allowPrivate:\s*true', '비공개 모드 허용 설정'),
    # v5.2 — 연구 자료 식별자·보류 항목 유출 검사
    (r'\[(T19|T23V|T23LV|T26V|T26E[123]|X1[6-8]-\d+|[VCE]-1[6-8]-\d+)\b', '연구용 전사·검증 ID'),
    (r'SPITZ_1[6-8]_\S*MASTER', '연구 MASTER 문서 참조'),
    (r'class="hold-box"', '보류 항목 상자'),
    (r'"holds"\s*:', '보류 항목 데이터'),
    # v5.3 — 내부 작업 문구·영상 검수 기록 유출 검사
    (r'첨부 자료:|사용자 제공|사용자 첨부|보완할 예정입니다|공개 권한 확인 후 게시', '내부 작업 문구'),
    (r'"action":\s*"remove"|"status":\s*"unverifiable"', '비공식·미확인 영상 검수 기록'),
    # v5.4 — 가사 데이터(JSON)·출처 원본 경로
    (r'"stanzas"\s*:|lyrics_sources', '가사 데이터·원본 경로'),
]
TEXT = {'.html', '.js', '.css', '.json', '.md', '.txt', '.py'}
SELF = {'verify_public.py', 'release.py', 'legacy_cleanup.py', 'migrate_album.py', 'extract_private.py', 'check_site.py', 'test_site.py', 'content_render.py', 'legacy-text-rules.json', 'lyrics_render.py', 'lyrics_import.py', 'lyrics_report.py', 'lyrics_review.py', 'lyrics_ref.py', 'credits_build.py', 'video_report.py', 'release_render.py', 'songs_build.py', 'covers_build.py', 'lyrics_import56.py', 'live_render.py'}


def scan_tree(root):
    bad = []
    for f in sorted(p for p in root.rglob('*') if p.is_file() and '.git' not in p.parts):
        rel = f.relative_to(root).as_posix()
        for pat, why in PATH_RULES:
            if re.search(pat, rel):
                bad.append((rel, why))
        if f.suffix in TEXT and f.name not in SELF:
            s = f.read_text(encoding='utf-8', errors='ignore')
            for pat, why in CONTENT_RULES:
                n = len(re.findall(pat, s))
                if n:
                    bad.append((rel, '%s ×%d' % (why, n)))
    return bad


def scan_lyrics(root):
    """v5.4: 페이지의 가사 카드·가사 줄은 data/lyrics-public.json 에 올라 있는(공개 권한이 확인된) 곡만 허용한다.
    컴포넌트 시트의 견본 카드(id="lyrics-demo")는 실제 가사가 아니므로 허용."""
    allow = set()
    pub = root / 'data/lyrics-public.json'
    if pub.exists():
        allow = {(t['slug'], t['track']) for t in json.loads(pub.read_text(encoding='utf-8')).get('tracks', [])}
    bad = []
    for f in sorted(root.rglob('*.html')):
        if '.git' in f.parts:
            continue
        s = f.read_text(encoding='utf-8', errors='ignore')
        rel = f.relative_to(root).as_posix()
        slug = rel.split('/')[2] if rel.startswith('spitz/albums/') else ''
        ok_lines, n_bad = 0, 0
        for cid, body in re.findall(r'<section class="lyrics" id="lyrics-([\w-]+)"(.*?)</section>', s, re.S):
            if cid == 'demo' or (slug, cid) in allow:
                ok_lines += body.count('<p class="ln">')
            else:
                n_bad += 1
        stray = s.count('<p class="ln">') - ok_lines
        if n_bad:
            bad.append((rel, '공개 권한 미확인 가사 카드 ×%d' % n_bad))
        elif stray > 0:
            bad.append((rel, '카드 밖 가사 줄 ×%d' % stray))
    return bad


def is_self(rel):
    """검사 규칙을 담고 있는 도구 자신(과 그 컴파일 캐시)은 내용 검사에서 뺀다."""
    p = pathlib.Path(rel)
    if p.name in SELF:
        return True
    return '__pycache__' in p.parts and p.suffix == '.pyc' and p.name.split('.')[0] + '.py' in SELF


def git(root, *args):
    return subprocess.run(['git', '-C', str(root)] + list(args), capture_output=True, text=True).stdout


def scan_git(root):
    tracked, hist = [], []
    for rel in git(root, 'ls-files').splitlines():
        for pat, why in PATH_RULES:
            if re.search(pat, rel):
                tracked.append((rel, '추적 중: ' + why))
    for pat, why in CONTENT_RULES:
        out = git(root, 'grep', '-l', '-E', pat.replace('\\s', '[[:space:]]'), 'HEAD', '--')
        for line in out.splitlines():
            rel = line.split(':', 1)[1] if ':' in line else line
            if not is_self(rel):
                tracked.append((rel, '추적 중 내용: ' + why))
    shallow = git(root, 'rev-parse', '--is-shallow-repository').strip() == 'true'
    paths = set(git(root, 'log', '--all', '--name-only', '--pretty=format:').split())
    for rel in sorted(paths):
        for pat, why in PATH_RULES:
            if re.search(pat, rel):
                hist.append((rel, '과거 커밋에 존재: ' + why))
    revs = git(root, 'rev-list', '--all').split()
    for pat, why in CONTENT_RULES:
        hit = 0
        for i in range(0, len(revs), 50):
            out = git(root, 'grep', '-l', '-E', pat.replace('\\s', '[[:space:]]'), *revs[i:i + 50], '--')
            hit += len({l.split(':', 1)[0] for l in out.splitlines() if ':' in l and not is_self(l.split(':', 1)[1])})
        if hit:
            hist.append(('(내용)', '%s — %d/%d개 커밋에 남아 있음' % (why, hit, len(revs))))
    return tracked, hist, shallow, len(revs)


if __name__ == '__main__':
    root = pathlib.Path(sys.argv[1]).resolve()
    bad = scan_tree(root) + scan_lyrics(root)
    print('[현재 파일] 문제 %d건' % len(bad))
    for r in bad[:200]:
        print('  ✗', *r)
    if '--git' in sys.argv and (root / '.git').exists():
        tracked, hist, shallow, n = scan_git(root)
        print('[Git 추적 파일] 문제 %d건' % len(tracked))
        for r in tracked[:200]:
            print('  ✗', *r)
        print('[Git 이력] 커밋 %d개 검사%s · 경로·내용 흔적 %d건' % (n, ' (얕은 복제 — 전체 이력 아님)' if shallow else '', len(hist)))
        for r in hist[:200]:
            print('  !', *r)
        if hist:
            print('  → 과거 이력의 파일은 이 도구가 지우지 않는다. 삭제가 필요하면 사용자가 결정한 뒤 git filter-repo 등으로 별도 진행.')
    sys.exit(1 if bad else 0)
