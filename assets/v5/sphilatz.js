/* ==========================================================================
   SPHILATZ MUSIC ARCHIVE — v5 공통 스크립트 (프레임워크 없음, ES2019)
   각 기능은 해당 요소가 페이지에 있을 때만 동작한다.
   - theme      : 라이트/다크 전환 (초기값은 <head>의 인라인 스크립트가 먼저 적용)
   - header     : 스크롤 시 경계선
   - toc        : 섹션 목차 현재 위치 표시, 부드러운 이동
   - mv         : 공식 영상(MV·라이브·음원·기타) 클릭 시 로드 — 곡마다 여러 편
   - lyrics     : 가사 카드 표시 항목(원문·발음·번역) 전역 설정, 접기·펼치기 (v5.4)
   - coverSwitch: 오리지널 / 기념반 재킷 전환
   - pager      : 이전·다음 음반 (데이터 기반)
   - home, discography : 데이터 기반 목록
   ========================================================================== */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement;
  var ROOT = root.getAttribute('data-root') || '';
  var CFG = window.SPHILATZ_CONFIG || {};
  var DATA = window.SPHILATZ_DATA || {};
  var THEME_KEY = CFG.themeKey || 'sphilatz-theme';
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  function $(s, c) { return (c || doc).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || doc).querySelectorAll(s)); }
  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (ch) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch];
    });
  }
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  function fmtDate(d) { return d ? d.replace(/-/g, '.') : ''; } /* '1990-03'처럼 월까지만 알려진 날짜도 그대로 표시 */
  function ord(n) { var s = ['th', 'st', 'nd', 'rd'], v = n % 100; return n + (s[(v - 20) % 10] || s[v] || s[0]); }

  /* ---- theme ---------------------------------------------------------- */
  function setTheme(t) {
    root.setAttribute('data-theme', t);
    store(THEME_KEY, t);
    $$('[data-theme-toggle]').forEach(function (b) {
      b.setAttribute('aria-pressed', String(t === 'dark'));
      b.setAttribute('aria-label', t === 'dark' ? '라이트 모드로 전환' : '다크 모드로 전환');
      var l = $('.theme-label', b); if (l) l.textContent = t === 'dark' ? '라이트' : '다크';
    });
  }
  setTheme(root.getAttribute('data-theme') === 'dark' ? 'dark' : 'light');
  $$('[data-theme-toggle]').forEach(function (b) {
    b.addEventListener('click', function () { setTheme(root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark'); });
  });

  /* ---- header --------------------------------------------------------- */
  var header = $('.site-header');
  if (header) {
    var onScroll = function () { header.classList.toggle('is-scrolled', window.scrollY > 8); };
    addEventListener('scroll', onScroll, { passive: true }); onScroll();
  }

  /* ---- data helpers --------------------------------------------------- */
  function disco(artist) { return DATA[artist || 'spitz']; }
  function coverSrc(file) { return ROOT + 'assets/covers/spitz/' + file; }
  function pageHref(w) {
    if (!w || !w.page) return null;
    if (w.pageStatus === 'v5' || !CFG.legacyBase) return { href: ROOT + w.page, ext: false };
    return { href: CFG.legacyBase + w.page, ext: true };
  }
  function typeLabel(w) { return w.category === 'studio' ? 'Studio Album ' + w.seq : (w.category === 'singles' ? ord(w.seq) + ' Single' + (w.digitalOnly ? ' · 디지털' : '') : w.type); }

  /* ---- toc ------------------------------------------------------------ */
  var toc = $('.toc');
  if (toc && 'IntersectionObserver' in window) {
    var links = $$('a[href^="#"]', toc);
    var targets = links.map(function (a) { return doc.getElementById(a.getAttribute('href').slice(1)); });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        links.forEach(function (a) {
          if (a.getAttribute('href') === '#' + en.target.id) {
            a.setAttribute('aria-current', 'location');
            if (a.scrollIntoView && toc.scrollWidth > toc.clientWidth) a.scrollIntoView({ block: 'nearest', inline: 'center' });
          } else a.removeAttribute('aria-current');
        });
      });
    }, { rootMargin: '-140px 0px -65% 0px' });
    targets.forEach(function (t) { if (t) io.observe(t); });
  }
  doc.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href^="#"]');
    if (!a || a.getAttribute('href').length < 2) return;
    var t = doc.getElementById(decodeURIComponent(a.getAttribute('href').slice(1)));
    if (!t || a.hasAttribute('data-route')) return;
    e.preventDefault();
    t.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
    history.replaceState(null, '', '#' + t.id);
  });

  /* ---- MV (click to load) -------------------------------------------- */
  $$('.mv[data-yt]').forEach(function (box) {
    /* 영상 유형(data-type: mv·audio·lyric·live)에 맞는 표기 — data-play·data-title은 migrate_album.py가 넣는다 (v5.3) */
    var id = box.getAttribute('data-yt'), title = box.getAttribute('data-title') || '공식 영상',
        play = box.getAttribute('data-play') || '공식 영상 재생';
    box.innerHTML = '<img src="https://i.ytimg.com/vi/' + esc(id) + '/hqdefault.jpg" alt="" loading="lazy" decoding="async">' +
      '<button type="button" aria-label="' + esc(title) + ' 재생"><span>' + esc(play) + '</span></button>';
    var th = $('img', box); th.addEventListener('error', function () { th.remove(); });
    $('button', box).addEventListener('click', function () {
      box.innerHTML = '<iframe src="https://www.youtube-nocookie.com/embed/' + esc(id) + '?autoplay=1" title="' + esc(title) +
        '" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe>';
    });
  });

  /* ---- lyric cards (v5.4 · 사이트 공통) ---------------------------------
     카드 마크업은 빌드 때 페이지에 들어 있다(tools/lyrics_render.py). 스크립트는 조작 버튼만 켠다.
     표시 항목(원문 o · 발음 r · 번역 k)은 사이트 전체 공통 설정 — 한 곡에서 바꾸면 모든 곡·앨범에 같이 적용되고 저장된다.
     최소 한 항목은 늘 표시한다. 스크립트가 없으면 세 항목 모두 펼친 상태 그대로 보인다. */
  var LYR_KEY = CFG.lyricsKey || 'sphilatz-lyrics', LAYERS = ['o', 'r', 'k'];
  function lyrRead() {
    var p = {}; try { p = JSON.parse(store(LYR_KEY) || '{}') || {}; } catch (e) { p = {}; }
    var out = { o: p.o !== false, r: p.r !== false, k: p.k !== false };
    if (!out.o && !out.r && !out.k) out.o = true;
    return out;
  }
  function lyrApply(p) {
    var shown = LAYERS.filter(function (k) { return p[k]; }).length;
    LAYERS.forEach(function (k) { root.classList.toggle('lyr-hide-' + k, !p[k]); });
    $$('.lyrics-layers [data-layer]').forEach(function (b) {
      var k = b.getAttribute('data-layer'), last = p[k] && shown === 1;
      b.setAttribute('aria-pressed', String(p[k]));
      b.setAttribute('aria-disabled', String(last));
      b.title = last ? '최소 한 항목은 표시됩니다' : (p[k] ? '숨기기' : '표시하기');
    });
  }
  if ($('[data-lyrics-card]')) {
    var live = doc.createElement('p'); live.className = 'lyrics-live'; live.setAttribute('aria-live', 'polite'); doc.body.appendChild(live);
    $$('.lyrics-tools').forEach(function (t) { t.hidden = false; });
    lyrApply(lyrRead());
    doc.addEventListener('click', function (e) {
      var b = e.target.closest && e.target.closest('.lyrics-layers [data-layer]');
      if (b) {
        var p = lyrRead(), k = b.getAttribute('data-layer');
        if (p[k] && LAYERS.filter(function (x) { return p[x]; }).length === 1) { live.textContent = '최소 한 항목은 표시됩니다.'; return; }
        p[k] = !p[k];
        store(LYR_KEY, JSON.stringify(p));
        lyrApply(p);
        live.textContent = b.textContent + (p[k] ? ' 표시' : ' 숨김') + ' — 모든 가사에 적용';
        return;
      }
      var f = e.target.closest && e.target.closest('.lyrics-fold');
      if (f) {
        var body = doc.getElementById(f.getAttribute('aria-controls')), open = f.getAttribute('aria-expanded') !== 'true';
        if (!body) return;
        body.hidden = !open;
        f.setAttribute('aria-expanded', String(open));
        f.textContent = open ? '접기' : '펼치기';
      }
    });
    window.addEventListener('storage', function (e) { if (e.key === LYR_KEY) lyrApply(lyrRead()); });
  }

  /* ---- cover switch --------------------------------------------------- */
  doc.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-cover-src]');
    if (!b) return;
    var box = b.closest('[data-cover-switch]'), img = $('img', box), cap = $('figcaption', box);
    $$('[data-cover-src]', box).forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
    img.src = b.getAttribute('data-cover-src'); img.alt = b.getAttribute('data-cover-alt') || img.alt;
    if (cap) cap.innerHTML = b.getAttribute('data-cover-caption') || '';
  });

  /* ---- pager ----------------------------------------------------------
     같은 분류 안에서 이전·다음 (v5.6: 정규 앨범 외 비정규 음반·싱글도). 정규 앨범은 번호순, 나머지는 발매일순.
     상세 페이지가 있는(v5) 항목만 잇는다. 데이터가 없으면 빌드 때 넣은 링크가 그대로 남는다. */
  var pager = $('[data-pager]'), D = disco();
  if (pager && D) {
    var cur = D.works.find(function (w) { return w.id === pager.getAttribute('data-pager'); });
    if (cur) {
      var same = D.works.filter(function (w) { return w.category === cur.category && (cur.category === 'studio' || w.pageStatus === 'v5'); })
        .sort(cur.category === 'studio' ? function (a, b) { return a.seq - b.seq; } : function (a, b) { return a.date < b.date ? -1 : a.date > b.date ? 1 : (a.seq || 0) - (b.seq || 0); });
      var i = same.indexOf(cur);
      var ends = cur.category === 'studio' ? ['첫 번째 정규 앨범', '최신 정규 앨범'] : (cur.category === 'singles' ? ['데뷔 싱글', '최신 싱글'] : ['이 분류의 첫 음반', '이 분류의 마지막 음반']);
      var lab = function (w) { return w.category === 'studio' ? ord(w.seq) + ' Studio Album' : typeLabel(w); };
      var cell = function (w, dir) {
        if (!w) return '<span class="end">' + (dir === 'prev' ? ends[0] : ends[1]) + '</span>';
        var h = pageHref(w);
        return '<a class="' + dir + (h.ext ? ' ext' : '') + '" href="' + esc(h.href) + '"' + (h.ext ? ' rel="noopener"' : '') + ' data-album="' + esc(w.id) + '">' +
          (dir === 'prev' ? coverBox(w, w.coverFit === 'contain' ? 'is-contain' : '', true) : '') +
          '<span><small>' + (dir === 'prev' ? '← 이전' : '다음 →') + ' · ' + esc(lab(w)) + '</small><b' + langAttr(w.title) + '>' + esc(w.title) + '</b></span>' +
          (dir === 'next' ? coverBox(w, w.coverFit === 'contain' ? 'is-contain' : '', true) : '') + '</a>';
      };
      if (i > -1) pager.innerHTML = cell(same[i - 1], 'prev') + cell(same[i + 1], 'next');
    }
  }

  /* ---- home ----------------------------------------------------------- */
  var shelf = $('#shelf');
  if (shelf && D) {
    var st = D.works.filter(function (w) { return w.category === 'studio'; }).sort(function (a, b) { return b.seq - a.seq; });
    shelf.innerHTML = st.map(function (w) { return cardHTML(w, { noEditions: true }); }).join('');
    $$('[data-shelf]').forEach(function (b) {
      b.addEventListener('click', function () { shelf.scrollBy({ left: +b.getAttribute('data-shelf') * shelf.clientWidth * 0.8, behavior: reduce ? 'auto' : 'smooth' }); });
    });
  }
  var cats = $('#cats');
  if (cats && D) {
    cats.innerHTML = visibleCats().map(function (c) {
      var ws = worksIn(c.id).sort(function (a, b) { return a.date < b.date ? 1 : -1; });
      return '<a class="cat" href="' + ROOT + 'spitz/index.html#' + c.id + '"><div class="stack-covers">' +
        ws.slice(0, 3).map(function (w) { return coverBox(w, 'is-contain', true); }).join('') +
        '</div><div><b>' + esc(c.label) + '</b><br><span>' + esc(c.labelKo) + ' · ' + ws.length + '</span></div></a>';
    }).join('');
  }
  var artists = $('#artists');
  if (artists && DATA.artists) {
    artists.innerHTML = DATA.artists.filter(function (a) { return a.visible; }).map(function (a) {
      var inner = '<span><b' + langAttr(a.name) + '>' + esc(a.name) + '</b><small class="muted">' + esc(a.nameKo || '') + '</small></span>' +
        '<span class="status">' + (a.status === 'active' ? '디스코그래피 보기 →' : '구축 예정') + '</span>';
      return '<li>' + (a.status === 'active' ? '<a href="' + ROOT + a.href + '">' + inner + '</a>' : '<div class="planned">' + inner + '</div>') + '</li>';
    }).join('');
  }

  /* ---- discography ---------------------------------------------------- */
  function visibleCats() { return D.categories.filter(function (c) { return c.enabled; }).sort(function (a, b) { return a.order - b.order; }); }
  function worksIn(cat) { return D.works.filter(function (w) { return w.category === cat; }); }
  function visibleWorks() { var ids = visibleCats().map(function (c) { return c.id; }); return D.works.filter(function (w) { return ids.indexOf(w.category) > -1; }); }
  /* 화면·문서에 쓰는 집계는 모두 이 함수 하나에서 계산한다 */
  function stats() {
    /* v6.0: 영상 작품(Live & Video)은 음반·싱글과 따로 센다 */
    var all = visibleWorks(), ws = all.filter(function (w) { return w.category !== 'singles' && w.category !== 'live-video'; }), sg = all.filter(function (w) { return w.category === 'singles'; });
    return {
      works: ws.length,
      singles: sg.length,
      videos: all.filter(function (w) { return w.category === 'live-video'; }).length,
      pages: all.filter(function (w) { return w.pageStatus === 'v5'; }).length,
      songs: D.songCount || 0,
      trackItems: D.trackItems || 0,
      editions: ws.reduce(function (n, w) { return n + (w.editions || []).length; }, 0),
      tracks: ws.reduce(function (n, w) { return n + (w.tracks || []).length; }, 0),
      worksWithTracks: ws.filter(function (w) { return (w.tracks || []).length; }).length,
      archived: D.works.length - all.length
    };
  }
  window.SPHILATZ_STATS = function () { return D ? stats() : null; };
  function langAttr(t) { return /[぀-ヿㇰ-ㇿ]/.test(t) || (/[一-鿿]/.test(t) && !/[가-힣]/.test(t)) ? ' lang="ja"' : (/^[\x20-\x7e→]+$/.test(t) ? ' lang="en"' : ''); }
  function norm(s) { return String(s || '').normalize('NFKC').toLowerCase().replace(/[\s・·\-_.:!！?？'"“”「」『』()（）]/g, ''); }
  function koTitle(w) { return (w.titleKoStatus === 'legacy' || w.titleKoStatus === 'confirmed') ? w.titleKo : ''; }
  function coverBox(w, extra, decorative) {
    if (!w.cover) return '<div class="cover is-empty' + (extra ? ' ' + extra : '') + '" data-album="' + esc(w.id) + '"' + (decorative ? ' aria-hidden="true"' : ' role="img" aria-label="' + esc(w.title) + ' (재킷 이미지 준비 중)"') + '><span' + langAttr(w.title) + '>' + esc(w.title) + '<small>재킷 준비 중</small></span></div>';
    return '<div class="cover' + (w.coverFit === 'contain' || extra === 'is-contain' ? ' is-contain' : '') + '" data-card-cover><img src="' + esc(coverSrc(w.cover)) + '" alt="' + (decorative ? '' : esc(w.title) + ' 재킷') + '" loading="lazy" decoding="async" width="480" height="480"></div>';
  }
  function relText(w) {
    return (w.relations || []).map(function (r) {
      if (r.type === 'expanded-from') return '확장판 · 원본 『<span lang="ja">' + esc(findTitle(r.target)) + '</span>』';
      if (r.type === 'contains') return '수록: ' + r.targets.map(function (t) { return esc(findTitle(t).replace('CYCLE HIT ', '')); }).join(' / ');
      if (r.type === 'partly-in') return '수록곡 일부 → 『<span lang="ja">' + esc(findTitle(r.target)) + '</span>』 등';
      return '';
    }).filter(Boolean).join('<br>');
  }
  function cardHTML(w, opt) {
    opt = opt || {};
    var h = pageHref(w), eds = w.editions || [], rel = relText(w), ko = koTitle(w);
    return '<article class="card" data-album="' + esc(w.id) + '">' +
      (h ? '<a class="card" href="' + esc(h.href) + '"' + (h.ext ? ' rel="noopener"' : '') + ' style="display:contents">' : '') +
      coverBox(w) +
      '<div><div class="type">' + esc(typeLabel(w)) + '</div>' +
      '<div class="title"' + langAttr(w.title) + '>' + esc(w.title) + '</div>' +
      (w.subtitle ? '<div class="sub" lang="en">' + esc(w.subtitle) + '</div>' : '') +
      (ko ? '<div class="sub">' + esc(ko) + '</div>' : '') +
      '<div class="date">' + workDate(w) + (w.format ? ' · ' + esc(w.format) : '') + '</div>' +
      (rel ? '<div class="rel">' + rel + '</div>' : '') +
      (opt.match ? '<div class="match">수록곡 일치: <span lang="ja">' + esc(opt.match) + '</span></div>' : '') +
      (h && h.ext ? '<div class="state">기존 페이지 ↗</div>' : '') +
      (!h ? '<div class="state">상세 페이지 준비 중</div>' : '') +
      '</div>' + (h ? '</a>' : '') +
      (eds.length && !opt.noEditions ? '<div class="ed" role="group" aria-label="에디션 재킷">' +
        '<button type="button" aria-pressed="true" data-ed-src="' + esc(coverSrc(w.cover)) + '">오리지널 ' + w.date.slice(0, 4) + '</button>' +
        eds.map(function (e) { return '<button type="button" aria-pressed="false" data-ed-src="' + esc(coverSrc(e.cover)) + '">' + esc(e.label) + ' ' + e.date.slice(0, 4) + '</button>'; }).join('') +
        '</div>' : '') +
      '</article>';
  }
  function workDate(w) { return w.dateNote ? '발매일 미표기' : fmtDate(w.date) + (w.dateKind === 'theatrical' ? ' 극장 공개' : ''); }
  function findTitle(id) { var w = D && D.works.find(function (x) { return x.id === id; }); return w ? w.title : id; }
  doc.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-ed-src]');
    if (!b) return;
    var card = b.closest('.card'), img = $('[data-card-cover] img', card);
    $$('[data-ed-src]', card).forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
    img.src = b.getAttribute('data-ed-src');
  });

  /* v6.0: 영상 페이지 세트리스트 복사·TXT 저장 — 전체 형식 텍스트(#setlist-text)를 그대로 쓴다 */
  doc.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-setlist-copy],[data-setlist-txt]'); if (!b) return;
    var box = b.closest('[data-setlist]'), pre = $('#setlist-text'), msg = $('[data-setlist-msg]', box); if (!pre) return;
    var txt = pre.textContent;
    if (b.hasAttribute('data-setlist-txt')) {
      var a = doc.createElement('a'), url = URL.createObjectURL(new Blob([txt], { type: 'text/plain;charset=utf-8' }));
      a.href = url; a.download = b.getAttribute('data-setlist-txt'); doc.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
      if (msg) msg.textContent = 'TXT 파일을 저장했습니다.';
      return;
    }
    var done = function (ok) { if (msg) msg.textContent = ok ? '세트리스트를 복사했습니다.' : '복사하지 못했습니다 — 「전체 형식 보기」에서 직접 선택해 주세요.'; };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt).then(function () { done(true); }, function () { done(false); });
    else done(false);
  });

  /* v6.0.2: 영상 목록·LIVE CD(전체·디스크별) 복사·TXT — data-copy-target / data-txt-target이 가리키는 <pre>의 글을 그대로 쓴다 */
  doc.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-copy-target],[data-txt-target]'); if (!b) return;
    var id = b.getAttribute('data-copy-target') || b.getAttribute('data-txt-target'), pre = doc.getElementById(id);
    var msg = $('[data-copy-msg]', b.closest('.setlist-tools') || doc); if (!pre) return;
    var txt = pre.textContent;
    if (b.hasAttribute('data-txt-target')) {
      var a = doc.createElement('a'), url = URL.createObjectURL(new Blob([txt], { type: 'text/plain;charset=utf-8' }));
      a.href = url; a.download = b.getAttribute('data-txt-name') || (id + '.txt'); doc.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
      if (msg) msg.textContent = 'TXT 파일을 저장했습니다.';
      return;
    }
    var done = function (ok) { if (msg) msg.textContent = ok ? '목록을 복사했습니다.' : '복사하지 못했습니다 — 「전체 형식 보기」에서 직접 선택해 주세요.'; };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt).then(function () { done(true); }, function () { done(false); });
    else done(false);
  });

  /* v6.0.2: LIVE CD 탭 — 스크립트가 없으면 모든 CD가 차례로 보인다. 주소의 #앵커(트랙·옛 앵커 포함)가 가리키는 CD를 연다 */
  $$('.cd-tabs').forEach(function (bar) {
    var tabs = $$('[role="tab"]', bar), wrap = bar.parentNode;
    var panel = function (t) { return doc.getElementById(t.getAttribute('aria-controls')); };
    var show = function (t, focus) {
      tabs.forEach(function (x) { var on = x === t; x.setAttribute('aria-selected', on ? 'true' : 'false'); x.tabIndex = on ? 0 : -1; var p = panel(x); if (p) p.hidden = !on; });
      if (focus) t.focus();
    };
    bar.hidden = false; wrap.classList.add('has-tabs');
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { show(t); });
      t.addEventListener('keydown', function (e) {
        var k = e.key, j = k === 'ArrowRight' ? i + 1 : k === 'ArrowLeft' ? i - 1 : k === 'Home' ? 0 : k === 'End' ? tabs.length - 1 : -1;
        if (j < 0) return; e.preventDefault(); show(tabs[(j + tabs.length) % tabs.length], true);
      });
    });
    var fromHash = function () {
      var h = decodeURIComponent(location.hash.slice(1)), el = h && doc.getElementById(h);
      var p = el && el.closest && el.closest('.cd-panel');
      var t = p && tabs.find(function (x) { return x.getAttribute('aria-controls') === p.id; });
      if (t) { show(t); requestAnimationFrame(function () { el.scrollIntoView({ block: el === p ? 'start' : 'center' }); }); return true; }
      return false;
    };
    if (!fromHash()) show(tabs.find(function (x) { return x.getAttribute('aria-selected') === 'true'; }) || tabs[0]);
    addEventListener('hashchange', fromHash);
  });

  var demo = $('#demo-cards');
  if (demo && D) {
    demo.innerHTML = ['kettle', 'sora-no-tobikata', 'kachofugetsu-plus', 'cyclehit-box-1991-2017', 'recycle-greatest-hits'].map(function (id) {
      return cardHTML(D.works.find(function (w) { return w.id === id; }));
    }).join('');
  }

  var statBox = $('#disco-stats');
  if (statBox && D) {
    var S = stats();
    statBox.innerHTML = '<li>음반 <b data-stat="works">' + S.works + '</b></li><li>싱글 <b data-stat="singles">' + S.singles + '</b></li><li>영상 <b data-stat="videos">' + S.videos + '</b></li><li>에디션 <b data-stat="editions">' + S.editions + '</b></li>' +
      '<li>고유 곡 <b data-stat="songs">' + S.songs + '</b></li><li>수록곡 항목 <b data-stat="items">' + S.trackItems + '</b></li><li>상세 페이지 <b data-stat="pages">' + S.pages + '</b></li>';
  }

  var app = $('#disco');
  if (app && D) {
    var cats2 = visibleCats();
    var state = {
      cat: 'all', q: '', fmt: 'all', sub: 'all',
      arrange: store('sphilatz-disco-arrange') === 'chrono' ? 'chrono' : 'grouped',
      sort: store('sphilatz-disco-sort') === 'old' ? 'old' : 'new',
      view: store('sphilatz-disco-view') === 'list' ? 'list' : 'grid'
    };
    var fromHash = function () { var h = location.hash.slice(1); state.cat = cats2.some(function (c) { return c.id === h; }) ? h : 'all'; };
    fromHash();
    var chipBox = $('#disco-cats'), out = $('#disco-out'), count = $('#disco-count'), q = $('#disco-q');
    chipBox.innerHTML = '<a class="chip" href="#all" data-route data-cat="all">All<span class="count">' + visibleWorks().length + '</span></a>' +
      cats2.map(function (c) {
        return '<a class="chip" href="#' + c.id + '" data-route data-cat="' + c.id + '">' + esc(c.label) + '<span class="count">' + worksIn(c.id).length + '</span></a>';
      }).join('');
    /* 검색: 공백으로 나눈 모든 단어가 (앨범 정보 또는 같은 수록곡)에 있어야 일치 */
    var search = function (w) {
      if (!state.q) return { ok: true };
      var terms = state.q.split(/\s+/).map(norm).filter(Boolean);
      var hay = [w.title, koTitle(w), w.subtitle, w.type, w.date, w.date.slice(0, 4), w.catalog, w.format, w.label, w.subtypeLabel].concat(w.search || [])
        .concat(w.category === 'studio' ? [w.seq + '집', ord(w.seq), 'studio album'] : [])
        .concat((w.editions || []).map(function (e) { return e.label + ' ' + e.date.slice(0, 4); })).map(norm).join('|');
      if (terms.every(function (t) { return hay.indexOf(t) > -1; })) return { ok: true };
      var hit = (w.tracks || []).find(function (tr) { var n = norm(tr); return terms.every(function (t) { return n.indexOf(t) > -1 || hay.indexOf(t) > -1; }); });
      return hit ? { ok: true, match: hit } : { ok: false };
    };
    var bySort = function (a, b) {
      var d = a.w.date < b.w.date ? -1 : a.w.date > b.w.date ? 1 : (a.w.seq || 0) - (b.w.seq || 0);
      return state.sort === 'old' ? d : -d;
    };
    var rowHTML = function (x) {
      var w = x.w, h = pageHref(w), ko = koTitle(w);
      var title = '<span' + langAttr(w.title) + '>' + esc(w.title) + '</span>';
      var sub = [ko ? esc(ko) : (w.subtitle ? '<span lang="en">' + esc(w.subtitle) + '</span>' : ''),
        x.s.match ? '수록곡 일치: <span lang="ja">' + esc(x.s.match) + '</span>' : '',
        (w.editions || []).map(function (e) { return esc(e.label) + ' ' + e.date.slice(0, 4); }).join(', ')].filter(Boolean).join(' · ');
      return '<tr data-album="' + esc(w.id) + '"><td class="thumb">' + coverBox(w, 'is-contain', true) + '</td><td class="t">' +
        (h ? '<a href="' + esc(h.href) + '"' + (h.ext ? ' class="ext" rel="noopener"' : '') + '>' + title + '</a>' : title) +
        (sub ? '<small>' + sub + '</small>' : '') + '</td>' +
        '<td class="hide-s">' + esc(typeLabel(w)) + '</td><td class="r num">' + workDate(w) + '</td><td class="r hide-s num">' + (w.tracks ? w.tracks.length : (w.trackCount || '—')) + '</td></tr>';
    };
    var block = function (items) {
      if (state.view === 'grid') return '<div class="grid">' + items.map(function (x) { return cardHTML(x.w, { match: x.s.match }); }).join('') + '</div>';
      return '<div class="table-wrap"><table class="list"><thead><tr><th class="thumb"><span class="sr-only">재킷</span></th><th>제목</th><th class="hide-s">유형</th><th class="r">발매일</th><th class="r hide-s">곡</th></tr></thead><tbody>' +
        items.map(rowHTML).join('') + '</tbody></table></div>';
    };
    var fmtSeg = function () {
      return '<div class="seg disco-fmt" role="group" aria-label="싱글 형태">' + [['all', '전체'], ['cd', 'CD 발매'], ['digital', '배신 한정']].map(function (f) {
        return '<button type="button" data-fmt="' + f[0] + '" aria-pressed="' + (state.fmt === f[0]) + '">' + f[1] + '</button>'; }).join('') + '</div>';
    };
    /* v6.0: Live & Video 세부 분류(라이브 영상·라이브 모음·MV 모음·공연 영화·팬클럽 한정) */
    var subSeg = function () {
      var c = cats2.find(function (x) { return x.id === 'live-video'; }), subs = (c && c.subtypes) || [];
      var lab = { 'live': '라이브 영상', 'live-comp': '라이브 모음', 'mv': 'MV 모음', 'film': '공연 영화', 'fc': '팬클럽 한정' };
      return '<div class="seg disco-fmt disco-sub" role="group" aria-label="영상 분류">' + [['all', '전체']].concat(subs.map(function (k) { return [k, lab[k] || k]; })).map(function (f) {
        return '<button type="button" data-sub="' + f[0] + '" aria-pressed="' + (state.sub === f[0]) + '">' + f[1] + '</button>'; }).join('') + '</div>';
    };
    out.addEventListener('click', function (e) {
      var b = e.target.closest && e.target.closest('[data-fmt],[data-sub]'); if (!b) return;
      var k = b.hasAttribute('data-fmt') ? 'fmt' : 'sub';
      state[k] = b.getAttribute('data-' + k); render();
      var nb = $('[data-' + k + '="' + state[k] + '"]', out); if (nb) nb.focus();
    });
    var render = function () {
      $$('[data-cat]', chipBox).forEach(function (c) { c.setAttribute('aria-current', String(c.getAttribute('data-cat') === state.cat)); });
      [['arrange', state.arrange], ['sort', state.sort], ['view', state.view]].forEach(function (p) {
        $$('[data-' + p[0] + ']').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-' + p[0]) === p[1])); });
      });
      var scope = state.cat === 'all' ? cats2 : cats2.filter(function (c) { return c.id === state.cat; });
      var items = [];
      /* v5.6: 싱글은 Singles 탭(또는 카테고리별 보기의 마지막 묶음)에서 — 전체 발매순 통합 목록에는 섞지 않는다 */
      if (state.cat === 'all' && state.arrange === 'chrono') scope = scope.filter(function (c) { return c.id !== 'singles' && c.id !== 'live-video'; });
      var fmtOk = function (w) {
        if (w.category === 'live-video') return state.sub === 'all' || w.subtype === state.sub;
        return w.category !== 'singles' || state.fmt === 'all' || (state.fmt === 'digital') === !!w.digitalOnly;
      };
      scope.forEach(function (c) { worksIn(c.id).forEach(function (w) { var r = search(w); if (r.ok && fmtOk(w)) items.push({ w: w, s: r, c: c }); }); });
      var total = scope.reduce(function (n, c) { return n + worksIn(c.id).length; }, 0);
      count.textContent = '현재 표시 ' + items.length + ' / ' + total + '개 작품' + (state.q ? ' · “' + state.q + '” 검색' : '');
      count.setAttribute('data-shown', items.length);
      if (!items.length) { out.innerHTML = '<p class="empty">일치하는 음반이 없습니다. 앨범명, 연도, 수록곡명으로 검색할 수 있습니다.</p>'; return; }
      if (state.arrange === 'grouped') {
        out.innerHTML = scope.map(function (c) {
          var g = items.filter(function (x) { return x.c === c; }).sort(bySort);
          if (!g.length) return '';
          return '<section class="disco-group" aria-label="' + esc(c.label) + '"><header><h2>' + esc(c.label) + '</h2><span class="muted">' + esc(c.labelKo) + ' · ' + g.length + '</span>' +
            (c.description ? '<p>' + esc(c.description) + '</p>' : '') + (c.id === 'singles' ? fmtSeg() : '') + (c.id === 'live-video' ? subSeg() : '') + '</header>' + block(g) + '</section>';
        }).join('');
      } else {
        items.sort(bySort);
        var eras = [];
        items.forEach(function (x) { var e = x.w.date.slice(0, 3) + '0s'; if (!eras.length || eras[eras.length - 1].e !== e) eras.push({ e: e, xs: [] }); eras[eras.length - 1].xs.push(x); });
        out.innerHTML = '<section class="disco-group" aria-label="발매순 통합 목록"><header><h2>' + (state.sort === 'old' ? '발매순' : '최신순') + ' 통합</h2><span class="muted">카테고리 구분 없이 ' + items.length + '개</span>' +
          (state.cat === 'all' && cats2.some(function (c) { return c.id === 'singles'; }) ? '<p>싱글과 영상 작품은 이 통합 목록에 섞지 않습니다 — <a href="#singles" data-route>Singles</a> · <a href="#live-video" data-route>Live &amp; Video</a>에서 볼 수 있습니다.</p>' : '') +
          (state.cat === 'singles' ? fmtSeg() : '') + (state.cat === 'live-video' ? subSeg() : '') + '</header>' +
          eras.map(function (g) { return '<div class="era"><h3>' + g.e + '</h3><span>' + g.xs.length + '개</span></div>' + block(g.xs); }).join('') + '</section>';
      }
    };
    chipBox.addEventListener('click', function (e) {
      var c = e.target.closest('[data-cat]'); if (!c) return;
      e.preventDefault(); state.cat = c.getAttribute('data-cat');
      history.replaceState(null, '', state.cat === 'all' ? location.pathname + location.search : '#' + state.cat); render();
    });
    addEventListener('hashchange', function () { fromHash(); render(); });
    var tmr; q.addEventListener('input', function () { clearTimeout(tmr); tmr = setTimeout(function () { state.q = q.value.trim(); render(); }, 120); });
    ['arrange', 'sort', 'view'].forEach(function (k) {
      $$('[data-' + k + ']').forEach(function (b) { b.addEventListener('click', function () { state[k] = b.getAttribute('data-' + k); store('sphilatz-disco-' + k, state[k]); render(); }); });
    });
    render();
  }
})();
