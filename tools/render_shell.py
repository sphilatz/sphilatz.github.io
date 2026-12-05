#!/usr/bin/env python3
"""메인·디스코그래피·컴포넌트 시트 페이지 생성 (공통 머리말·헤더·푸터는 migrate_album.py와 공유)

사용:  python3 tools/render_shell.py [--out <출력 루트>]
"""
import argparse, html, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import migrate_album as M
import lyrics_render as LR

HERE = M.HERE
LIVE = M.SITE


def head(R, extra=''):
    # 추가 데이터 스크립트는 sphilatz.js보다 먼저 와야 한다 (defer는 문서 순서대로 실행)
    h = M.HEAD.format(R=R)
    if extra:
        js = '<script defer src="%sassets/v5/sphilatz.js"></script>' % R
        assert js in h
        h = h.replace(js, extra.strip() + '\n' + js)
    return h


def home(R=''):
    return M.mark_ja(f'''<!DOCTYPE html>
<html lang="ko" data-root="" data-album="kettle">
<head>
{head(R, chr(10) + '<script defer src="assets/data/artists.js"></script>')}
<title>SPHILATZ MUSIC ARCHIVE</title>
<meta name="description" content="스핏츠를 중심으로 음반·수록곡·제작 이야기를 한국어로 기록하는 음악 아카이브.">
<meta property="og:title" content="SPHILATZ MUSIC ARCHIVE"><meta property="og:type" content="website">
<meta property="og:description" content="스핏츠를 중심으로 음반·수록곡·제작 이야기를 한국어로 기록하는 음악 아카이브.">
</head>
<body>
{M.header(R, 'home')}
<main id="main">
<section class="feature" aria-labelledby="feature-title"><div class="wrap">
  <a class="cover cover--hero" href="spitz/albums/kettle/index.html" tabindex="-1" aria-hidden="true"><img src="assets/covers/spitz/studio-18@800.jpg" alt="" width="800" height="800" fetchpriority="high"></a>
  <div>
    <p class="eyebrow">최근 정리한 음반 · スピッツ 18th Studio Album · 2026.11.25</p>
    <h1 id="feature-title" lang="en">kettle</h1>
    <p class="desc">주전자를 손의 힘으로 띄운 재킷 한 장에서 시작된 열여덟 번째 정규 앨범. 13곡의 기록과 발매 사양, 2027년 투어 일정을 정리했습니다.</p>
    <div class="actions"><a class="btn btn--solid" href="spitz/albums/kettle/index.html">앨범 페이지 열기</a><a class="btn" href="spitz/index.html">전체 디스코그래피</a></div>
  </div>
</div></section>

<section class="section wrap" aria-labelledby="h-cats">
  <div class="section-head"><h2 id="h-cats">スピッツ — Discography</h2><a class="meta" href="spitz/index.html">전체 보기 →</a></div>
  <div class="cats" id="cats"><noscript><a class="cat" href="spitz/index.html">Studio Albums · Special Albums · CYCLE HIT · EPs &amp; Mini Albums · Other Releases · Singles</a></noscript></div>
</section>

<section class="section wrap" aria-labelledby="h-shelf">
  <div class="section-head"><h2 id="h-shelf">Studio Albums</h2><div class="shelf-ctrl"><button type="button" data-shelf="-1" aria-label="이전 음반 보기">←</button><button type="button" data-shelf="1" aria-label="다음 음반 보기">→</button></div></div>
  <div class="shelf" id="shelf" tabindex="0" aria-label="정규 앨범 선반 (가로 스크롤)"></div>
</section>

<section class="section wrap" aria-labelledby="h-artists">
  <div class="section-head"><h2 id="h-artists">Artists</h2></div>
  <ul class="artists" id="artists"><noscript><li><a href="spitz/index.html"><b>スピッツ</b><span class="status">디스코그래피 보기 →</span></a></li></noscript></ul>
</section>

<section class="section wrap" id="about" aria-labelledby="h-about">
  <div class="section-head"><h2 id="h-about">About</h2></div>
  <div class="about"><p>좋아하는 음악을 기록하고 한국어로 소개하는 음악 아카이브입니다. スピッツ부터 시작해 Mr.Children, back number, あいみょん으로 넓혀 갈 예정입니다.</p>
  <p>음반 정보와 독자적인 해설을 중심으로 구성하며, 모든 내용에 출처를 밝힙니다.</p></div>
</section>
</main>
{M.FOOTER}
</body>
</html>
''')


def discography(R='../'):
    data = json.loads((HERE / 'data/spitz-discography.json').read_text(encoding='utf-8'))
    studio = sorted([w for w in data['works'] if w['category'] == 'studio'], key=lambda w: w['seq'])
    # v5.3: 로컬 v5 페이지는 상대 경로, 아직 옮기지 않은 페이지만 기존 사이트 주소
    nos = ''.join(f'<li><a href="{("../" + w["page"]) if w.get("pageStatus") == "v5" else LIVE + w["page"]}">{html.escape(w["title"])}</a> ({w["date"][:4]})</li>' for w in studio)
    # v5.6: 스크립트가 없어도 비정규 음반·싱글 상세 페이지에 갈 수 있도록 분류별 목록을 함께 둔다
    cats = sorted([c for c in data['categories'] if c['enabled'] and c['id'] not in ('studio', 'singles')], key=lambda c: c['order'])
    for c in cats:
        ws = sorted([w for w in data['works'] if w['category'] == c['id'] and w.get('pageStatus') == 'v5'], key=lambda w: w['date'])
        if ws:
            nos += '</ol><h2>%s</h2><ol>' % html.escape(c['label']) + ''.join(f'<li><a href="../{w["page"]}">{html.escape(w["title"])}</a> ({w["date"][:4]})</li>' for w in ws)
    sp = HERE / 'data/singles/spitz.json'
    if sp.exists():
        nos += '</ol><h2>Singles</h2><ol>' + ''.join(f'<li><a href="singles/{x["id"]}/index.html">{html.escape(x["title"])}</a> ({x["date"][:4]})</li>' for x in json.loads(sp.read_text(encoding='utf-8'))['singles'])
    grid = '<svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><rect x="1" y="1" width="6" height="6" rx="1"/><rect x="9" y="1" width="6" height="6" rx="1"/><rect x="1" y="9" width="6" height="6" rx="1"/><rect x="9" y="9" width="6" height="6" rx="1"/></svg>'
    lst = '<svg viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><rect x="1" y="2" width="14" height="2" rx="1"/><rect x="1" y="7" width="14" height="2" rx="1"/><rect x="1" y="12" width="14" height="2" rx="1"/></svg>'
    return M.mark_ja(f'''<!DOCTYPE html>
<html lang="ko" data-root="../">
<head>
{head(R)}
<title>スピッツ — Discography | SPHILATZ MUSIC ARCHIVE</title>
<meta name="description" content="스핏츠 디스코그래피 — Studio Albums, Special Albums, CYCLE HIT, EPs &amp; Mini Albums, Other Releases, Singles. 앨범명·수록곡 검색, 카테고리별·발매순 보기.">
<meta property="og:title" content="スピッツ — Discography | SPHILATZ MUSIC ARCHIVE"><meta property="og:type" content="website">
</head>
<body>
{M.header(R, 'spitz')}
<main id="main">
<header class="artist-head wrap">
  <p class="eyebrow">Artist Archive</p>
  <h1>スピッツ <span class="muted" style="font-weight:400;font-size:.55em"><span lang="en">Spitz</span> · 스핏츠</span></h1>
  <p>1987년 결성 · 1991년 3월 25일 메이저 데뷔</p>
  <ul class="disco-stats" id="disco-stats" aria-label="수록 현황"></ul>
</header>
<div class="disco-bar"><div class="wrap">
  <nav class="chip-row" id="disco-cats" aria-label="음반 카테고리"></nav>
  <input class="field" id="disco-q" type="search" placeholder="앨범명 · 수록곡 · 연도 검색" aria-label="앨범명, 수록곡명, 연도로 검색" autocomplete="off">
  <div class="opts">
    <div class="seg" role="group" aria-label="배열 방식"><button type="button" data-arrange="grouped" title="카테고리별로 나누어 보기">카테고리별</button><button type="button" data-arrange="chrono" title="카테고리 구분 없이 하나의 목록">발매순 통합</button></div>
    <div class="seg" role="group" aria-label="정렬"><button type="button" data-sort="new">최신순</button><button type="button" data-sort="old">오래된순</button></div>
    <div class="seg" role="group" aria-label="표시 방식"><button type="button" data-view="grid" aria-label="재킷 보기">{grid}재킷</button><button type="button" data-view="list" aria-label="목록 보기">{lst}목록</button></div>
  </div>
  <span class="count" id="disco-count" aria-live="polite"></span>
</div></div>
<div class="wrap" id="disco"><div id="disco-out"><noscript><h2>Studio Albums</h2><ol>{nos}</ol><p>자바스크립트를 켜면 전체 카테고리·검색·보기 전환을 사용할 수 있습니다.</p></noscript></div></div>
</main>
{M.FOOTER}
</body>
</html>
''')


DEMO_LYRICS = [  # 견본 문장 — 실제 가사가 아님
    [['{朝|あさ}の{光|ひかり}がカーテンを{揺|ゆ}らす', '아사노 히카리가 카아텐오 유라스', '아침 햇살이 커튼을 흔들어'],
     ['まだ名前のない歌を口ずさむ', '마다 나마에노 나이 우타오 쿠치즈사무', '아직 이름 없는 노래를 흥얼거려']],
    [['これは見本の文章で、実際の歌詞ではありません', '코레와 미혼노 분쇼오데 짓사이노 카시데와 아리마센', '이것은 견본 문장이며 실제 가사가 아닙니다'],
     ['長い一行が画面の幅を超えたときにどのように折り返されるかを確かめるための見本の文です',
      '나가이 이치교오가 가멘노 하바오 코에타 토키니 도노 요오니 오리카에사레루카오 타시카메루 타메노 미혼노 분데스',
      '긴 한 줄이 화면 폭을 넘을 때 어떻게 줄바꿈되는지 확인하기 위한 견본 문장입니다']],
]


def components(R='../'):
    data = json.loads((HERE / 'data/spitz-discography.json').read_text(encoding='utf-8'))
    sw = ''.join(f'<li data-album="{w["id"]}"><span class="sw" style="background:var(--al)"></span><span class="sw" style="background:var(--al-bg);outline:1px solid var(--al-line)"></span><span class="sw" style="background:var(--al-ink)"></span><span>{html.escape(w["title"])}</span><small>{ {"legacy":"","auto":" · 자동","manual":" · 수동 보정"}[w.get("themeSource","legacy")] }</small></li>'
                 for w in data['works'] if w['category'] != 'collection')
    return M.mark_ja(f'''<!DOCTYPE html>
<html lang="ko" data-root="../" data-album="kettle" data-demo="components">
<head>
{head(R)}
<title>컴포넌트 시트 | SPHILATZ Design System v5.4</title>
<meta name="robots" content="noindex">
<style>.sheet h2{{font-size:var(--fs-xl);margin:var(--sp-7) 0 var(--sp-4)}}.row{{display:flex;flex-wrap:wrap;gap:12px;align-items:center}}
.sw{{display:inline-block;width:22px;height:22px;border-radius:5px;vertical-align:middle;margin-right:4px}}.swatches{{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:8px 16px;font-size:var(--fs-sm)}}
.swatches li{{display:flex;align-items:center;gap:2px;padding:6px 8px;border-radius:8px;background:var(--al-bg)}}.swatches li>span:not(.sw){{margin-left:8px}}.swatches small{{color:var(--muted);margin-left:4px}}
.scale p{{margin:0 0 10px}}.fonttest td,.fonttest th{{padding:8px 10px;border-bottom:1px solid var(--al-line);text-align:left;vertical-align:top}}.fonttest th{{font-weight:400;color:var(--muted);white-space:nowrap}}</style>
</head>
<body>
{M.header(R, '')}
<main id="main" class="wrap sheet">
<header class="artist-head"><p class="eyebrow">Design System v5.4</p><h1>컴포넌트 시트</h1><p>실제 CSS·JS로 그린 공통 컴포넌트입니다. 이 페이지의 가사 카드 문장은 견본이며 실제 가사가 아닙니다.</p></header>

<h2>글꼴 체계 — 한국어 맑은 고딕 · 日本語 Meiryo · English &amp; 0123456789 Verdana</h2>
<table class="fonttest" id="fonttest"><tbody>
<tr><th>한국어</th><td data-font-sample="ko">음반 기본 정보와 곡별 해설을 정리했습니다.</td></tr>
<tr><th>일본어</th><td data-font-sample="ja" lang="ja">見知らぬ糸 · ちっちゃな無敵 · 草野正宗</td></tr>
<tr><th>영문·숫자</th><td data-font-sample="en">Studio Album 18 · 2026.11.25 · 47:51 · UPCH-2302</td></tr>
<tr><th>혼용 1</th><td>17th Studio Album 「ひみつスタジオ」</td></tr>
<tr><th>혼용 2</th><td>スピッツ — Discography</td></tr>
<tr><th>혼용 3</th><td>18th Studio Album 「kettle」</td></tr>
<tr><th>혼용 4</th><td><span lang="ja">ハチミツ</span> 30th Anniversary Edition</td></tr>
<tr><th>혼용 5</th><td>草野正宗의 작사·작곡</td></tr>
<tr><th>혼용 6</th><td>Liner Voice+ 제작 비화</td></tr>
<tr><th>전각 문자</th><td lang="ja">「空も飛べるはず」（１９９４）・ＣＤ</td></tr>
<tr><th>굵기·기울임</th><td>Regular · <b>Bold 굵게</b> · <i>Italic 기울임</i> · <b><i>Bold Italic</i></b> · <i lang="ja">イタリック</i></td></tr>
</tbody></table>
<p class="muted" style="font-size:var(--fs-xs)">맑은 고딕에는 기울임꼴이 없어 한글은 브라우저가 기울여 그립니다. 기울임은 영문 위주로 씁니다.</p>

<h2>크기 체계</h2>
<div class="scale">
<p style="font-size:var(--fs-3xl);font-weight:700;line-height:1.1">見知らぬ糸 · kettle</p>
<p style="font-size:var(--fs-2xl);font-weight:700">아티스트 제목 Display</p>
<p style="font-size:var(--fs-xl);font-weight:700">섹션 제목 23</p>
<p style="font-size:var(--fs-lg);font-weight:700">소제목 18</p>
<p class="lead">리드 문단 17–19px, 줄간격 1.8. 한국어·日本語·English가 한 줄에 섞여도 같은 고딕 계열로 이어지도록 합니다.</p>
<div class="prose"><p>장문 본문 — 17px / 1.85, 한 줄 최대 700px. 「ちっちゃな無敵」 같은 일본어는 Meiryo, 2026 같은 숫자는 Verdana로 표시되고 문장의 나머지는 맑은 고딕을 씁니다. 명조체는 쓰지 않습니다.</p></div>
<p>UI·정보 표 — 15–16px. スピッツ · <span class="num">2026.11.25</span> · 47:51</p>
<p class="eyebrow">보조 라벨 13px — 대문자·넓은 자간을 쓰지 않음</p>
</div>

<h2>음반 테마 토큰 <small class="muted">accent · page bg · ink (대비 4.5:1 이상 자동 보정)</small></h2>
<ul class="swatches">{sw}</ul>

<h2>버튼 · 칩 · 배지</h2>
<div class="row"><a class="btn btn--solid" href="#">앨범 페이지 열기</a><a class="btn" href="#">전체 디스코그래피</a>
<span class="chip-row"><button class="chip" aria-pressed="true" type="button">All<span class="count">31</span></button><button class="chip" aria-pressed="false" type="button">EPs &amp; Mini Albums<span class="count">3</span></button></span>
<span class="seg"><button type="button" aria-pressed="true">카테고리별</button><button type="button" aria-pressed="false">발매순 통합</button></span>
<span class="badge">MV</span><span class="badge badge--line">Studio Album</span><span class="badge badge--draft">연구 초안</span><span class="verify">원음 확인 필요</span></div>

<h2>재킷 전환 (30주년 기념반)</h2>
<div data-album="sora-no-tobikata" style="max-width:320px"><figure class="cover-stack" data-cover-switch style="margin:0">
<div class="cover cover--hero"><img src="../assets/covers/spitz/studio-05.jpg" alt="空の飛び方 앨범 재킷" width="480" height="480"></div>
<div class="chip-row" role="group" aria-label="재킷 전환" style="margin-top:12px"><button class="chip" type="button" aria-pressed="true" data-cover-src="../assets/covers/spitz/studio-05.jpg" data-cover-caption="오리지널 · 1994">오리지널 1994</button><button class="chip" type="button" aria-pressed="false" data-cover-src="../assets/covers/spitz/sora-no-tobikata-30th.jpg" data-cover-caption="30th Anniversary Edition · 2024.09.18">30th Anniversary Edition</button></div>
<figcaption>오리지널 · 1994</figcaption></figure></div>

<h2>가사 카드 <small class="muted">사이트 공통 컴포넌트 · 아래 문장은 견본이며 실제 가사가 아닙니다</small></h2>
<p class="muted" style="font-size:var(--fs-sm)">곡마다 일본어 원문 · 한글 발음 · 한국어 번역을 한 줄 묶음으로 보여 줍니다. 위쪽 버튼으로 항목을 끄고 켤 수 있고(최소 한 항목은 표시), 설정은 모든 곡·앨범에 함께 적용되며 다음 방문에도 유지됩니다. 후리가나는 원문에 <code>{{漢字|かんじ}}</code>로 적힌 경우에만 표시합니다. 공개용 빌드는 공개 권한이 확인된 곡에만 카드를 넣습니다.</p>
<div class="song-body"><!--LYRICS:demo--></div>

<h2>인용 · 멤버 발언</h2>
<div class="prose"><figure class="pullquote"><blockquote>인용문은 본문 흐름 안에서 한 번만, 왼쪽 선과 굵은 글씨로 구분합니다.</blockquote><figcaption>발언자 — 자료 · 줄 번호</figcaption></figure></div>
<div class="voices"><div class="voice"><span class="av" lang="ja" aria-hidden="true">草</span><div><p>멤버 발언은 요약임을 밝히고, 근거 위치를 아래에 둡니다.</p><span class="src">쿠사노 마사무네 (Vo, G) · 자료 103–125</span></div></div></div>

<h2>정보 표 · 데이터 표</h2>
<table class="info-table"><tr><th scope="row">발매일</th><td>2026.11.25</td></tr><tr><th scope="row">프로듀서</th><td>스핏츠 · 카메다 세이지</td></tr></table>
<div class="table-wrap" style="margin-top:24px"><table class="data-table stack"><caption>발매 사양 (예시)</caption><thead><tr><th scope="col">구분</th><th scope="col">구성</th><th scope="col">품번</th><th scope="col" class="r">가격</th></tr></thead>
<tbody><tr><td data-l="구분">통상반</td><td data-l="구성">CD</td><td data-l="품번" class="num">UPCH-2302</td><td data-l="가격" class="r num">¥3,630</td></tr></tbody></table></div>

<h2>장문 해설 컴포넌트 <small class="muted">제작 이야기 · 참조 번호 · 곡별 제작 비화 · 이어지는 이야기 · 공식 영상</small></h2>
<p class="muted" style="font-size:var(--fs-sm)">긴 음반 해설을 읽기 쉽게 나누는 요소입니다. 아래 문장은 모두 예시입니다.</p>
<h3 class="subhead">제작 이야기 차례(chapter index)</h3>
<nav class="chapter-index" aria-label="예시 차례"><ol><li><a href="#demo-ch1">재킷에서 시작되는 노래</a></li><li><a href="#demo-ch1">제목이 정해지기까지</a></li><li><a href="#demo-ch1">첫 세션</a></li><li><a href="#demo-ch1">무대</a></li></ol></nav>
<div class="prose story"><section class="chapter" id="demo-ch1" aria-labelledby="demo-ch1-t"><h3 id="demo-ch1-t">장 제목 — 한 장에 한 주제</h3>
<figure class="story-figure story-figure--portrait"><img src="../assets/covers/spitz/studio-18-portrait.jpg" alt="세로형 아트워크 예시" width="800" height="1081" loading="lazy" decoding="async"><figcaption>세로형 이미지는 오른쪽에 띄우고, 좁은 화면에서는 본문 위에 놓습니다.</figcaption></figure>
<p>각 장은 소제목, 문단, 필요할 때만 쓰는 그림·인용·표, 그리고 장 끝의 출처 줄로 이루어집니다. 문단은 3~5문장을 기준으로 나누고, 같은 내용을 다른 장에서 반복하지 않습니다.</p>
<p>발언은 요약해서 옮기고, 누가 말했는지 확실하지 않으면 '멤버'로 적습니다. 블록 끝에는 하단 참고문헌으로 이어지는 짧은 번호만 붙입니다.<span class="fn-group"><a class="fn" href="#demo-ch1" title="『V.I.P.』(2026)">[4]</a><a class="fn" href="#demo-ch1" title="『Liner Voice+』 1회(2026)">[5]</a></span></p></section></div>
<h3 class="subhead">곡별 제작 비화(song-story)</h3>
<div class="song-story"><div class="label">제작 비화</div><div class="prose"><p>기존 곡 해설 아래에 붙는 상자입니다. 자료가 많은 곡은 여러 문단, 자료가 적은 곡은 짧게 쓰고 억지로 채우지 않습니다.<span class="fn-group"><a class="fn" href="#demo-ch1">[4]</a></span></p></div></div>
<h3 class="subhead">공식 영상 — 유형 표기와 여러 편 배치</h3>
<p class="muted" style="font-size:var(--fs-sm)">아티스트 공식 YouTube 채널과 공식 음반사·레이블 채널(채널 ID로 확인)에서 직접 올린 영상만 넣습니다. 한 곡에 여러 편이 있으면 MV → 라이브 → 음원 → 기타 순서로 모두 싣고, 영상 아래에 유형·공연 정보·출처 채널을 적습니다. 확인되지 않은 공연일·공연장은 쓰지 않습니다. 공식 영상이 없는 곡은 영상 영역 자체를 만들지 않습니다.</p>
<div class="row"><span class="badge">MV</span> 공식 MV <span class="badge">Live</span> 공식 라이브 영상 <span class="badge">음원</span> 공식 음원 <span class="badge">Lyric</span> 공식 Lyric Video <span class="badge">영상</span> 공식 관련 영상</div>
<div class="song-body" style="margin-top:16px"><div class="mv-group" aria-label="공식 영상 2편 (예시)"><div class="mv-item" data-type="mv"><div class="mv" aria-hidden="true"></div><p class="mv-info"><span class="mv-kind">공식 MV</span><span class="mv-src">출처: spitzclips</span></p></div>
<div class="mv-item" data-type="live"><div class="mv" aria-hidden="true"></div><p class="mv-info"><span class="mv-kind">공식 라이브 영상</span><span>공연명(예시)</span><span>2020.11.26</span><span>공연장(예시)</span><span class="mv-src">출처: UNIVERSAL MUSIC JAPAN</span></p></div></div></div>
<h3 class="subhead">이어지는 이야기(series steps)</h3>
<ol class="series-steps"><li class="series-step" data-album="mikke"><a href="#"><img src="../assets/covers/spitz/studio-16.jpg" alt="" width="64" height="64" loading="lazy"><span><small>2019 · 16th</small><b lang="ja">見っけ</b><span class="k">예시 한 줄 요약</span></span></a></li><li class="series-step" data-album="himitsu-studio"><a href="#"><img src="../assets/covers/spitz/studio-17.jpg" alt="" width="64" height="64" loading="lazy"><span><small>2023 · 17th</small><b lang="ja">ひみつスタジオ</b><span class="k">예시 한 줄 요약</span></span></a></li><li class="series-step" aria-current="true" data-album="kettle"><a href="#"><img src="../assets/covers/spitz/studio-18.jpg" alt="" width="64" height="64" loading="lazy"><span><small>2026 · 18th</small><b lang="ja">kettle</b><span class="k">현재 페이지는 강조 표시</span></span></a></li></ol>
<p class="muted" style="font-size:var(--fs-sm)">여러 음반에 걸친 이야기는 단계 목록만 공유하고, 설명 문단은 음반마다 다르게 씁니다. 연구본에서만 보이는 '공개 보류 항목' 상자는 공개 빌드에 생성되지 않습니다.</p>

<h2>음반 카드 (재킷 없는 작품 포함)</h2>
<div class="grid" id="demo-cards"></div>
</main>
{M.FOOTER}
</body>
</html>
''').replace('<!--LYRICS:demo-->', LR.card('demo', '견본 곡', DEMO_LYRICS, '<span class="badge badge--line" style="margin-left:6px">견본</span>', title_lang='ko'))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default=str(HERE)); a = ap.parse_args()
    out = pathlib.Path(a.out)
    for rel, fn in (('index.html', home), ('spitz/index.html', discography), ('design/components.html', components)):
        f = out / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(fn(), encoding='utf-8')
        print('생성', rel)
