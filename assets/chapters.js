/* Home page chapters (copied from pacifichighlandsranchhomes.com): one sticky stage holds the photos/clips; the headlines scroll up through it
   cross-fades to the matching clip when a headline reaches the middle of the screen. Only the clip showing plays;
   nothing plays for reduced-motion or data-saver visitors. */
(function () {
  var root = document.getElementById('chapters'); if (!root) return;
  var media = [].slice.call(root.querySelectorAll('.ch-media'));
  var panels = [].slice.call(root.querySelectorAll('.chapter'));
  var dots = [].slice.call(root.querySelectorAll('.ch-dot'));
  var slides = [].slice.call(root.querySelectorAll('.ch-slide'));
  var stage = root.querySelector('.ch-stage');
  var btn = root.querySelector('.ch-pause');
  var conn = navigator.connection || {};
  var still = window.matchMedia('(prefers-reduced-motion: reduce)').matches || conn.saveData || /2g/.test(conn.effectiveType || '');
  var paused = false, active = -1, started = false;
  // pin the stage exactly where it starts: just under the header, whatever height the header has at this width
  var head = document.querySelector('.masthead');
  function pin() { if (head) root.style.setProperty('--ch-top', (head.offsetHeight + (parseFloat(getComputedStyle(root).paddingTop) || 0)) + 'px'); }
  pin();
  try { paused = localStorage.getItem('cvh-video-paused') === '1'; } catch (e) {}

  // 1080p where the screen has the pixels for it, 720p on phones; the clips are already slowed to 0.8x in the file
  var hd = window.innerWidth * (window.devicePixelRatio || 1) > 1400 && !/3g/.test(conn.effectiveType || '');
  // a tall frame (phones held upright) gets the 9:16 clip cut from the 4K original, so it isn't a stretched slice of a wide one
  function tall() { return stage.clientWidth / stage.clientHeight < 0.8; }
  function pick(m) {
    if (tall() && m.dataset.videoP) return m.dataset.videoP;
    return hd ? m.dataset.video : (m.dataset.videoSd || m.dataset.video);
  }
  function poster(i) {
    var m = media[i], img = m && m.querySelector('img[data-src]');
    if (!img) return;
    var src = m.querySelector('source[data-srcset]'); if (src) { src.srcset = src.dataset.srcset; src.removeAttribute('data-srcset'); }
    img.srcset = img.dataset.srcset; img.src = img.dataset.src; img.removeAttribute('data-src');
  }
  function video(i, play) {
    var v = media[i].querySelector('video');
    if (!v || !media[i].dataset.video) return;  // photo-only chapter
    if (play && started && !still && !paused) {
      if (!v.src) v.src = pick(media[i]);
      var p = v.play(); if (p && p.catch) p.catch(function () {});
    } else if (!v.paused) v.pause();
  }
  function setActive(i, force) {
    if (i === active && !force) return; active = i;
    poster(i); poster(i + 1);
    media.forEach(function (m, j) { m.classList.toggle('on', j === i); video(j, j === i); });
    slides.forEach(function (sl, j) { sl.classList.toggle('on', j === i); });
    dots.forEach(function (d, j) { d.classList.toggle('on', j === i); if (j === i) d.setAttribute('aria-current', 'true'); else d.removeAttribute('aria-current'); });
  }
  function current() { // the headline nearest the middle of the screen
    var mid = window.innerHeight / 2, best = 0, dist = Infinity;
    panels.forEach(function (p, j) { var r = p.getBoundingClientRect(), d = Math.abs(r.top + r.height / 2 - mid); if (d < dist) { dist = d; best = j; } });
    return best;
  }
  function place() { // each headline follows its spacer panel exactly, inside the frame
    var st = stage.getBoundingClientRect().top;
    slides.forEach(function (sl, j) { sl.style.top = '0'; sl.style.transform = 'translate3d(0,' + (panels[j].getBoundingClientRect().top - st) + 'px,0)'; });
  }
  // the film starts edge to edge and settles into a rounded frame over the first half-screen of scrolling
  function morph() { var h = panels[0].offsetHeight || 1; root.style.setProperty('--k', Math.min(1, Math.max(0, window.scrollY / (h * 0.5))).toFixed(3)); }
  var ticking = false;
  function onScroll() { morph(); if (!ticking) { ticking = true; requestAnimationFrame(function () { ticking = false; place(); setActive(current()); }); } }
  // a keyboard user tabbing to a headline's button: bring that chapter into place
  slides.forEach(function (sl, j) {
    sl.addEventListener('focusin', function () {
      stage.scrollTop = 0;
      var stageTop = parseFloat(getComputedStyle(stage).top) || 0;
      window.scrollTo({ top: panels[j].getBoundingClientRect().top + window.scrollY - stageTop, behavior: 'auto' });
      place(); setActive(j);
    });
  });

  media.forEach(function (m) { var v = m.querySelector('video'); if (!v) return;
    v.addEventListener('playing', function () { m.classList.add('playing'); }); });
  function label() {
    btn.setAttribute('aria-pressed', paused ? 'true' : 'false');
    btn.setAttribute('aria-label', paused ? 'Play background videos' : 'Pause background videos');
    btn.classList.toggle('is-paused', paused);
  }
  if (!still && root.querySelector('video')) { btn.hidden = false; label(); }
  btn.addEventListener('click', function () {
    paused = !paused; label();
    try { localStorage.setItem('cvh-video-paused', paused ? '1' : '0'); } catch (e) {}
    setActive(active, true);
  });
  dots.forEach(function (d) {
    d.addEventListener('click', function () {
      var p = panels[+d.dataset.ch], stageTop = parseFloat(getComputedStyle(root.querySelector('.ch-stage')).top) || 0;
      window.scrollTo({ top: p.getBoundingClientRect().top + window.scrollY - stageTop, behavior: still ? 'auto' : 'smooth' });
    });
  });
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', function () { pin(); place(); onScroll(); });
  document.addEventListener('visibilitychange', function () { if (document.hidden) media.forEach(function (m, j) { video(j, false); }); else setActive(active, true); });
  morph(); place(); setActive(current(), true);
  // start the first clip after the page itself has loaded, so the video never slows the first view
  function start() { started = true; setActive(current(), true); }
  if (document.readyState === 'complete') start(); else window.addEventListener('load', start, { once: true });
})();
