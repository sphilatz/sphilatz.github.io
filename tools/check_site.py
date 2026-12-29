#!/usr/bin/env python3
"""정적 검사: 내부 링크·이미지 경로·앵커, 콘텐츠 보존(기존 페이지 대비)

사용:  python3 tools/check_site.py [기존 저장소 경로] [--lyrics-json 결과.json]
- 1) 사이트 안의 모든 HTML에서 상대 경로(href/src)가 실제 파일을 가리키는지, '#id' 앵커가 존재하는지 확인
- 2) 기존 저장소 경로를 주면, v5로 옮긴 음반 페이지의 문장 조각이 새 페이지에 모두 남아 있는지 확인
     (가사 블록·내부 안내 배너·목차 탭은 비교 대상에서 제외. 가사 상자 안의 작사·작곡 표기는 비교한다 — v5.4)
- 3) (v5.4) 가사 카드가 있는 빌드면 기존 페이지의 가사 줄(원문·발음·번역)·연 구분이 카드에 글자 그대로 남아 있는지 곡별로 대조
"""
import html, json, pathlib, re, sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

ROOT = pathlib.Path(__file__).resolve().parent.parent
HERE = ROOT                     # 데이터(data/lyrics) 위치 — 다른 빌드를 ROOT 로 바꿔 검사해도 원본 데이터를 본다
RUBY = re.compile(r'\{([^{}|]+)\|([^{}|]+)\}')
sys.path.insert(0, str(ROOT / 'tools'))
from migrate_album import normalize_legacy
SKIP = ('http://', 'https://', 'mailto:', 'data:', 'javascript:')


def _allowed_hashes():
    out = {'all', 'studio', 'special', 'cyclehit', 'ep', 'other', 'singles', 'live-video', 'live', 'compilation'}
    for p in (ROOT / 'data').glob('*-discography.json'):
        try:
            for c in json.loads(p.read_text(encoding='utf-8')).get('categories', []):
                if c.get('id'):
                    out.add(c['id'])
        except Exception:
            pass
    return out


def links():
    bad = []
    ok_hashes = _allowed_hashes()
    html_files = [f for f in sorted(ROOT.rglob('*.html')) if '_private' not in f.parts]
    ids_by_file = {}
    for f in html_files:
        s = f.read_text(encoding='utf-8')
        raw_ids = re.findall(r'\sid="([^"]+)"', s)
        seen_ids = set()
        for i in raw_ids:
            if i in seen_ids:
                bad.append((str(f.relative_to(ROOT)), '#' + i, '중복 ID'))
            seen_ids.add(i)
        ids_by_file[f.resolve()] = seen_ids
    for f in html_files:
        s = f.read_text(encoding='utf-8')
        ids = ids_by_file[f.resolve()]
        for attr, url in re.findall(r'\s(href|src)="([^"]+)"', s):
            if url.startswith(SKIP) or '${' in url or url.startswith('{'):
                continue
            if url.startswith('#'):
                if len(url) > 1 and url[1:] not in ids and url[1:] not in ok_hashes:
                    bad.append((str(f.relative_to(ROOT)), url, '앵커 없음'))
                continue
            parts = url.split('#', 1)
            path = parts[0].split('?')[0]
            frag = parts[1] if len(parts) > 1 else ''
            base = ROOT if path.startswith('/') else f.parent   # 404.html은 루트 기준 절대경로 사용
            target = (base / path.lstrip('/')).resolve() if path else f.resolve()
            if path and not target.exists():
                bad.append((str(f.relative_to(ROOT)), url, '파일 없음'))
                continue
            if frag and target in ids_by_file:
                trel = target.relative_to(ROOT).as_posix()
                if frag not in ids_by_file[target] and not (trel.endswith('/discography/index.html') and frag in ok_hashes):
                    bad.append((str(f.relative_to(ROOT)), url, '교차 페이지 앵커 없음'))
    return bad


def segments(s):
    s = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', s, flags=re.S)
    return [re.sub(r'\s+', ' ', html.unescape(t)).strip() for t in re.split(r'<[^>]+>', s)]


def parse_new_credit(text):
    """v5.5 크레딧 줄('작사·작곡 A · 편곡 B & C') → {역할: [이름…]}"""
    out = {}
    lab = {'작사': 'lyrics', '작곡': 'music', '편곡': 'arrangement', '오케스트레이션': 'orchestration'}
    for part in re.split(r'\s+·\s+', html.unescape(re.sub(r'<[^>]+>', '', text)).strip()):
        m = re.match(r'(작사·작곡|작사|작곡|편곡|오케스트레이션)\s+(.*)$', part.strip())
        if not m:
            continue
        names = [n.strip() for n in m.group(2).split(' & ') if n.strip()]
        if m.group(1) == '작사·작곡':
            out['lyrics'] = out['music'] = names
        else:
            out[lab[m.group(1)]] = names
    return out


def credits_preserved(old_main, new):
    """기존 페이지의 곡별 크레딧(작사·작곡·편곡 표기)이 새 페이지 크레딧 줄에 같은 이름으로 남아 있는지(v5.5: 형식 통일 후 역할·이름 단위 대조).
    반환: 누락·불일치 설명 목록"""
    from credits_build import parse_credit
    bad = []
    newart = dict(re.findall(r'<article class="song" id="(track-\d+)"(.*?)</article>', new, re.S))
    for aid, inner in re.findall(r'<article class="song" id="(track-\d+)">(.*?)</article>', old_main, re.S):
        olds = re.findall(r'<p class="muted"[^>]*>\s*((?:작사|연주곡)[^<]*?)\s*</p>', inner) + re.findall(r'<div class="song-credit">(.*?)</div>', inner, re.S)
        if not olds:
            continue
        na = newart.get(aid, '')
        nc = {}
        for c in re.findall(r'<div class="song-credit">(.*?)</div>', na, re.S):
            nc.update(parse_new_credit(c))
        for o in olds:
            d, flags = parse_credit(o)
            for role, names in d.items():
                if nc.get(role) != names:
                    bad.append('크레딧 %s %s: 기존 %s / 새 %s' % (aid, role, names, nc.get(role)))
            for fl in flags:
                if fl not in re.sub(r'<[^>]+>', '', na):
                    bad.append('크레딧 %s 표시 「%s」 없음' % (aid, fl))
    return bad


def preserved(repo):
    out = {}
    for f in sorted((ROOT / 'spitz/albums').glob('*/index.html')):
        slug = f.parent.name
        if not (pathlib.Path(repo) / 'spitz/albums' / slug / 'index.html').exists():
            continue   # v5.6: 기존 페이지가 없는 새 음반(비정규 13종)은 보존 대조 대상이 아니다
        old = (pathlib.Path(repo) / 'spitz/albums' / slug / 'index.html').read_text(encoding='utf-8')
        old, _ = normalize_legacy(slug, old)   # v5.3: 공개용 문구 정리 규칙을 적용한 뒤 비교(규칙 적용 내역은 따로 보고)
        main = old.split('<main', 1)[1].split('</main>')[0]
        newraw = f.read_text(encoding='utf-8')
        # v5.5: 곡별 크레딧은 형식을 통일했으므로 글자 대조 대신 역할·이름 단위로 대조한다(credits_preserved)
        cred_bad = credits_preserved(main, newraw)
        main = re.sub(r'<p class="muted"[^>]*>\s*(?:작사|연주곡)[^<]*</p>|<div class="song-credit">.*?</div>', ' ', main, flags=re.S)
        main = re.sub(r'<details class="lyrics">.*?</details>|<pre class="lyric".*?</pre>|<nav class="tabs">.*?</nav>|<div class="local-banner">.*?</div>', ' ', main, flags=re.S)
        new = re.sub(r'</?span(\s+lang="ja")?>', '', newraw)  # 일본어 표시용 인라인 span은 비교 전에 제거
        new_txt = re.sub(r'\s+', ' ', ' '.join(segments(new)))
        new_txt += ' ' + re.sub(r'\s+', ' ', html.unescape(re.sub(r'<a\b[^>]*>|</a>', '', new)))  # 참고 번호가 링크로 바뀐 경우([6], [7])
        miss = [t for t in (re.sub(r'^•\s*', '', x) for x in segments(main)) if len(t) > 1 and t not in new_txt and not t.startswith('class=')
                and not re.fullmatch(r'(TRACK \d+|←.*|.*→|\[\d+\]|ORIGINAL ALBUM.*|STUDIO ALBUM / \d+|곡명|SPITZ / .*)', t)]
        miss = [t for t in miss if t not in new_txt] + cred_bad
        out[slug] = miss
    return out


def lyrics_preserved(repo):
    """(가사 카드가 있는 빌드) v5.5 — 기존 페이지 가사가 지켜졌는지 세 가지로 본다.
      ① 원문·연 구분: 카드의 일본어 원문과 연 구성이 기존 페이지와 글자 그대로 같다
      ② 최종판 표시: 카드의 발음·번역이 데이터의 표시 판본(최종 통합판, data/lyrics/<artist>/<slug>.json 의 stanzas)과 같다
      ③ 원본 보관: 데이터의 사이트판(alt.site.lines)이 기존 페이지의 원문·발음·번역과 글자 그대로 같다
    곡별 [기존 줄 수, 카드 줄 수, 세 가지 모두 일치(카드 없음 → None), ①, ②, ③]"""
    clean = lambda x: html.unescape(re.sub(r'<[^>]+>', '', x)).strip()

    def part(p_, rx):
        m = re.search(rx, p_, re.S)
        return clean(m.group(1)) if m else ''
    data_dir = HERE / 'data/lyrics/spitz'
    out = {}
    for f in sorted((ROOT / 'spitz/albums').glob('*/index.html')):
        slug = f.parent.name
        if not (pathlib.Path(repo) / 'spitz/albums' / slug / 'index.html').exists():
            continue   # v5.6: 기존 페이지가 없는 새 음반(비정규 13종)은 보존 대조 대상이 아니다
        old = (pathlib.Path(repo) / 'spitz/albums' / slug / 'index.html').read_text(encoding='utf-8')
        new = f.read_text(encoding='utf-8')
        dfile = data_dir / (slug + '.json')
        drec = {t['track']: t for t in json.loads(dfile.read_text(encoding='utf-8'))['tracks']} if dfile.exists() else {}
        for aid, inner in re.findall(r'<article class="song" id="(track-\d+)">(.*?)</article>', old, re.S):
            o = [[[part(p_, r'<b[^>]*>(.*?)</b>'), part(p_, r'<small[^>]*>(.*?)</small>'), part(p_, r'<span class="translation">(.*?)</span>')]
                  for p_ in re.findall(r'<p>(.*?)</p>', v, re.S)] for v in re.findall(r'<div class="verse">(.*?)</div>', inner, re.S)]
            o = [st for st in o if st]
            if not o:
                continue
            t = drec.get(aid) or {}
            if not drec:
                kept = None                       # 공개용 빌드처럼 가사 데이터가 없는 곳
            elif t.get('alt', {}).get('site'):
                kept = t['alt']['site']['lines'] == [l for st in o for l in st]
            else:
                kept = t.get('stanzas') == o
            card = re.search(r'<section class="lyrics(?:\s+[^"]*)?" id="lyrics-%s".*?<div class="lyrics-body"[^>]*>(.*?)</div>(?:<div class="lyrics-notice-bar"[^>]*>.*?</div>)?</section>' % aid, new, re.S)
            if not card:
                out[(slug, aid)] = [sum(map(len, o)), 0, None, None, None, kept]
                continue
            n = [[[part(l, r'<span class="o"[^>]*>(.*?)</span><span class="r">'), part(l, r'<span class="r">(.*?)</span><span class="k">'), part(l, r'<span class="k">(.*?)</span>$')]
                  for l in re.findall(r'<p class="ln"[^>]*>(.*?)</p>', st, re.S)] for st in re.findall(r'<div class="stanza">(.*?)</div>', card.group(1), re.S)]
            ja_ok = [[l[0] for l in st] for st in o] == [[l[0] for l in st] for st in n]
            if drec:
                fin = [[[RUBY.sub(r'\1', l[0]), l[1], l[2]] for l in st] for st in t.get('stanzas', [])]
                fin_ok = [[l[1:] for l in st] for st in n] == [[l[1:] for l in st] for st in fin]
                all_ok = bool(ja_ok and fin_ok and kept)
            else:
                fin_ok = None
                all_ok = bool(ja_ok)
            out[(slug, aid)] = [sum(map(len, o)), sum(map(len, n)), all_ok, ja_ok, fin_ok, kept]
    return out

def editorial_html_check():
    """AG-06 R1 공개 렌더링 HTML·JS 편집 표준 회귀 검사:
    - 공개 본문(참고문헌 외부 원제 제외) 및 assets/data/*.js에서 U+FF5E(～) 0건
    - 지정 곡명(everybody goes / 花 －Memento-Mori－) 비표준 표기 0건"""
    EG_STD = 'everybody goes \uff0d秩序のない現代にドロップキック\uff0d'
    HANA_STD = '花 \uff0dMemento-Mori\uff0d'
    bad = []
    src_sec_re = re.compile(r'<section\b[^>]*\bid="sources"[^>]*>.*?</section>', re.S)
    lyr_sec_re = re.compile(r'<section\b[^>]*\bclass="lyrics(?:\s+[^"]*)?"[^>]*>.*?</section>', re.S)
    tag_strip = re.compile(r'<[^>]+>')
    eg_re = re.compile(r'everybody\s+goes[^\n"<>\r「」]{0,45}', re.I)
    hana_re = re.compile(r'花[^\n"<>\r「」]{0,25}m[eé]mento[\s\-－—―–]*mori[^\n"<>\r「」]{0,6}', re.I)
    wave_sub_nospace_re = re.compile(r'(?:Pink|夏が終わる|HERO|HOPE|大抽選会|シーソーゲーム|【es】|Round About|思春期の夏|ありふれたLove Story|風)\u301c')
    wave_sub_innerspace_re = re.compile(r'\u301c\s+FINAL IN TOKYO DOME\s+\u301c')
    for f in sorted(ROOT.rglob('*')):
        if not f.is_file() or '_private' in f.parts:
            continue
        rel = f.relative_to(ROOT).as_posix()
        if f.suffix == '.html':
            raw = f.read_text(encoding='utf-8', errors='ignore')
            # 참고문헌(sources)·가사 원문(lyrics) 섹션 및 외부 참조 목록(references 페이지)은 원문 보존 영역이므로 제외
            body = lyr_sec_re.sub('', src_sec_re.sub('', raw))
            if rel.endswith('/references/index.html'):
                continue
            inline_strip = re.compile(r'</?(?:span|b|strong|em|i|a|small|code|ruby|rt|rp)\b[^>]*>', re.I)
            plain = html.unescape(tag_strip.sub('\n', inline_strip.sub('', body)))
            if '\uff5e' in plain or '\u223c' in plain or '\u3030' in plain:
                bad.append((rel, '비표준 물결표(U+FF5E 등) 발견'))
            for m in wave_sub_nospace_re.finditer(plain):
                bad.append((rel, '波ダッシュ 부제목 공백 누락: ' + m.group(0)))
            for m in wave_sub_innerspace_re.finditer(plain):
                bad.append((rel, '波ダッシュ 부제목 내부 공백: ' + m.group(0)))
            for m in eg_re.finditer(plain):
                s = m.group(0)
                if not s.startswith(EG_STD):
                    bad.append((rel, '지정 곡명 불일치(EG): ' + s[:50]))
            for m in hana_re.finditer(plain):
                s = m.group(0)
                if not s.startswith(HANA_STD):
                    bad.append((rel, '지정 곡명 불일치(HANA): ' + s[:40]))
        elif rel.startswith('assets/data/') and f.suffix == '.js':
            txt = f.read_text(encoding='utf-8', errors='ignore')
            if '\uff5e' in txt or '\u223c' in txt or '\u3030' in txt:
                bad.append((rel, 'JS 데이터 내 비표준 물결표(U+FF5E 등) 발견'))
            for m in wave_sub_nospace_re.finditer(txt):
                bad.append((rel, 'JS 데이터 波ダッシュ 부제목 공백 누락: ' + m.group(0)))
    return bad


if __name__ == '__main__':
    if '--root' in sys.argv:
        ROOT = pathlib.Path(sys.argv[sys.argv.index('--root') + 1]).resolve()
    b = links()
    print('링크·이미지·앵커 오류: %d건' % len(b))
    for x in b:
        print('  ', *x)
    has_err = bool(b)
    ed_bad = editorial_html_check()
    print('편집 표준(지정 곡명·波ダッシュ) 오류: %d건' % len(ed_bad))
    for x in ed_bad[:10]:
        print('  ', *x)
    if ed_bad:
        has_err = True
    repo_arg = next((a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith('--') and sys.argv[i - 1] not in ('--lyrics-json', '--root')), None)
    if repo_arg:
        for slug, miss in preserved(repo_arg).items():
            print('콘텐츠 보존 %-22s 누락 조각 %d개' % (slug, len(miss)), ('· ' + ' | '.join(miss[:6])) if miss else '')
            if miss:
                has_err = True
        lp = lyrics_preserved(repo_arg)
        shown = {k: v for k, v in lp.items() if v[2] is not None}
        bad = [k for k, v in shown.items() if not v[2]]
        if bad:
            has_err = True
        print('가사 원본 보존(기존 페이지 → 카드): 기존 가사 %d곡 · 카드 표시 %d곡 · 글자·연 일치 %d곡 · 불일치 %d곡 · 카드 없음 %d곡(공개용은 권한 확인 전까지 정상)'
              % (len(lp), len(shown), len(shown) - len(bad), len(bad), len(lp) - len(shown)), bad[:5])
        if '--lyrics-json' in sys.argv:
            pathlib.Path(sys.argv[sys.argv.index('--lyrics-json') + 1]).write_text(json.dumps({'%s/%s' % k: v for k, v in lp.items()}, ensure_ascii=False), encoding='utf-8', newline='\n')
    sys.exit(1 if has_err else 0)
