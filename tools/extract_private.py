#!/usr/bin/env python3
"""공개 권한 확인이 필요한 가사·발음·번역을 기존 페이지에서 비공개 폴더로 옮겨 보존한다.

사용:  python3 tools/extract_private.py <기존 저장소 경로> [slug ...]
출력:  _private/lyrics/<slug>.js   (.gitignore 대상 — 공개 저장소에 올리지 않는다)

로컬에서만 확인:  spitz/albums/<slug>/index.html?private  로 열면 가사 표가 나타난다.
원본 HTML은 수정하지 않는다. 표준 라이브러리만 사용한다.
"""
import html, json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent.parent


def clean(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s)).strip()


def extract(repo, slug):
    src = (pathlib.Path(repo) / 'spitz/albums' / slug / 'index.html').read_text(encoding='utf-8')
    songs = {}
    for aid, inner in re.findall(r'<article class="song" id="(track-\d+)">(.*?)</article>', src, re.S):
        st = []
        for v in re.findall(r'<div class="verse">(.*?)</div>', inner, re.S):
            lines = re.findall(r'<p>(.*?)</p>', v, re.S)
            st.append([[clean(re.search(r'<b[^>]*>(.*?)</b>', l, re.S).group(1)) if '<b' in l else '',
                        clean((re.search(r'<small[^>]*>(.*?)</small>', l, re.S) or re.search('()', '')).group(1)),
                        clean((re.search(r'<span class="translation">(.*?)</span>', l, re.S) or re.search('()', '')).group(1))] for l in lines])
        pre = re.search(r'<pre class="lyric"[^>]*>(.*?)</pre>', inner, re.S)
        if pre and not st:
            st = [[[l, '', ''] for l in clean(pre.group(1)).splitlines() if l.strip()]]
        if st:
            songs[aid] = st
    out = HERE / '_private/lyrics' / (slug + '.js')
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text('/* 비공개: 공개 권한 확인 전 가사·발음·번역. 공개 저장소에 올리지 않는다. */\n'
                   'window.SPHILATZ_LYRICS=window.SPHILATZ_LYRICS||{};\nwindow.SPHILATZ_LYRICS[%s]=%s;\n'
                   % (json.dumps(slug), json.dumps(songs, ensure_ascii=False)), encoding='utf-8')
    return slug, len(songs), sum(len(l) for s in songs.values() for l in s)


if __name__ == '__main__':
    repo = sys.argv[1]
    slugs = sys.argv[2:] or [p.parent.name for p in sorted((pathlib.Path(repo) / 'spitz/albums').glob('*/index.html'))]
    for s in slugs:
        print('%s: %d곡, %d행' % extract(repo, s))
