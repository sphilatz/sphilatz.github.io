/* ==========================================================================
   SPHILATZ MUSIC ARCHIVE — Unified Production Script (STEP AG-04, ES2019)
   - Theme toggle (Light/Dark) + FOUC-free persistence + cross-tab sync
   - Unified Global Header: Artist Switcher (5+ artists), Mobile Drawer, Global Search (/, Ctrl+K)
   - Discography App + AG-04 §7 Responsive Category UX (PC wrap / Mobile swipe + chevrons + edge fades)
   - Songs / Timeline / References interactive filters
   - Detail pages: TOC scrollspy, track anchor highlight, MV click-to-load, cover switch, pager,
     LIVE CD tabs, setlist & CD copy/TXT export
   - Lyrics Card v2 interaction is handled by lyrics-card.js (loaded alongside)
   ========================================================================== */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement;
  var ROOT = root.getAttribute('data-root') || '';
  var CFG = window.SPHILATZ_CONFIG || {};
  var DATA = window.SPHILATZ_DATA || {};
  var THEME_KEY = CFG.themeKey || 'sphilatz-theme';
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  var SVG_SUN = '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/></svg>';
  var SVG_MOON = '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.5 14.5A8.5 8.5 0 1 1 9.5 3.5a6.8 6.8 0 0 0 11 11z"/></svg>';
  var SVG_SEARCH = '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.8-3.8"/></svg>';
  var SVG_CLOSE = '<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>';

  function $(s, c) { return (c || doc).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || doc).querySelectorAll(s)); }
  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (ch) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch];
    });
  }
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  function fmtDate(d) { return d ? d.replace(/-/g, '.') : ''; }
  function ord(n) { var s = ['th', 'st', 'nd', 'rd'], v = n % 100; return n + (s[(v - 20) % 10] || s[v] || s[0]); }
  function getParam(k) { try { return new URLSearchParams(location.search).get(k) || ''; } catch (e) { return ''; } }

  /* ---- 1. Theme ------------------------------------------------------- */
  function setTheme(t, persist) {
    root.setAttribute('data-theme', t);
    if (persist) store(THEME_KEY, t);
    $$('[data-theme-toggle]').forEach(function (b) {
      b.setAttribute('aria-pressed', String(t === 'dark'));
      b.setAttribute('aria-label', t === 'dark' ? '라이트 모드로 전환' : '다크 모드로 전환');
      var ic = $('[data-theme-icon]', b); if (ic) ic.innerHTML = t === 'dark' ? SVG_SUN : SVG_MOON;
      var l = $('.btn-label,.theme-label', b); if (l) l.textContent = t === 'dark' ? '라이트' : '다크';
    });
  }
  setTheme(root.getAttribute('data-theme') === 'dark' ? 'dark' : 'light', false);
  $$('[data-theme-toggle]').forEach(function (b) {
    b.addEventListener('click', function () { setTheme(root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark', true); });
  });
  window.addEventListener('storage', function (e) {
    if (e.key === THEME_KEY && (e.newValue === 'light' || e.newValue === 'dark')) setTheme(e.newValue, false);
  });

  /* ---- 2. Header, Switcher & Mobile Drawer ---------------------------- */
  var header = $('.site-header');
  if (header) {
    var onScroll = function () { header.classList.toggle('is-scrolled', window.scrollY > 8); };
    addEventListener('scroll', onScroll, { passive: true }); onScroll();
  }
  var swBtn = $('[data-switcher-btn]'), swMenu = $('[data-switcher-menu]');
  if (swBtn && swMenu) {
    swBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      var open = swMenu.hidden;
      swMenu.hidden = !open;
      swBtn.setAttribute('aria-expanded', String(open));
    });
    doc.addEventListener('click', function (e) {
      if (!swMenu.hidden && !swMenu.contains(e.target) && e.target !== swBtn) {
        swMenu.hidden = true; swBtn.setAttribute('aria-expanded', 'false');
      }
    });
  }
  var dOpen = $('[data-drawer-open]'), dClose = $('[data-drawer-close]');
  var drawer = $('#mobile-drawer'), backdrop = $('#drawer-backdrop');
  function setDrawer(open) {
    if (!drawer || !backdrop) return;
    drawer.hidden = !open; backdrop.hidden = !open;
    if (dOpen) dOpen.setAttribute('aria-expanded', String(open));
    if (open && dClose) dClose.focus();
  }
  if (dOpen) dOpen.addEventListener('click', function () { setDrawer(true); });
  if (dClose) dClose.addEventListener('click', function () { setDrawer(false); });
  if (backdrop) backdrop.addEventListener('click', function () { setDrawer(false); });

  /* ---- 3. Global Archive Search Modal (/, Ctrl+K) --------------------- */
  function ensureSearchModal() {
    var existing = $('#search-modal');
    if (existing) return existing;
    var el = doc.createElement('div');
    el.id = 'search-modal';
    el.className = 'search-modal';
    el.hidden = true;
    el.setAttribute('role', 'dialog');
    el.setAttribute('aria-modal', 'true');
    el.setAttribute('aria-label', '아카이브 통합 검색');
    el.innerHTML =
      '<div class="search-dialog">' +
        '<div class="search-input-row">' +
          SVG_SEARCH +
          '<input id="global-search-input" type="search" placeholder="아티스트, 음반·싱글·영상, 수록곡 검색 (예: ちっちゃな無敵, 名もなき詩, チェリー, 深海)..." autocomplete="off">' +
          '<button type="button" class="hdr-btn hdr-btn--icon" data-search-close aria-label="검색 닫기">' + SVG_CLOSE + '</button>' +
        '</div>' +
        '<div class="search-results" id="global-search-results" aria-live="polite"></div>' +
      '</div>';
    doc.body.appendChild(el);
    el.addEventListener('click', function (e) {
      if (e.target === el || (e.target.closest && e.target.closest('[data-search-close]'))) setSearch(false);
    });
    var inp = $('#global-search-input', el);
    inp.addEventListener('input', function () { renderGlobalSearch(inp.value); });
    renderGlobalSearch('');
    return el;
  }

  function norm(s) {
    return String(s || '')
      .normalize('NFKC')
      .normalize('NFD').replace(/[\u0300-\u036f]/g, '').normalize('NFC')
      .toLowerCase()
      .replace(/[\s・･·~〜～∼〰\-－—―–_.:!！?？'"“”‘’「」『』()（）]/g, '');
  }

  function renderGlobalSearch(raw) {
    var box = $('#global-search-results');
    if (!box) return;
    var S = window.SPHILATZ_SEARCH || { artists: [], works: [], songs: [] };
    var q = (raw || '').trim();
    if (!q) {
      var quick = '<div class="search-group"><div class="search-group-h">빠른 이동</div>' +
        (S.artists || []).map(function (a) {
          return '<a class="search-hit" href="' + esc(ROOT + a.href) + '"><span><b>' + esc(a.name) + '</b> · Artist Overview</span><small>' + a.works + ' 작품 · ' + a.songs + '곡</small></a>';
        }).join('') +
        (S.artists || []).map(function (a) {
          return '<a class="search-hit" href="' + esc(ROOT + a.disco) + '"><span><b>' + esc(a.name) + '</b> · Discography</span><small>전체 디스코그래피</small></a>';
        }).join('') +
        '</div>';
      box.innerHTML = quick;
      return;
    }
    var ql = q.toLowerCase(), qn = norm(q);
    var html = '';
    var aHits = (S.artists || []).filter(function (a) {
      var h = (a.name + ' ' + (a.nameKo || '') + ' ' + (a.nameEn || '')).toLowerCase();
      return h.indexOf(ql) !== -1 || norm(h).indexOf(qn) !== -1;
    });
    if (aHits.length) {
      html += '<div class="search-group"><div class="search-group-h">아티스트 (' + aHits.length + ')</div>' +
        aHits.map(function (a) {
          return '<a class="search-hit" href="' + esc(ROOT + a.href) + '"><span><b>' + esc(a.name) + '</b>' + (a.nameKo ? ' (' + esc(a.nameKo) + ')' : '') + '</span><small>Artist Overview</small></a>';
        }).join('') + '</div>';
    }
    var sHits = (S.songs || []).filter(function (s) {
      return s.t.toLowerCase().indexOf(ql) !== -1 || norm(s.t).indexOf(qn) !== -1;
    }).slice(0, 14);
    if (sHits.length) {
      html += '<div class="search-group"><div class="search-group-h">수록곡 (' + sHits.length + ')</div>' +
        sHits.map(function (s) {
          return '<a class="search-hit" href="' + esc(ROOT + s.h) + '"><span><b lang="ja">' + esc(s.t) + '</b></span><small>' +
            esc(s.an) + ' · ' + esc(s.w) + (s.anc ? ' (' + esc(s.anc) + ')' : '') + (s.y ? ' · ' + esc(s.y) : '') + '</small></a>';
        }).join('') + '</div>';
    }
    var wHits = (S.works || []).filter(function (w) {
      var h = (w.t + ' ' + (w.ko || '') + ' ' + (w.y || '') + ' ' + (w.tp || '')).toLowerCase();
      return h.indexOf(ql) !== -1 || norm(h).indexOf(qn) !== -1;
    }).slice(0, 12);
    if (wHits.length) {
      html += '<div class="search-group"><div class="search-group-h">음반 · 싱글 · 영상 (' + wHits.length + ')</div>' +
        wHits.map(function (w) {
          return '<a class="search-hit" href="' + esc(ROOT + w.p) + '"><span><b lang="ja">' + esc(w.t) + '</b>' + (w.ko ? ' · ' + esc(w.ko) : '') + '</span><small>' + esc(w.an) + ' · ' + esc(w.y) + '</small></a>';
        }).join('') + '</div>';
    }
    box.innerHTML = html || '<div class="search-empty">“' + esc(q) + '”에 해당하는 아티스트·수록곡·작품이 없습니다.</div>';
  }

  function setSearch(open, prefill) {
    var modal = ensureSearchModal();
    modal.hidden = !open;
    if (open) {
      var inp = $('#global-search-input', modal);
      if (inp) {
        if (typeof prefill === 'string') { inp.value = prefill; renderGlobalSearch(prefill); }
        setTimeout(function () { inp.focus(); }, 20);
      }
    }
  }
  $$('[data-search-open]').forEach(function (b) { b.addEventListener('click', function () { setSearch(true); }); });
  doc.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') {
      setDrawer(false);
      var m = $('#search-modal'); if (m && !m.hidden) setSearch(false);
      if (swMenu && !swMenu.hidden) { swMenu.hidden = true; if (swBtn) swBtn.setAttribute('aria-expanded', 'false'); }
    }
    if ((e.key === '/' && !/INPUT|TEXTAREA|SELECT/.test((doc.activeElement || {}).tagName)) || ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k')) {
      e.preventDefault(); setSearch(true);
    }
  });

  /* ---- 4. Data helpers ------------------------------------------------ */
  var ART = root.getAttribute('data-artist') || root.getAttribute('data-artist-theme') || 'spitz';
  function disco(artist) { return DATA[artist || ART]; }
  function coverSrc(file) { return ROOT + 'assets/covers/' + ART + '/' + file; }
  function tkey(w) { return w.themeKey || w.id; }
  function pageHref(w) {
    if (!w || !w.page) return null;
    if (w.pageStatus === 'v5' || !CFG.legacyBase) return { href: ROOT + w.page, ext: false };
    return { href: CFG.legacyBase + w.page, ext: true };
  }
  function typeLabel(w) {
    if (w.category === 'studio') return 'Studio Album ' + w.seq;
    if (w.category === 'singles') return w.seqLabel || (ord(w.seq) + ' Single' + (w.digitalOnly ? ' · 디지털' : ''));
    return w.type;
  }
  function langAttr(t) { return /[぀-ヿㇰ-ㇿ]/.test(t) || (/[一-鿿]/.test(t) && !/[가-힣]/.test(t)) ? ' lang="ja"' : (/^[\x20-\x7e→]+$/.test(t) ? ' lang="en"' : ''); }

  /* ---- 5. TOC, Exact Sticky Offset & Track Target Alignment ----------- */
  var toc = $('.toc');
  function calcStickyOffset() {
    var h = header ? Math.ceil(header.getBoundingClientRect().height) : 60;
    var t = 0;
    if (toc) {
      var pos = getComputedStyle(toc).position;
      if (pos === 'sticky' || pos === 'fixed') t = Math.ceil(toc.getBoundingClientRect().height);
    }
    return h + t + 14;
  }
  function syncStickyOffset() {
    root.style.setProperty('--sticky-offset', calcStickyOffset() + 'px');
  }
  syncStickyOffset();
  addEventListener('resize', syncStickyOffset, { passive: true });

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

  function resolveHashTarget() {
    var h = (location.hash || '').slice(1);
    if (!h) return null;
    try { h = decodeURIComponent(h); } catch (e) {}
    return doc.getElementById(h);
  }
  function highlightTarget(el) {
    $$('.is-targeted').forEach(function (x) { x.classList.remove('is-targeted'); });
    if (!el) return;
    if (el.classList.contains('song') || el.matches('.tracklist > li, .vlist > li, .cdlist > li')) {
      el.classList.add('is-targeted');
    }
  }
  function highlightHashTarget() {
    var el = resolveHashTarget();
    if (el) highlightTarget(el);
  }
  function revealHiddenAncestor(el) {
    if (!el) return;
    var p = el.closest && el.closest('.cd-panel');
    if (p && p.hidden) {
      var tab = doc.querySelector('.cd-tabs [role="tab"][aria-controls="' + p.id + '"]');
      if (tab) tab.click();
    }
    var cur = el;
    while (cur && cur !== doc.body) {
      if (cur.tagName === 'DETAILS' && !cur.open) cur.open = true;
      cur = cur.parentElement;
    }
  }
  function scrollToElement(el, behavior) {
    if (!el) return;
    revealHiddenAncestor(el);
    syncStickyOffset();
    var off = calcStickyOffset();
    var rect = el.getBoundingClientRect();
    var top = Math.max(0, Math.round(rect.top + window.scrollY - off));
    try {
      window.scrollTo({ top: top, behavior: behavior || 'auto' });
    } catch (e) {
      window.scrollTo(0, top);
    }
  }

  var userScrolled = false;
  var markUserScroll = function () { userScrolled = true; };
  ['wheel', 'touchstart', 'mousedown'].forEach(function (ev) {
    addEventListener(ev, markUserScroll, { passive: true, once: true });
  });
  addEventListener('keydown', function (e) {
    if (['ArrowDown', 'ArrowUp', 'PageDown', 'PageUp', 'Home', 'End', ' '].indexOf(e.key) !== -1) userScrolled = true;
  }, { passive: true });

  function alignInitialHash(force) {
    var el = resolveHashTarget();
    if (!el) return;
    highlightTarget(el);
    if (!force && userScrolled) return;
    var off = calcStickyOffset();
    var top = el.getBoundingClientRect().top;
    if (force || top < off - 4 || top > off + 28) {
      scrollToElement(el, 'auto');
    }
  }

  if (location.hash && location.hash.length > 1) {
    highlightHashTarget();
    requestAnimationFrame(function () {
      alignInitialHash(true);
      requestAnimationFrame(function () { alignInitialHash(false); });
    });
    addEventListener('load', function () { alignInitialHash(false); }, { once: true });
    if (doc.fonts && doc.fonts.ready) {
      doc.fonts.ready.then(function () { alignInitialHash(false); });
    }
    addEventListener('spz:lyrics-mounted', function () { alignInitialHash(false); });
  } else {
    highlightHashTarget();
  }
  addEventListener('hashchange', function () {
    var el = resolveHashTarget();
    highlightTarget(el);
    if (el) scrollToElement(el, 'auto');
  });
  addEventListener('popstate', function () {
    var el = resolveHashTarget();
    highlightTarget(el);
    if (el) scrollToElement(el, 'auto');
  });
  addEventListener('pageshow', function (e) {
    if (e.persisted) highlightHashTarget();
  });
  doc.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href^="#"]');
    if (!a || a.getAttribute('href').length < 2) return;
    var id = a.getAttribute('href').slice(1);
    try { id = decodeURIComponent(id); } catch (err) {}
    var t = doc.getElementById(id);
    if (!t || a.hasAttribute('data-route')) return;
    e.preventDefault();
    userScrolled = false;
    highlightTarget(t);
    scrollToElement(t, reduce ? 'auto' : 'smooth');
    if (location.hash !== '#' + t.id) {
      try { history.pushState(null, '', '#' + t.id); } catch (err) { history.replaceState(null, '', '#' + t.id); }
    }
  });

  /* ---- 6. MV (click to load, audited thumbnail profile + fallback) ---- */
  var YT_TH = (function () {
    var m = {}, g = {
      m: '0Dkw4PRJUiM KbGPM9jFeGg',
      s: '-6onmW9MTzI -7P1eN8HvKM 2MNL2mU8pBE 2iKRxczFkOI 3PnCgAlmK3Q 42JXfCgYfiU 43D_nBGfuGY 6BsZ1d9UE5I 6yTYBGM1KEk 7aJmUeLMZi4 AfjteCMzYUo BASmTe-x-Ok C4SJ-76spgE E7nyN9umqtM EXxaBXKjl6Q EoQVLCwtBvI FT-ZznCDJig FTvXSNFmeVE Ic3rQpzXXqo JHlX4MtHSeU NhqqKETgBO0 PFLT4PFDMoo PndExyZsuYA R-fvEOVuVfA RqEcYIqy-nE SalC2mBb1QQ Y75smndGzUs _B09-nM3knE aAvIOqHkSz0 bjhahucrOHM datXpA5tja0 gj5Nu6feFTQ iChN-rnCEqE kCNpOe5S1B4 s8eLpnWweTU v58Gidyv55U wZlgIGsT-Ns',
      h: '-l5yolGZox4 13jH7X4aKi8 2RM2YEzN010 51CH3dPaWXc 5K8ZuLYG0yo 94uxNQqmknk AMWDAuPx26Q BXuR4yTV2mc Eze6-eHmtJg I34Zdec6RWk LrwC2Xu2POs NpvqhtvTcmc QLJxdkl5wJI UiYl1r5m5a0 adI0F9wWZ_8 algaC2jhu8s cdMEZkGW2PA gPTFyx2R46w h-kQw4JqCHE l1AlDdC95l4 o4aDZ2zv9as',
      S: '3Um_xMmE8OA 4wuWJ7GAc2s Nxwt_s1lM04 Qg8-a4xq_o8 bH1u6maQZEg mdo-oEZ5_24',
      H: '6J1sPwGCH5w 7awhzclrBMc B7T4NNNWeHg DIWRNAR-Od0 ES_nVKx9ZIk GYmu0pLeU_c JnSryjy5eNw KrCsRH9I5qQ PWNNBagSiu4 QzJ_QUc-ygk SC6fWmtzGf0 SWYwl0vIV60 YapsFDcGe_s Z3_dPG7SQOU bkDLvKgI-dQ cyQckfvFcXI gV-F23mqKhU hGsNLE45uWE l1-D43s6D_A mf-RrGndfC8 skTm1_kwR8w'
    };
    Object.keys(g).forEach(function (k) { g[k].split(' ').forEach(function (vid) { m[vid] = k; }); });
    return m;
  })();
  $$('.mv[data-yt]').forEach(function (box) {
    var id = box.getAttribute('data-yt'), title = box.getAttribute('data-title') || '공식 영상',
        play = box.getAttribute('data-play') || '공식 영상 재생';
    var prof = YT_TH[id] || 'x';
    var chain = (prof === 'h' || prof === 'H') ? ['hqdefault']
      : ((prof === 's' || prof === 'S') ? ['sddefault', 'hqdefault'] : ['maxresdefault', 'sddefault', 'hqdefault']);
    box.setAttribute('data-thumb-fit', (prof === 'S' || prof === 'H') ? 'contain' : 'cover');
    var idx = 0;
    var srcOf = function (v) { return 'https://i.ytimg.com/vi/' + esc(id) + '/' + v + '.jpg'; };
    box.innerHTML = '<img src="' + srcOf(chain[0]) + '"' + (prof === 'm' ? ' class="mv-trim-matte"' : '') +
      ' alt="" loading="lazy" decoding="async">' +
      '<button type="button" aria-label="' + esc(title) + ' 재생"><span>' + esc(play) + '</span></button>';
    var th = $('img', box);
    var nextThumb = function () {
      idx++;
      if (idx < chain.length) {
        th.classList.remove('mv-trim-matte');
        th.src = srcOf(chain[idx]);
      } else {
        th.remove();
      }
    };
    th.addEventListener('error', nextThumb);
    th.addEventListener('load', function () {
      if (th.naturalWidth <= 120 && th.naturalHeight <= 90 && idx + 1 < chain.length) {
        nextThumb();
        return;
      }
      if (prof === 'x' && th.naturalWidth && th.naturalHeight && (th.naturalWidth / th.naturalHeight) < 1.5) {
        box.setAttribute('data-thumb-fit', 'contain');
      }
    });
    $('button', box).addEventListener('click', function () {
      box.innerHTML = '<iframe src="https://www.youtube-nocookie.com/embed/' + esc(id) + '?autoplay=1" title="' + esc(title) +
        '" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen></iframe>';
    });
  });

  /* ---- 7. Cover switch & Edition switch ------------------------------- */
  doc.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-cover-src]');
    if (!b) return;
    var box = b.closest('[data-cover-switch]'), img = $('img', box), cap = $('figcaption', box);
    $$('[data-cover-src]', box).forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
    img.src = b.getAttribute('data-cover-src'); img.alt = b.getAttribute('data-cover-alt') || img.alt;
    if (cap) cap.innerHTML = b.getAttribute('data-cover-caption') || '';
  });
  doc.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-ed-src]');
    if (!b) return;
    var card = b.closest('.card'), img = $('[data-card-cover] img', card);
    $$('[data-ed-src]', card).forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
    img.src = b.getAttribute('data-ed-src');
  });

  /* ---- 8. Setlist / LIVE CD export & Tabs ----------------------------- */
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
      if (t) { show(t); requestAnimationFrame(function () { scrollToElement(el, 'auto'); }); return true; }
      return false;
    };
    if (!fromHash()) show(tabs.find(function (x) { return x.getAttribute('aria-selected') === 'true'; }) || tabs[0]);
    addEventListener('hashchange', fromHash);
  });

  /* ---- 9. Pager & Demo Cards ------------------------------------------ */
  var D = disco();
  function visibleCats() { return D.categories.filter(function (c) { return c.enabled; }).sort(function (a, b) { return a.order - b.order; }); }
  function worksIn(cat) { return D.works.filter(function (w) { return w.category === cat; }); }
  function visibleWorks() { var ids = visibleCats().map(function (c) { return c.id; }); return D.works.filter(function (w) { return ids.indexOf(w.category) > -1; }); }
  function stats() {
    var all = visibleWorks(), ws = all.filter(function (w) { return w.category !== 'singles' && w.category !== 'live-video'; }), sg = all.filter(function (w) { return w.category === 'singles'; });
    return {
      works: ws.length, singles: sg.length, videos: all.filter(function (w) { return w.category === 'live-video'; }).length,
      pages: all.filter(function (w) { return w.pageStatus === 'v5'; }).length,
      songs: D.songCount || 0, trackItems: D.trackItems || 0,
      editions: ws.reduce(function (n, w) { return n + (w.editions || []).length; }, 0),
      tracks: ws.reduce(function (n, w) { return n + (w.tracks || []).length; }, 0),
      worksWithTracks: ws.filter(function (w) { return (w.tracks || []).length; }).length,
      archived: D.works.length - all.length
    };
  }
  window.SPHILATZ_STATS = function () { return D ? stats() : null; };
  function koTitle(w) { return (w.titleKoStatus === 'legacy' || w.titleKoStatus === 'confirmed') ? w.titleKo : ''; }
  function workDate(w) { return w.dateNote ? '발매일 미표기' : fmtDate(w.date) + (w.dateKind === 'theatrical' ? ' 극장 공개' : ''); }
  function findTitle(id) { var w = D && D.works.find(function (x) { return x.id === id; }); return w ? w.title : id; }
  function coverTerm(w) {
    if (!w) return '커버 아트';
    if (w.category === 'singles') return '싱글 표지';
    if (w.category === 'live-video') return '영상물 표지';
    return '앨범 아트';
  }
  function coverSwitchLabel(w) {
    if (!w) return '커버 아트 전환';
    if (w.category === 'singles') return '표지 전환';
    if (w.category === 'live-video') return '영상물 표지 전환';
    return '앨범 아트 전환';
  }
  function coverBox(w, extra, decorative) {
    var ct = coverTerm(w);
    if (!w.cover) return '<div class="cover is-empty' + (extra ? ' ' + extra : '') + '" data-album="' + esc(tkey(w)) + '"' + (decorative ? ' aria-hidden="true"' : ' role="img" aria-label="' + esc(w.title) + ' (' + esc(ct) + ' 준비 중)"') + '><span' + langAttr(w.title) + '>' + esc(w.title) + '<small>' + esc(ct) + ' 준비 중</small></span></div>';
    return '<div class="cover' + (w.coverFit === 'contain' || extra === 'is-contain' ? ' is-contain' : '') + '" data-card-cover><img src="' + esc(coverSrc(w.cover)) + '" alt="' + (decorative ? '' : esc(w.title) + ' ' + esc(ct)) + '" loading="lazy" decoding="async" width="480" height="480"></div>';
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
    return '<article class="card" data-album="' + esc(tkey(w)) + '">' +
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
      (eds.length && !opt.noEditions ? '<div class="ed" role="group" aria-label="' + esc(coverSwitchLabel(w)) + '">' +
        '<button type="button" aria-pressed="true" data-ed-src="' + esc(coverSrc(w.cover)) + '">오리지널 ' + w.date.slice(0, 4) + '</button>' +
        eds.map(function (e) { return '<button type="button" aria-pressed="false" data-ed-src="' + esc(coverSrc(e.cover)) + '">' + esc(e.label) + ' ' + e.date.slice(0, 4) + '</button>'; }).join('') +
        '</div>' : '') +
      '</article>';
  }

  var pager = $('[data-pager]');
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
        return '<a class="' + dir + (h.ext ? ' ext' : '') + '" href="' + esc(h.href) + '"' + (h.ext ? ' rel="noopener"' : '') + ' data-album="' + esc(tkey(w)) + '">' +
          (dir === 'prev' ? coverBox(w, w.coverFit === 'contain' ? 'is-contain' : '', true) : '') +
          '<span><small>' + (dir === 'prev' ? '← 이전' : '다음 →') + ' · ' + esc(lab(w)) + '</small><b' + langAttr(w.title) + '>' + esc(w.title) + '</b></span>' +
          (dir === 'next' ? coverBox(w, w.coverFit === 'contain' ? 'is-contain' : '', true) : '') + '</a>';
      };
      if (i > -1) pager.innerHTML = cell(same[i - 1], 'prev') + cell(same[i + 1], 'next');
    }
  }

  var demo = $('#demo-cards');
  if (demo && D) {
    demo.innerHTML = ['kettle', 'sora-no-tobikata', 'kachofugetsu-plus', 'cyclehit-box-1991-2017', 'recycle-greatest-hits'].map(function (id) {
      var found = D.works.find(function (w) { return w.id === id; });
      return found ? cardHTML(found) : '';
    }).join('');
  }

  /* ---- 10. Discography App + AG-04 §7 Responsive Category Strip ------- */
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
      cat: 'all', q: getParam('q') || '', fmt: 'all', sub: 'all',
      arrange: store('sphilatz-disco-arrange') === 'chrono' ? 'chrono' : 'grouped',
      sort: store('sphilatz-disco-sort') === 'old' ? 'old' : 'new',
      view: store('sphilatz-disco-view') === 'list' ? 'list' : 'grid'
    };
    var fromHash = function () { var h = location.hash.slice(1); state.cat = cats2.some(function (c) { return c.id === h; }) ? h : 'all'; };
    fromHash();
    var chipBox = $('#disco-cats'), out = $('#disco-out'), count = $('#disco-count'), q = $('#disco-q');
    if (q && state.q) q.value = state.q;
    chipBox.innerHTML = '<a class="chip" href="#all" data-route data-cat="all">All<span class="count">' + visibleWorks().length + '</span></a>' +
      cats2.map(function (c) {
        return '<a class="chip" href="#' + c.id + '" data-route data-cat="' + c.id + '">' + esc(c.label) + '<span class="count">' + worksIn(c.id).length + '</span></a>';
      }).join('');

    /* AG-04 §7 Category Strip Controller (Mobile overflow + chevron scroll + edge hints + auto-scroll selected) */
    var catStrip = chipBox.closest('.cat-strip');
    var btnPrev = catStrip ? $('.cat-nav-btn--prev', catStrip) : null;
    var btnNext = catStrip ? $('.cat-nav-btn--next', catStrip) : null;
    function syncCatStrip() {
      if (!catStrip) return;
      var overflowing = chipBox.scrollWidth > chipBox.clientWidth + 2;
      catStrip.classList.toggle('is-overflowing', overflowing);
      if (!overflowing) {
        catStrip.classList.remove('has-left', 'has-right');
        return;
      }
      var sl = chipBox.scrollLeft;
      var maxSl = chipBox.scrollWidth - chipBox.clientWidth;
      var canL = sl > 4;
      var canR = sl < maxSl - 4;
      catStrip.classList.toggle('has-left', canL);
      catStrip.classList.toggle('has-right', canR);
      if (btnPrev) btnPrev.disabled = !canL;
      if (btnNext) btnNext.disabled = !canR;
    }
    if (catStrip) {
      chipBox.addEventListener('scroll', syncCatStrip, { passive: true });
      addEventListener('resize', syncCatStrip, { passive: true });
      if (btnPrev) btnPrev.addEventListener('click', function () {
        chipBox.scrollBy({ left: -Math.max(160, Math.round(chipBox.clientWidth * 0.72)), behavior: reduce ? 'auto' : 'smooth' });
      });
      if (btnNext) btnNext.addEventListener('click', function () {
        chipBox.scrollBy({ left: Math.max(160, Math.round(chipBox.clientWidth * 0.72)), behavior: reduce ? 'auto' : 'smooth' });
      });
      chipBox.addEventListener('focusin', function (e) {
        var c = e.target.closest && e.target.closest('[data-cat]');
        if (c && chipBox.scrollWidth > chipBox.clientWidth + 2 && c.scrollIntoView) {
          c.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'nearest', inline: 'nearest' });
        }
      });
      if (typeof ResizeObserver !== 'undefined') {
        try { new ResizeObserver(syncCatStrip).observe(chipBox); } catch (e) {}
      }
    }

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
      return '<tr data-album="' + esc(tkey(w)) + '"><td class="thumb">' + coverBox(w, 'is-contain', true) + '</td><td class="t">' +
        (h ? '<a href="' + esc(h.href) + '"' + (h.ext ? ' class="ext" rel="noopener"' : '') + '>' + title + '</a>' : title) +
        (sub ? '<small>' + sub + '</small>' : '') + '</td>' +
        '<td class="hide-s">' + esc(typeLabel(w)) + '</td><td class="r num">' + workDate(w) + '</td><td class="r hide-s num">' + (w.tracks ? w.tracks.length : (w.trackCount || '—')) + '</td></tr>';
    };
    var block = function (items) {
      if (state.view === 'grid') return '<div class="grid">' + items.map(function (x) { return cardHTML(x.w, { match: x.s.match }); }).join('') + '</div>';
      return '<div class="table-wrap"><table class="list"><thead><tr><th class="thumb"><span class="sr-only">커버 아트</span></th><th>제목</th><th class="hide-s">유형</th><th class="r">발매일</th><th class="r hide-s">곡</th></tr></thead><tbody>' +
        items.map(rowHTML).join('') + '</tbody></table></div>';
    };
    var fmtSeg = function () {
      return '<div class="seg disco-fmt" role="group" aria-label="싱글 형태">' + [['all', '전체'], ['cd', 'CD 발매'], ['digital', '디지털 싱글']].map(function (f) {
        return '<button type="button" data-fmt="' + f[0] + '" aria-pressed="' + (state.fmt === f[0]) + '">' + f[1] + '</button>'; }).join('') + '</div>';
    };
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
      var activeChip = null;
      $$('[data-cat]', chipBox).forEach(function (c) {
        var on = c.getAttribute('data-cat') === state.cat;
        c.setAttribute('aria-current', String(on));
        if (on) activeChip = c;
      });
      if (activeChip && chipBox.scrollWidth > chipBox.clientWidth + 2 && activeChip.scrollIntoView) {
        activeChip.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'nearest', inline: 'center' });
      }
      syncCatStrip();
      [['arrange', state.arrange], ['sort', state.sort], ['view', state.view]].forEach(function (p) {
        $$('[data-' + p[0] + ']').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-' + p[0]) === p[1])); });
      });
      var scope = state.cat === 'all' ? cats2 : cats2.filter(function (c) { return c.id === state.cat; });
      var items = [];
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
    var tmr;
    if (q) q.addEventListener('input', function () { clearTimeout(tmr); tmr = setTimeout(function () { state.q = q.value.trim(); render(); }, 120); });
    ['arrange', 'sort', 'view'].forEach(function (k) {
      $$('[data-' + k + ']').forEach(function (b) { b.addEventListener('click', function () { state[k] = b.getAttribute('data-' + k); store('sphilatz-disco-' + k, state[k]); render(); }); });
    });
    render();
    setTimeout(syncCatStrip, 60);
  }

  /* ---- 11. Songs Index Filter ----------------------------------------- */
  var songsTbl = $('#songs-table');
  if (songsTbl) {
    var sq = $('#songs-q'), scnt = $('#songs-count'), sbtns = $$('[data-song-filter]');
    var sFilter = 'all';
    if (sq && getParam('q')) sq.value = getParam('q');
    var rows = $$('tbody tr', songsTbl);
    var applySongs = function () {
      var qv = sq ? norm(sq.value.trim()) : '';
      var shown = 0;
      rows.forEach(function (tr) {
        var okQ = !qv || norm(tr.getAttribute('data-search') || tr.textContent).indexOf(qv) !== -1;
        var okF = sFilter === 'all' || (sFilter === 'mv' && tr.getAttribute('data-mv') === '1') || (sFilter === 'live' && tr.getAttribute('data-live') === '1') || (sFilter === 'res' && tr.getAttribute('data-res') === '1');
        var vis = okQ && okF;
        tr.hidden = !vis;
        if (vis) shown++;
      });
      if (scnt) scnt.textContent = '표시 ' + shown + ' / ' + rows.length + '곡';
    };
    if (sq) sq.addEventListener('input', applySongs);
    sbtns.forEach(function (b) {
      b.addEventListener('click', function () {
        sFilter = b.getAttribute('data-song-filter');
        sbtns.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
        applySongs();
      });
    });
    applySongs();
  }

  /* ---- 12. Timeline Filter -------------------------------------------- */
  var tlList = $('#timeline-list');
  if (tlList) {
    var tbtns = $$('[data-tl-cat]'), titems = $$('li[data-cat]', tlList), tcnt = $('#timeline-count');
    var applyTl = function (cat) {
      var n = 0;
      titems.forEach(function (li) {
        var vis = cat === 'all' || li.getAttribute('data-cat') === cat;
        li.hidden = !vis; if (vis) n++;
      });
      if (tcnt) tcnt.textContent = '표시 ' + n + ' / ' + titems.length + '건';
    };
    tbtns.forEach(function (b) {
      b.addEventListener('click', function () {
        tbtns.forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
        applyTl(b.getAttribute('data-tl-cat'));
      });
    });
    applyTl('all');
  }

  /* ---- 13. References Filter ------------------------------------------ */
  var refList = $('#refs-list');
  if (refList) {
    var rq = $('#refs-q'), ritems = $$('li', refList), rcnt = $('#refs-count');
    var applyRefs = function () {
      var qv = rq ? norm(rq.value.trim()) : '';
      var n = 0;
      ritems.forEach(function (li) {
        var vis = !qv || norm(li.textContent).indexOf(qv) !== -1;
        li.hidden = !vis; if (vis) n++;
      });
      if (rcnt) rcnt.textContent = '표시 ' + n + ' / ' + ritems.length + '건';
    };
    if (rq) rq.addEventListener('input', applyRefs);
    applyRefs();
  }

  /* ---- 14. Research Archive Dossier (KO/JA/Both + Scroll Anchor + Expand All) */
  var dossiers = $$('.research-dossier');
  if (dossiers.length) {
    var RES_LANG_KEY = 'sphilatz-research-lang';
    var savedLang = store(RES_LANG_KEY);
    if (savedLang !== 'ko' && savedLang !== 'ja' && savedLang !== 'both') savedLang = 'ko';

    function findAnchorPara() {
      var off = calcStickyOffset();
      var paras = $$('[data-para-key]');
      var best = null, bestDist = 1e9;
      for (var i = 0; i < paras.length; i++) {
        var el = paras[i];
        if (!el.offsetParent) continue;
        var rect = el.getBoundingClientRect();
        if (rect.bottom < off) continue;
        var d = Math.abs(rect.top - off);
        if (d < bestDist) { bestDist = d; best = el; }
        if (rect.top >= off) break;
      }
      return best ? { el: best, top: best.getBoundingClientRect().top } : null;
    }

    function applyResearchLang(lang, preserveScroll) {
      var anchor = preserveScroll ? findAnchorPara() : null;
      dossiers.forEach(function (d) {
        d.setAttribute('data-research-lang', lang);
        $$('[data-res-lang]', d).forEach(function (b) {
          b.setAttribute('aria-pressed', String(b.getAttribute('data-res-lang') === lang));
        });
      });
      if (anchor && anchor.el) {
        var newTop = anchor.el.getBoundingClientRect().top;
        var delta = newTop - anchor.top;
        if (Math.abs(delta) > 2) window.scrollBy(0, delta);
      }
    }

    applyResearchLang(savedLang, false);

    dossiers.forEach(function (d) {
      $$('[data-res-lang]', d).forEach(function (btn) {
        btn.addEventListener('click', function () {
          var lang = btn.getAttribute('data-res-lang') || 'ko';
          store(RES_LANG_KEY, lang);
          applyResearchLang(lang, true);
        });
      });
      var expBtn = $('[data-res-expand-all]', d);
      if (expBtn) {
        expBtn.addEventListener('click', function () {
          var secs = $$('details.res-sec', d);
          var openNow = expBtn.getAttribute('aria-expanded') === 'true';
          var next = !openNow;
          secs.forEach(function (s) { s.open = next; });
          expBtn.setAttribute('aria-expanded', String(next));
          expBtn.innerHTML = next
            ? '<span class="rl-ko">섹션 모두 접기</span><span class="rl-ja" lang="ja">すべて閉じる</span>'
            : '<span class="rl-ko">섹션 모두 펼치기</span><span class="rl-ja" lang="ja">すべて開く</span>';
        });
      }
    });
  }

  /* ---- 15. Biography Reading Progress, Sticky TOC & Mobile Collapsible TOC ---- */
  var bioArticle = $('.bio-article');
  if (bioArticle) {
    var progBar = $('#bio-progress .bio-progress-bar');
    if (progBar) {
      var progTick = false;
      var syncProgress = function () {
        progTick = false;
        var rect = bioArticle.getBoundingClientRect();
        var total = Math.max(1, bioArticle.offsetHeight - window.innerHeight * 0.65);
        var passed = Math.max(0, -rect.top);
        var pct = Math.max(0, Math.min(100, (passed / total) * 100));
        progBar.style.width = pct.toFixed(1) + '%';
      };
      addEventListener('scroll', function () {
        if (!progTick) { progTick = true; requestAnimationFrame(syncProgress); }
      }, { passive: true });
      addEventListener('resize', syncProgress, { passive: true });
      syncProgress();
    }

    var bioToggle = $('#bio-toc-toggle'), bioPanel = $('#bio-toc-mobile-panel');
    if (bioToggle && bioPanel) {
      var setBioToc = function (open) {
        bioPanel.hidden = !open;
        bioToggle.setAttribute('aria-expanded', String(open));
      };
      bioToggle.addEventListener('click', function () {
        setBioToc(bioPanel.hidden);
      });
      bioPanel.addEventListener('click', function (e) {
        if (e.target.closest && e.target.closest('a[href^="#"]')) setBioToc(false);
      });
      doc.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && !bioPanel.hidden) {
          setBioToc(false);
          bioToggle.focus();
        }
      });
    }

    var bioLinks = $$('#bio-toc-nav a[href^="#"], #bio-toc-mobile-panel a[href^="#"]');
    var bioSections = $$('.bio-section[id]');
    if (bioLinks.length && bioSections.length && 'IntersectionObserver' in window) {
      var setBioCurrent = function (id) {
        bioLinks.forEach(function (a) {
          if (a.getAttribute('href') === '#' + id) {
            a.setAttribute('aria-current', 'location');
          } else {
            a.removeAttribute('aria-current');
          }
        });
      };
      var bioIo = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting) setBioCurrent(en.target.id);
        });
      }, { rootMargin: '-90px 0px -72% 0px' });
      bioSections.forEach(function (s) { bioIo.observe(s); });
      if (location.hash && location.hash.length > 1) {
        setBioCurrent(location.hash.slice(1));
      } else {
        setBioCurrent(bioSections[0].id);
      }
    }
  }
})();
