#!/usr/bin/env python3
"""기존(v4) 페이지 일괄 정리 — v5로 옮기기 전까지 공개 사이트에 바로 적용할 수 있는 최소 수정

1) '개인 열람용 · GitHub에 업로드하지 마세요' 배너 마크업 제거 (HTML)
2) site.css 의 .local-banner 규칙 제거
3) 'ORIGINAL ALBUM' 표기를 'STUDIO ALBUM'으로 통일 (HTML 원문)
4) site.js 의 지연 로딩 무력화(loading='eager') 를 'lazy'로 복원 (목록의 재킷만 해당)

사용:  python3 tools/legacy_cleanup.py <저장소 경로>            # 변경 예정 내용만 보고 (dry-run)
       python3 tools/legacy_cleanup.py <저장소 경로> --apply    # 실제 수정
수정 전 반드시 git 으로 커밋하거나 백업한다. 가사 등 본문 콘텐츠는 건드리지 않는다.
"""
import pathlib, re, sys

repo = pathlib.Path(sys.argv[1]); apply = '--apply' in sys.argv
total = {'banner': 0, 'label': 0, 'css': 0, 'js': 0}
for f in sorted(repo.rglob('*.html')):
    s = f.read_text(encoding='utf-8'); n = s
    n, a = re.subn(r'<div class="local-banner">[^<]*</div>', '', n)
    n, b = re.subn(r'ORIGINAL ALBUM', 'STUDIO ALBUM', n)
    total['banner'] += a; total['label'] += b
    if n != s:
        print(f'{f.relative_to(repo)}: 배너 {a}, 표기 {b}')
        if apply: f.write_text(n, encoding='utf-8')
css = repo / 'assets/site.css'
if css.exists():
    s = css.read_text(encoding='utf-8')
    n, c = re.subn(r'\.local-banner\{[^}]*\}', '', s); total['css'] = c
    if apply and c: css.write_text(n, encoding='utf-8')
js = repo / 'assets/site.js'
if js.exists():
    s = js.read_text(encoding='utf-8')
    n, d = re.subn(r"img\.loading='eager'", "img.loading=cover.closest('#album-list')?'lazy':'eager'", s); total['js'] = d
    if apply and d: js.write_text(n, encoding='utf-8')
print(('적용 완료' if apply else '미리보기(dry-run)'), total)
