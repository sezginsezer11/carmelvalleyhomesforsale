/* "From above" reels.
   1. The row: each tall card plays its muted loop only while it is on screen (reduced-motion / data-saver: stills only).
   2. Tap a card: a full-screen viewer opens on that clip. Swipe sideways (or use the arrow keys / buttons) for the others;
      only the clip in view plays. Each clip has a button to its neighborhood, school or park page. Close with X, Esc
      or the phone's back gesture. Without JavaScript a card is simply a link to its page. */
(function () {
  var cards = [].slice.call(document.querySelectorAll('.reel'));
  if (!cards.length) return;
  var conn = navigator.connection || {};
  var still = window.matchMedia('(prefers-reduced-motion: reduce)').matches || conn.saveData || /2g/.test(conn.effectiveType || '');
  function play(v) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }

  // Pause control for the row (WCAG 2.2.2). Shares the homepage video's saved choice.
  var stopped = false, pb = document.querySelector('.reels-pause'), seen = [];
  try { stopped = localStorage.getItem('cvh-video-paused') === '1'; } catch (e) {}
  if (pb && !still && 'IntersectionObserver' in window) {
    pb.hidden = false;
    var label = function () { pb.textContent = stopped ? 'Play videos' : 'Pause videos'; pb.setAttribute('aria-pressed', stopped ? 'true' : 'false'); };
    label();
    var apply = function () {
      label();
      cards.forEach(function (c) { var v = c.querySelector('video'); if (stopped) { if (!v.paused) v.pause(); } else if (seen.indexOf(v) > -1) { if (!v.src) { v.src = v.dataset.src; v.addEventListener('playing', function () { c.classList.add('playing'); }, { once: true }); } play(v); } });
    };
    pb.addEventListener('click', function () {
      stopped = !stopped;
      try { localStorage.setItem('cvh-video-paused', stopped ? '1' : '0'); } catch (e) {}
      apply();
      // a page can hold more than one of these controls (the hero has one): keep them in step
      document.dispatchEvent(new CustomEvent('cvh-video', { detail: { off: stopped } }));
    });
    document.addEventListener('cvh-video', function (e) {
      if (e.detail.off === stopped) return;
      stopped = e.detail.off; apply();
    });
  }
  if (!still && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        var v = e.target;
        if (e.isIntersecting) { if (seen.indexOf(v) < 0) seen.push(v); } else { var k = seen.indexOf(v); if (k > -1) seen.splice(k, 1); }
        if (e.isIntersecting && !stopped && !document.body.classList.contains('rv-open')) {
          if (!v.src) { v.src = v.dataset.src; v.addEventListener('playing', function () { v.parentNode.classList.add('playing'); }, { once: true }); }
          play(v);
        } else if (!v.paused) v.pause();
      });
    }, { threshold: 0.5 });
    cards.forEach(function (c) { io.observe(c.querySelector('video')); });
  }

  // ---- full-screen viewer, built on first open
  var box, track, slides = [], cur = -1, lastFocus = null, pushed = false;
  function build() {
    box = document.createElement('div');
    box.className = 'rv'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-modal', 'true'); box.setAttribute('aria-label', 'Drone videos');
    box.innerHTML = '<div class="rv-track"></div>'
      + '<button class="rv-close" type="button" aria-label="Close"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg></button>'
      + '<button class="rv-nav rv-prev" type="button" aria-label="Previous video"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></button>'
      + '<button class="rv-nav rv-next" type="button" aria-label="Next video"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg></button>'
      + '<div class="rv-dots" aria-hidden="true"></div>';
    track = box.querySelector('.rv-track');
    var dots = box.querySelector('.rv-dots');
    cards.forEach(function (c, i) {
      var img = c.querySelector('img'), v = c.querySelector('video');
      var s = document.createElement('div'); s.className = 'rv-slide'; s.setAttribute('aria-label', (i + 1) + ' of ' + cards.length);
      s.innerHTML = '<div class="rv-frame"><img alt="" decoding="async"><video muted playsinline loop preload="none" aria-hidden="true" tabindex="-1"></video>'
        + '<div class="rv-info"><p class="rv-title"></p><a class="rv-cta"></a></div></div>';
      var si = s.querySelector('img'); si.src = img.currentSrc || img.src; si.alt = img.alt;
      s.querySelector('video').dataset.src = v.dataset.src;
      s.querySelector('.rv-title').innerHTML = c.querySelector('.reel-label').innerHTML;
      var a = s.querySelector('.rv-cta'); a.href = c.getAttribute('href'); a.innerHTML = (c.dataset.cta || 'Read more') + ' <span aria-hidden="true">&rsaquo;</span>';
      track.appendChild(s); slides.push(s);
      dots.appendChild(document.createElement('i'));
    });
    box.querySelector('.rv-close').addEventListener('click', function () { close(); });
    box.querySelector('.rv-prev').addEventListener('click', function () { go(cur - 1); });
    box.querySelector('.rv-next').addEventListener('click', function () { go(cur + 1); });
    box.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') close();
      else if (e.key === 'ArrowRight') { e.preventDefault(); go(cur + 1); }
      else if (e.key === 'ArrowLeft') { e.preventDefault(); go(cur - 1); }
      else if (e.key === 'Tab') { // keep focus inside the viewer
        var f = [].slice.call(box.querySelectorAll('button, a')).filter(function (el) { return el.offsetParent !== null; });
        var first = f[0], last = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    });
    var t = null;
    track.addEventListener('scroll', function () { clearTimeout(t); t = setTimeout(sync, 60); }, { passive: true });
    document.body.appendChild(box);
  }
  function sync() {
    var i = Math.round(track.scrollLeft / (track.clientWidth || 1));
    i = Math.max(0, Math.min(slides.length - 1, i));
    if (i === cur) return; cur = i;
    slides.forEach(function (s, j) {
      var v = s.querySelector('video');
      if (j === i) {
        s.querySelector('.rv-frame').setAttribute('aria-hidden', 'false');
        if (!still) { if (!v.src) { v.src = v.dataset.src; v.addEventListener('playing', function () { s.classList.add('playing'); }, { once: true }); } play(v); }
      } else { if (!v.paused) v.pause(); }
    });
    [].forEach.call(box.querySelectorAll('.rv-dots i'), function (d, j) { d.classList.toggle('on', j === i); });
    box.querySelector('.rv-prev').disabled = i === 0;
    box.querySelector('.rv-next').disabled = i === slides.length - 1;
  }
  function go(i, instant) {
    i = Math.max(0, Math.min(slides.length - 1, i));
    track.scrollTo({ left: i * track.clientWidth, behavior: instant || still ? 'auto' : 'smooth' });
    if (instant) { cur = -1; sync(); }
  }
  function open(i) {
    if (!box) build();
    lastFocus = document.activeElement;
    cards.forEach(function (c) { var v = c.querySelector('video'); if (!v.paused) v.pause(); });
    document.body.classList.add('rv-open'); box.classList.add('on');
    go(i, true);
    box.querySelector('.rv-close').focus({ preventScroll: true });
    try { history.pushState({ rv: 1 }, ''); pushed = true; } catch (e) {}
  }
  function close(fromHistory) {
    if (!box || !box.classList.contains('on')) return;
    box.classList.remove('on'); document.body.classList.remove('rv-open');
    slides.forEach(function (s) { var v = s.querySelector('video'); if (!v.paused) v.pause(); });
    cur = -1;
    if (pushed && !fromHistory) { pushed = false; history.back(); } else pushed = false;
    if (lastFocus) lastFocus.focus({ preventScroll: true });
    // the row's observer resumes the cards that are on screen
    cards.forEach(function (c) { var v = c.querySelector('video'), r = c.getBoundingClientRect();
      if (v.src && !still && !stopped && r.left < innerWidth && r.right > 0 && r.top < innerHeight && r.bottom > 0) play(v); });
  }
  window.addEventListener('popstate', function () { if (pushed) close(true); });
  cards.forEach(function (c, i) {
    c.addEventListener('click', function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;   // new-tab clicks still follow the link
      e.preventDefault(); open(i);
    });
  });
})();
