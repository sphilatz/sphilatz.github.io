/* ==========================================================================
   SPHILATZ MUSIC ARCHIVE — Lyrics Card System v2 (STEP AG-04 Production)
   - Independent 3-layer toggles: 원문 (o) · 발음 (r) · 번역 (k) — all 7 non-empty combos
   - Minimum-1-active guard (aria-disabled="true" + polite aria-live announcement)
   - Non-color-only active indicator (inline check/circle SVG inside each toggle)
   - Preserves {漢字|かんじ} -> <ruby><rp>(</rp><rt>...</rt><rp>)</rp></ruby>
   - Graceful handling of partial / missing layer data (never fabricates lines)
   - Global UI preference persistence in localStorage['sphilatz-lyrics'] (UI state only)
   - Per-card independent fold/expand preserving selected display layers & track title
   ========================================================================== */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement;
  var LYR_KEY = 'sphilatz-lyrics';
  var LAYERS = ['o', 'r', 'k'];
  var LAYER_META = {
    o: { short: '원문', full: '일본어 원문' },
    r: { short: '발음', full: '한글 발음' },
    k: { short: '번역', full: '한국어 번역' }
  };
  var SVG_CHECK = '<svg class="ic ic--xs" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 13l4 4L19 7"/></svg>';
  var SVG_CIRCLE = '<svg class="ic ic--xs" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="7"/></svg>';
  var SVG_CHEVRON = '<svg class="ic ic--sm" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>';

  function esc(v) {
    return String(v == null ? '' : v).replace(/[&<>"']/g, function (ch) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch];
    });
  }
  function store(k, v) {
    try {
      if (v === undefined) return localStorage.getItem(k);
      localStorage.setItem(k, v);
    } catch (e) { return null; }
  }

  function renderJa(str) {
    var s = String(str == null ? '' : str);
    var re = /\{([^{}|]+)\|([^{}|]+)\}/g;
    var out = [], pos = 0, m;
    while ((m = re.exec(s)) !== null) {
      out.push(esc(s.slice(pos, m.index)));
      out.push('<ruby>' + esc(m[1]) + '<rp>(</rp><rt>' + esc(m[2]) + '</rt><rp>)</rp></ruby>');
      pos = m.index + m[0].length;
    }
    out.push(esc(s.slice(pos)));
    return out.join('');
  }

  function buildCardHTML(rec, opts) {
    opts = opts || {};
    if (!rec || !rec.stanzas || !rec.stanzas.length) return '';
    var trackAnchor = rec.track || opts.id || 'track-00';
    var cid = opts.cardId || ('lyrics-' + trackAnchor);
    var title = rec.title || opts.title || '';
    var titleLang = opts.titleLang || 'ja';
    var stanzas = rec.stanzas;

    var totalLines = 0, hasO = 0, hasR = 0, hasK = 0;
    var bodyHtml = stanzas.map(function (st, si) {
      var linesHtml = st.map(function (ln, li) {
        totalLines++;
        var o = ln[0] || '', r = ln[1] || '', k = ln[2] || '';
        if (o) hasO++;
        if (r) hasR++;
        if (k) hasK++;
        return '<p class="ln" data-stanza="' + si + '" data-line="' + li + '">' +
          (o ? '<span class="o" lang="ja">' + renderJa(o) + '</span>' : '') +
          (r ? '<span class="r">' + esc(r) + '</span>' : '') +
          (k ? '<span class="k">' + esc(k) + '</span>' : '') +
        '</p>';
      }).join('');
      return '<div class="stanza">' + linesHtml + '</div>';
    }).join('');

    var avail = { o: hasO > 0, r: hasR > 0, k: hasK > 0 };
    var missingNames = [];
    if (!avail.r) missingNames.push('한글 발음');
    if (!avail.k) missingNames.push('한국어 번역');

    var partialNotice = '';
    if (missingNames.length) {
      partialNotice = '<div class="lyrics-notice-bar" role="note">' +
        esc(missingNames.join(' · ')) + ' 데이터가 아직 등록되지 않아 제공 가능한 항목만 표시합니다.' +
      '</div>';
    } else if (hasR < totalLines || hasK < totalLines) {
      var missR = totalLines - hasR, missK = totalLines - hasK;
      var parts = [];
      if (missR > 0) parts.push('발음 ' + missR + '줄');
      if (missK > 0) parts.push('번역 ' + missK + '줄');
      partialNotice = '<div class="lyrics-notice-bar" role="note">일부 행(' + esc(parts.join(' · ')) + ')은 원문만 수록되어 있습니다.</div>';
    }

    var legendParts = [];
    if (avail.o) legendParts.push('일본어 원문');
    if (avail.r) legendParts.push('한글 발음');
    if (avail.k) legendParts.push('한국어 번역');
    var legendText = legendParts.join(' · ');
    if (opts.note) legendText += ' · ' + opts.note;

    var layerBtns = LAYERS.map(function (k) {
      var m = LAYER_META[k];
      if (!avail[k]) {
        return '<button type="button" data-layer="' + k + '" data-unavailable="true" aria-pressed="false" disabled title="' + esc(m.full) + ' 데이터 없음">' +
          '<span class="lyr-chk" aria-hidden="true">' + SVG_CIRCLE + '</span><span>' + esc(m.short) + '</span></button>';
      }
      return '<button type="button" data-layer="' + k + '" aria-pressed="true" title="' + esc(m.full) + ' 표시 전환">' +
        '<span class="lyr-chk" aria-hidden="true">' + SVG_CHECK + '</span><span>' + esc(m.short) + '</span></button>';
    }).join('');

    var edAttr = rec.edition ? ' data-edition="' + esc(rec.edition) + '"' : '';
    var trackRefHtml = title
      ? '<span class="lyrics-track-ref" lang="' + esc(titleLang) + '">' + esc(title) + '</span>'
      : '';

    return (
      '<section class="lyrics is-folded" id="' + esc(cid) + '" aria-labelledby="' + esc(cid) + '-h" ' +
        'data-lyrics-card data-lines="' + totalLines + '" data-stanzas="' + stanzas.length + '" data-avail="' + (avail.o ? 'o' : '') + (avail.r ? 'r' : '') + (avail.k ? 'k' : '') + '"' + edAttr + '>' +
        '<div class="lyrics-head">' +
          '<div class="lyrics-meta-group">' +
            '<h4 class="lyrics-title" id="' + esc(cid) + '-h"><span>가사</span>' + trackRefHtml + '</h4>' +
            '<span class="lyrics-legend">' + esc(legendText) + '</span>' +
          '</div>' +
          '<div class="lyrics-tools" hidden>' +
            '<div class="lyrics-layers" role="group" aria-label="가사 표시 항목 독립 선택">' + layerBtns + '</div>' +
            '<button class="lyrics-fold" type="button" aria-expanded="false" aria-controls="' + esc(cid) + '-body">' +
              '<span class="fold-label">펼치기</span><span class="fold-chevron" aria-hidden="true">' + SVG_CHEVRON + '</span>' +
            '</button>' +
          '</div>' +
        '</div>' +
        '<div class="lyrics-body" id="' + esc(cid) + '-body" hidden>' + bodyHtml + '</div>' +
        partialNotice +
      '</section>'
    );
  }

  function readPref() {
    var p = {};
    try { p = JSON.parse(store(LYR_KEY) || '{}') || {}; } catch (e) { p = {}; }
    var out = { o: p.o !== false, r: p.r !== false, k: p.k !== false };
    if (!out.o && !out.r && !out.k) out.o = true;
    return out;
  }

  function applyPref(p) {
    var shown = LAYERS.filter(function (k) { return p[k]; }).length;
    LAYERS.forEach(function (k) { root.classList.toggle('lyr-hide-' + k, !p[k]); });
    Array.prototype.slice.call(doc.querySelectorAll('.lyrics-layers [data-layer]')).forEach(function (btn) {
      if (btn.getAttribute('data-unavailable') === 'true') {
        btn.setAttribute('aria-pressed', 'false');
        return;
      }
      var k = btn.getAttribute('data-layer');
      var on = !!p[k];
      var isLast = on && shown === 1;
      btn.setAttribute('aria-pressed', String(on));
      btn.setAttribute('aria-disabled', String(isLast));
      btn.title = isLast ? '최소 한 항목은 표시됩니다' : (LAYER_META[k].full + (on ? ' 숨기기' : ' 표시하기'));
      var chk = btn.querySelector('.lyr-chk');
      if (chk) chk.innerHTML = on ? SVG_CHECK : SVG_CIRCLE;
    });
  }

  function setPref(next) {
    var out = { o: !!next.o, r: !!next.r, k: !!next.k };
    if (!out.o && !out.r && !out.k) out.o = true;
    store(LYR_KEY, JSON.stringify(out));
    applyPref(out);
    return out;
  }

  var bound = false;
  var liveEl = null;

  function ensureLive() {
    if (!liveEl) {
      liveEl = doc.createElement('p');
      liveEl.className = 'lyrics-live';
      liveEl.setAttribute('aria-live', 'polite');
      doc.body.appendChild(liveEl);
    }
    return liveEl;
  }

  function setCardOpen(card, open) {
    if (!card) return;
    var foldBtn = card.querySelector('.lyrics-fold');
    var bodyId = foldBtn && foldBtn.getAttribute('aria-controls');
    var body = (bodyId && doc.getElementById(bodyId)) || card.querySelector('.lyrics-body');
    if (body) body.hidden = !open;
    card.classList.toggle('is-folded', !open);
    if (foldBtn) {
      foldBtn.setAttribute('aria-expanded', String(!!open));
      var lbl = foldBtn.querySelector('.fold-label');
      if (lbl) lbl.textContent = open ? '접기' : '펼치기';
      else foldBtn.textContent = open ? '접기' : '펼치기';
    }
  }

  function initAll() {
    var cards = doc.querySelectorAll('[data-lyrics-card]');
    if (!cards.length) return;
    Array.prototype.slice.call(cards).forEach(function (card) {
      if (!card.hasAttribute('data-lyrics-init')) {
        setCardOpen(card, false);
        card.setAttribute('data-lyrics-init', 'true');
      }
    });
    Array.prototype.slice.call(doc.querySelectorAll('.lyrics-tools')).forEach(function (t) { t.hidden = false; });
    applyPref(readPref());
    if (bound) return;
    bound = true;
    ensureLive();

    doc.addEventListener('click', function (e) {
      var btn = e.target.closest && e.target.closest('.lyrics-layers [data-layer]');
      if (btn) {
        if (btn.getAttribute('data-unavailable') === 'true' || btn.disabled) return;
        var p = readPref();
        var k = btn.getAttribute('data-layer');
        var activeCount = LAYERS.filter(function (x) { return p[x]; }).length;
        if (p[k] && activeCount === 1) {
          liveEl.textContent = '최소 한 항목은 표시됩니다.';
          return;
        }
        p[k] = !p[k];
        setPref(p);
        liveEl.textContent = LAYER_META[k].full + (p[k] ? ' 표시' : ' 숨김') + ' — 전체 가사 카드에 반영';
        return;
      }

      var foldBtn = e.target.closest && e.target.closest('.lyrics-fold');
      if (foldBtn) {
        var card = foldBtn.closest('[data-lyrics-card]');
        var body = doc.getElementById(foldBtn.getAttribute('aria-controls'));
        if (!body) return;
        var willOpen = foldBtn.getAttribute('aria-expanded') !== 'true';
        setCardOpen(card, willOpen);
        liveEl.textContent = willOpen ? '가사 카드를 펼쳤습니다.' : '가사 카드를 접었습니다.';
      }
    });

    window.addEventListener('storage', function (e) {
      if (e.key === LYR_KEY) applyPref(readPref());
    });
  }

  window.SPZ_LYRICS = {
    KEY: LYR_KEY,
    renderJa: renderJa,
    buildCardHTML: buildCardHTML,
    readPref: readPref,
    applyPref: applyPref,
    setPref: setPref,
    setCardOpen: setCardOpen,
    initAll: initAll
  };

  if (doc.readyState === 'loading') {
    doc.addEventListener('DOMContentLoaded', initAll);
  } else {
    initAll();
  }
})();
