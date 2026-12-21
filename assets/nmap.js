/* Neighborhood map for the area pages.

   Markup:  <div class="nmap" data-key="phr"></div> and a <script> that sets window.NMAP.phr to the
            area's data (written by tools/build_area.py):
              area  the area outline, as rings of [lat, lng]
              nb    every neighborhood: n name, p rings, u guide link, g gated, b builder, y build years,
                    h homes, s closest elementary, d miles to it, k sales in 12 months, m 12-month median,
                    r what those homes sold for, f sales in 5 years, yr [first, last] year built
              sch   school pins inside the area; pl parks and shopping pins
            Everything but n and p is optional: a filter, a line on the card or a whole pin layer simply
            does not appear when the data for it is missing, so no page shows a figure it does not have.

   Look:    this site's slate-blue, a shade per neighborhood, gated ones outlined with a dash, names once
            you zoom in, a searchable list beside the map, and the sold figures on a card when you tap one.

   Needs Leaflet and /assets/basemap.js first, and /assets/nmap.css. */
(function () {
  var SHADES = ['#0b5c8c', '#2e7ba8', '#0a4a72', '#4f97bd', '#17688f', '#063a5c', '#3d89b2', '#1b5478'];
  var LABEL_ZOOM = 15, PHONE = '+18584366585', EMAIL = 'sez@carmelvalley.com';
  var LOCK = '<svg class="nm-lock" viewBox="0 0 12 14" aria-hidden="true"><path d="M3 6V4.2a3 3 0 0 1 6 0V6" fill="none" stroke="currentColor" stroke-width="1.6"/><rect x="1.5" y="6" width="9" height="7" rx="1.6" fill="currentColor"/></svg>';
  var touch = window.matchMedia('(pointer: coarse)').matches;

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  function ask(name) {
    var msg = 'Hi Sez, I have a question about ' + name + ' in Carmel Valley: ';
    return touch ? 'sms:' + PHONE + '?&body=' + encodeURIComponent(msg)
      : 'mailto:' + EMAIL + '?subject=' + encodeURIComponent(name + ', Carmel Valley') + '&body=' + encodeURIComponent(msg);
  }

  // the card shown when a neighborhood is tapped: only the facts this area actually has
  function card(o) {
    var f = [];
    if (o.b || o.y) f.push(['Built', (o.b ? esc(o.b) : '') + (o.b && o.y ? ', ' : '') + (o.y ? esc(o.y) : '')]);
    else if (o.yr) f.push(['Built', o.yr[0] === o.yr[1] ? o.yr[0] : o.yr[0] + '&ndash;' + o.yr[1]]);
    if (o.h) f.push(['Homes', o.h + ' houses']);
    if (o.k) {
      f.push(['Sold, last 12 months', o.k + (o.k === 1 ? ' home' : ' homes')]);
      if (o.m && o.k > 1) f.push(['Median', o.m]);
      if (o.r) f.push([o.k > 1 ? 'Sold for' : 'Sold at', o.r]);
    } else {
      f.push(['Sold, last 12 months', 'None' + (o.f ? ' <span>' + o.f + ' in the last 5 years</span>' : '')]);
    }
    if (o.s) f.push(['Closest elementary', esc(o.s) + (o.d ? ' <span>' + o.d + ' mi</span>' : '')]);
    var tags = o.g ? '<span class="nm-tag gated">' + LOCK + 'Gated</span>' : '';
    var see = o.u ? '<a class="nm-btn" href="' + esc(o.u) + '"><span class="lg">See ' + esc(o.n) + '</span><span class="sm">See homes</span></a>' : '';
    return '<div class="nm-card">' + (tags ? '<div class="nm-tags">' + tags + '</div>' : '') + '<h3>' + esc(o.n) + '</h3>' +
      '<dl>' + f.map(function (x) { return '<div><dt>' + x[0] + '</dt><dd>' + x[1] + '</dd></div>'; }).join('') + '</dl>' +
      '<div class="nm-acts">' + see + '<a class="nm-btn ghost" href="' + ask(o.n) + '"><span class="lg">Ask Sez about ' + esc(o.n) + '</span><span class="sm">Ask Sez</span></a></div></div>';
  }

  function init(el, D) {
    var map = L.map(el.querySelector('.nm-canvas'), { scrollWheelZoom: false, zoomSnap: 0.25, dragging: !touch, tap: false });
    map.attributionControl.setPrefix(false);   // the map data credit itself stays: OpenStreetMap's licence asks for it
    var base = window.CVBase ? CVBase(map, { places: false, start: 'light' }) : null;
    if (!base) L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '&copy; OpenStreetMap' }).addTo(map);

    // everything outside the area fades back, so the eye stays on it
    var outline = null;
    if (D.area && D.area.length) {
      var world = [[85, -180], [85, 180], [-85, 180], [-85, -180]];
      L.polygon([world].concat(D.area), { stroke: false, fillColor: '#eef1f3', fillOpacity: 0.66, interactive: false }).addTo(map);
      outline = L.polygon(D.area, { color: '#344a57', weight: 2, dashArray: '6 5', fill: false, interactive: false }).addTo(map);
    }

    var layers = [], active = null;
    function style(x, hover) {
      if (x.dim && !hover && x !== active) return { color: '#ffffff', weight: 1, opacity: 0.5, dashArray: x.o.g ? '5 4' : null, fillColor: x.shade, fillOpacity: 0.12 };
      return { color: x.o.g ? '#1c2b33' : '#ffffff', weight: x.o.g ? 2 : 1.5, opacity: 1, dashArray: x.o.g ? '5 4' : null,
        fillColor: x.shade, fillOpacity: (x === active || hover) ? 0.85 : 0.6 };
    }
    D.nb.forEach(function (o, i) {
      if (!o.p || !o.p.length) return;
      var x = { o: o, shade: SHADES[i % SHADES.length] };
      x.layer = L.polygon(o.p, style(x));
      x.layer.on('mouseover', function () { x.layer.setStyle(style(x, true)); if (x.item) x.item.classList.add('hl'); });
      x.layer.on('mouseout', function () { x.layer.setStyle(style(x)); if (x.item) x.item.classList.remove('hl'); });
      x.layer.on('click', function (e) { openCard(x, e.latlng); });
      x.label = L.marker(x.layer.getBounds().getCenter(), { interactive: false, keyboard: false,
        icon: L.divIcon({ className: 'nm-label', html: '<span>' + (o.g ? LOCK : '') + esc(o.n) + '</span>', iconSize: null }) });
      layers.push(x);
    });

    function pin(kind) {
      var svg = kind === 'school'
        ? '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 3 1 7.5 10 12l7-3.5V13h1.6V7.5z" fill="#fff"/><path d="M5 10.3v3.2c1.3 1.3 3 2 5 2s3.7-.7 5-2v-3.2L10 13z" fill="#fff"/></svg>'
        : kind === 'park'
          ? '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M10 2 5 9h3l-4 6h5v3h2v-3h5l-4-6h3z" fill="#fff"/></svg>'
          : '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 8h12l-1-4H5zM4 9v8h5v-5h2v5h5V9z" fill="#fff"/></svg>';
      return L.divIcon({ className: 'nm-pin nm-' + kind, html: svg, iconSize: [26, 26], iconAnchor: [13, 13], popupAnchor: [0, -12] });
    }
    (D.sch || []).forEach(function (s) {
      L.marker([s.lat, s.lng], { icon: pin('school'), title: s.n, alt: s.n, riseOnHover: true })
        .bindPopup('<div class="nm-card mini"><div class="nm-tags"><span class="nm-tag school">School</span></div><h3>' + esc(s.n) + '</h3><p>' +
          esc(s.d || '') + (s.d && s.g ? ', grades ' + esc(s.g) : s.g ? 'Grades ' + esc(s.g) : '') + '</p></div>', { className: 'nm-popup', maxWidth: 280 })
        .bindTooltip(esc(s.n), { direction: 'top', offset: [0, -12], className: 'nm-tip' }).addTo(map);
    });
    (D.pl || []).forEach(function (p) {
      var k = p.k === 'park' ? 'park' : 'shop';
      L.marker([p.lat, p.lng], { icon: pin(k), title: p.n, alt: p.n, riseOnHover: true })
        .bindPopup('<div class="nm-card mini"><div class="nm-tags"><span class="nm-tag ' + k + '">' + (k === 'park' ? 'Park' : 'Shopping') + '</span></div><h3>' + esc(p.n) + '</h3></div>',
          { className: 'nm-popup', maxWidth: 280 })
        .bindTooltip(esc(p.n), { direction: 'top', offset: [0, -12], className: 'nm-tip' }).addTo(map);
    });

    // the card sits beside the neighborhood on a wide screen and across the bottom of the map on a phone
    var sheet = el.querySelector('.nm-sheet'), popup = L.popup({ className: 'nm-popup', maxWidth: 300, minWidth: 240, autoPan: false });
    var fitUntil = 0;
    map.on('moveend', function () { if (Date.now() < fitUntil) fitPopup(); });
    function fitPopup() {
      var pe = popup.getElement(); if (!pe || !map.hasLayer(popup)) return;
      var pt = map.latLngToContainerPoint(popup.getLatLng()), size = map.getSize(),
        h = pe.offsetHeight + 20, w = pe.offsetWidth, top = pt.y - h, left = pt.x - w / 2, dx = 0, dy = 0;
      if (top < 64) dy = top - 64; else if (pt.y > size.y - 16) dy = Math.min(pt.y - (size.y - 16), top - 64);
      if (left < 16) dx = left - 16; else if (left + w > size.x - 16) dx = left + w - (size.x - 16);
      if (Math.abs(dx) > 1 || Math.abs(dy) > 1) map.panBy([dx, dy]);
    }
    function narrow() { return el.querySelector('.nm-canvas').clientWidth < 600; }
    function setActive(x) {
      var prev = active; active = x;
      if (prev && prev !== x) prev.layer.setStyle(style(prev));
      if (x) x.layer.setStyle(style(x));
      layers.forEach(function (y) { if (y.item) y.item.classList.toggle('on', y === x); });
    }
    function closeCard() { map.closePopup(popup); if (sheet) { sheet.classList.remove('on'); sheet.innerHTML = ''; } setActive(null); }
    function openCard(x, at) {
      setActive(x);
      var html = card(x.o);
      if (narrow() && sheet) {
        map.closePopup(popup);
        sheet.innerHTML = '<button type="button" class="nm-sheet-x" aria-label="Close">&times;</button>' + html;
        sheet.classList.add('on');
        sheet.querySelector('.nm-sheet-x').addEventListener('click', closeCard);
        requestAnimationFrame(function () {
          var p = map.project(x.layer.getBounds().getCenter()), h = map.getSize().y, free = h - sheet.offsetHeight - 16;
          p.y += h / 2 - Math.max(free / 2, 60);
          map.panTo(map.unproject(p));
        });
      } else {
        if (sheet) sheet.classList.remove('on');
        popup.setLatLng(at || x.layer.getBounds().getCenter()).setContent(html).openOn(map);
        fitUntil = Date.now() + 1500; fitPopup();
      }
    }
    popup.on('remove', function () { if (!sheet || !sheet.classList.contains('on')) setActive(null); });
    map.on('click', function (e) { if (sheet && sheet.classList.contains('on') && e.originalEvent && e.originalEvent.target === el.querySelector('.leaflet-container')) closeCard(); });

    // ---- the list beside the map, the filters above it, and the two kept in step
    var state = { preset: 'all', school: '', q: '' };
    var list = el.querySelector('.nm-items'), none = el.querySelector('.nm-none'), search = el.querySelector('.nm-search input');
    function pick(x) {
      closeCard();
      map.fitBounds(x.layer.getBounds(), { maxZoom: 16, padding: [60, 60] });
      var done = false;
      function go() { if (done) return; done = true; openCard(x, x.layer.getBounds().getCenter()); }
      map.once('moveend', go); setTimeout(go, 700);
      if (window.innerWidth < 1000) el.querySelector('.nm-stage').scrollIntoView({ block: 'center', behavior: 'smooth' });
    }
    if (list) {
      layers.slice().sort(function (a, b) { return a.o.n.localeCompare(b.o.n); }).forEach(function (x) {
        var o = x.o, li = document.createElement('li'), b = document.createElement('button');
        b.type = 'button'; b.className = 'nm-item';
        var meta = [];
        if (o.b) meta.push(esc(o.b));
        if (o.y) meta.push(esc(o.y)); else if (o.yr) meta.push(o.yr[0] === o.yr[1] ? o.yr[0] : o.yr[0] + '&ndash;' + o.yr[1]);
        if (!meta.length && o.h) meta.push(o.h + ' homes');
        b.innerHTML = '<i class="sw" style="background:' + x.shade + '"></i><span class="t"><b>' + esc(o.n) + (o.g ? ' ' + LOCK : '') + '</b>' +
          (meta.length ? '<small>' + meta.join(' &middot; ') + '</small>' : '') + '</span>' +
          (o.m ? '<span class="pr" title="Median of ' + o.k + ' sales in the last 12 months">' + o.m + '</span>' : '');
        b.addEventListener('mouseenter', function () { if (map.hasLayer(x.layer)) { x.layer.setStyle(style(x, true)); x.layer.bringToFront(); } });
        b.addEventListener('mouseleave', function () { x.layer.setStyle(style(x)); });
        b.addEventListener('focus', function () { if (map.hasLayer(x.layer)) x.layer.setStyle(style(x, true)); });
        b.addEventListener('blur', function () { x.layer.setStyle(style(x)); });
        b.addEventListener('click', function () { pick(x); });
        li.appendChild(b); list.appendChild(li); x.item = b; x.li = li;
      });
    }
    function matches(o) { return !state.q || o.n.toLowerCase().indexOf(state.q) > -1 || (o.b || '').toLowerCase().indexOf(state.q) > -1; }
    function ok(o) {
      var y = true;
      if (state.preset === 'new') y = !!o.yr && o.yr[0] >= 2015;
      if (state.preset === 'est') y = !!o.yr && o.yr[0] < 2015;
      if (state.preset === 'gated') y = !!o.g;
      if (state.school) y = y && o.s === state.school;
      return y;
    }
    function refreshList() {
      if (!list) return;
      var vis = 0;
      layers.forEach(function (x) {
        var on = ok(x.o) && matches(x.o); x.li.hidden = !on; if (on) vis++;
        x.dim = !!state.q && !matches(x.o); x.layer.setStyle(style(x));
      });
      if (none) none.hidden = vis > 0;
      var lc = el.querySelector('.nm-list-count');
      if (lc) lc.textContent = vis + ' of ' + layers.filter(function (x) { return ok(x.o); }).length;
    }
    if (search) {
      search.addEventListener('input', function () { state.q = search.value.trim().toLowerCase(); refreshList(); });
      search.addEventListener('keydown', function (e) {
        if (e.key !== 'Enter') return; e.preventDefault();
        function rank(x) { var n = x.o.n.toLowerCase(); return n.indexOf(state.q) === 0 ? 0 : (' ' + n).indexOf(' ' + state.q) > -1 ? 1 : 2; }
        var first = layers.filter(function (x) { return !x.li.hidden; }).sort(function (a, b) { return rank(a) - rank(b) || a.o.n.localeCompare(b.o.n); })[0];
        if (first) pick(first);
      });
    }
    var count = el.querySelector('.nm-count');
    function labels() {
      var on = map.getZoom() >= LABEL_ZOOM;
      layers.forEach(function (x) {
        var show = on && map.hasLayer(x.layer);
        if (show) x.label.addTo(map); else map.removeLayer(x.label);
        if (show) x.layer.unbindTooltip(); else if (!x.layer.getTooltip()) x.layer.bindTooltip(esc(x.o.n), { sticky: true, className: 'nm-tip' });
      });
    }
    function show(fit) {
      var shown = [];
      layers.forEach(function (x) { if (ok(x.o)) { x.layer.addTo(map); shown.push(x.layer); } else map.removeLayer(x.layer); });
      if (count) count.textContent = shown.length + ' neighborhood' + (shown.length === 1 ? '' : 's') + ' shown';
      map.invalidateSize();
      if (fit !== false) {
        if (outline) map.fitBounds(outline.getBounds(), { padding: [16, 16] });
        else if (shown.length) map.fitBounds(L.featureGroup(shown).getBounds(), { padding: [24, 24], maxZoom: 16 });
      }
      el.querySelectorAll('[data-p]').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.p === state.preset ? 'true' : 'false'); });
      labels(); refreshList();
    }
    // a filter is only worth showing when it actually splits this area's neighborhoods in two
    function tally(k) {
      return layers.filter(function (x) {
        return k === 'all' || (k === 'gated' ? !!x.o.g : k === 'new' ? (!!x.o.yr && x.o.yr[0] >= 2015) : (!!x.o.yr && x.o.yr[0] < 2015));
      }).length;
    }
    var era = tally('new') > 0 && tally('est') > 0, gated = tally('gated') > 0, chips = 0;
    el.querySelectorAll('[data-p]').forEach(function (b) {
      var k = b.dataset.p;
      if ((k === 'new' || k === 'est') && !era) { b.hidden = true; return; }
      if (k === 'gated' && !gated) { b.hidden = true; return; }
      if (k !== 'all') chips++;
      var cnt = b.querySelector('.n'); if (cnt) cnt.textContent = tally(k);
      b.addEventListener('click', function () { state.preset = k; closeCard(); show(); });
    });
    var gk = el.querySelector('.nm-key .k.gated'); if (gk && !gated) gk.parentNode.hidden = true;
    var sel0 = el.querySelector('.nm-school-sel');
    if (!chips && !sel0) el.querySelector('.nm-controls').hidden = true;   // "All" on its own filters nothing
    var sel = el.querySelector('.nm-school-sel');
    if (sel) sel.addEventListener('change', function () { state.school = sel.value; closeCard(); show(); });
    if (base) CVBase.bind(base, el.querySelector('.nm-base'));
    map.on('zoomend', labels);

    // phones: one finger scrolls the page, two move the map, and a hint says so
    if (touch) {
      var hint = el.querySelector('.nm-hint'), cv = el.querySelector('.nm-canvas'), t;
      cv.addEventListener('touchmove', function (e) {
        if (el.classList.contains('is-full') || !hint) return;
        if (e.touches.length === 1) { hint.classList.add('on'); clearTimeout(t); t = setTimeout(function () { hint.classList.remove('on'); }, 1200); }
        else hint.classList.remove('on');
      }, { passive: true });
    }
    var fs = el.querySelector('.nm-full');
    if (fs) fs.addEventListener('click', function () {
      var on = !el.classList.contains('is-full');
      el.classList.toggle('is-full', on); document.documentElement.classList.toggle('nm-lock-scroll', on);
      fs.setAttribute('aria-pressed', on ? 'true' : 'false'); fs.textContent = on ? 'Close full screen' : 'Full screen';
      if (on) map.dragging.enable(); else if (touch) map.dragging.disable();
      setTimeout(function () { map.invalidateSize(); show(); }, 60);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key !== 'Escape') return;
      if (sheet && sheet.classList.contains('on')) closeCard(); else if (el.classList.contains('is-full') && fs) fs.click();
    });

    show();
    window.addEventListener('load', function () { show(); });
  }

  function build(el, D) {
    var schools = [];
    D.nb.forEach(function (o) { if (o.s && schools.indexOf(o.s) < 0) schools.push(o.s); });
    schools.sort();
    var html = '<div class="nm-controls" role="group" aria-label="Filter neighborhoods">' +
      '<button type="button" data-p="all">All <span class="n"></span></button>' +
      '<button type="button" data-p="new">Built 2015 on <span class="n"></span></button>' +
      '<button type="button" data-p="est">Built before 2015 <span class="n"></span></button>' +
      '<button type="button" data-p="gated">Gated <span class="n"></span></button>' +
      (schools.length > 1 ? '<label class="nm-school-label">Closest elementary <select class="nm-school-sel"><option value="">Any school</option>' +
        schools.map(function (s) { return '<option>' + esc(s) + '</option>'; }).join('') + '</select></label>' : '') +
      '</div>';
    html += '<div class="nm-body"><aside class="nm-list" aria-label="Neighborhood list"><div class="nm-search">' +
      '<input type="search" placeholder="Find a neighborhood" aria-label="Find a neighborhood or builder" autocomplete="off"><span class="nm-list-count"></span></div>' +
      '<ul class="nm-items"></ul><p class="nm-none" hidden>No neighborhood matches that name.</p></aside>';
    html += '<div class="nm-stage"><div class="nm-canvas" role="region" aria-label="' + esc(el.dataset.label || 'Neighborhood map') + '"></div>' +
      '<div class="nm-hint" aria-hidden="true">Use two fingers to move the map</div>' +
      '<div class="nm-sheet" role="dialog" aria-label="Neighborhood details"></div>' +
      '<div class="nm-overlay"><span class="nm-base" role="group" aria-label="Map style"><button type="button" data-b="light">Map</button><button type="button" data-b="sat">Satellite</button></span>' +
      '<button type="button" class="nm-full" aria-pressed="false">Full screen</button></div></div></div>' +
      '<div class="nm-foot"><div class="nm-key"><span><i class="k sfr"></i>Neighborhood</span><span><i class="k gated"></i>Gated</span>' +
      ((D.sch || []).length ? '<span><i class="k pin school"></i>School</span>' : '') +
      ((D.pl || []).some(function (p) { return p.k === 'park'; }) ? '<span><i class="k pin park"></i>Park</span>' : '') +
      ((D.pl || []).some(function (p) { return p.k !== 'park'; }) ? '<span><i class="k pin shop"></i>Shopping</span>' : '') +
      '</div><span class="nm-count"></span></div>';
    el.innerHTML = html;
  }

  // the frames go up with the page; the map itself is drawn once a visitor scrolls near it
  document.addEventListener('DOMContentLoaded', function () {
    var els = [].slice.call(document.querySelectorAll('.nmap')).filter(function (el) {
      return window.NMAP && window.NMAP[el.dataset.key];
    });
    if (!els.length || !window.L) return;
    els.forEach(function (el) { build(el, window.NMAP[el.dataset.key]); });
    var booted = false;
    function boot() {
      if (booted) return; booted = true;
      els.forEach(function (el) { init(el, window.NMAP[el.dataset.key]); });
    }
    if (!('IntersectionObserver' in window)) return boot();
    var io = new IntersectionObserver(function (entries) {
      if (entries.some(function (e) { return e.isIntersecting; })) { io.disconnect(); boot(); }
    }, { rootMargin: '800px 0px' });
    els.forEach(function (el) { io.observe(el); });
  });
})();
