/* Proofs in the Wild: the phone hero's before/after slider and the skill pages' stack filter.
   build.py copies this file to docs/site.js. No framework; nothing here is needed to read a page. */
(function () {
  var RM = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var IO = 'IntersectionObserver' in window;

  /* ---- Before/after slider (a port of the Proofs launch article's [data-ba]) ----
     --p is where the line sits, 0 to 1; After shows to the right of it. The auto-sweep holds on
     Before, sweeps to After, holds, sweeps back. Labels follow the direction of travel: After
     fades in as the line moves toward after and out on the way back, while Before does the
     opposite, so the two are never both fully shown. A grab, drag or arrow key takes over. */
  var LO = .03, HI = .97, HOLD_B = 1100, SWEEP = 1700, HOLD_A = 1500, FADE = .18;
  var CYCLE = HOLD_B + SWEEP + HOLD_A + SWEEP;
  function ease(u) { return u < .5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2; }
  function smooth(u) { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); }
  /* Where the line is and how much After's label shows, t ms into the cycle. */
  function at(t) {
    t = ((t % CYCLE) + CYCLE) % CYCLE;
    if (t < HOLD_B) return [HI, 0];
    t -= HOLD_B;
    if (t < SWEEP) return [HI - (HI - LO) * ease(t / SWEEP), smooth(t / SWEEP / FADE)];
    t -= SWEEP;
    if (t < HOLD_A) return [LO, 1];
    t -= HOLD_A;
    return [LO + (HI - LO) * ease(t / SWEEP), 1 - smooth(t / SWEEP / FADE)];
  }

  [].forEach.call(document.querySelectorAll('[data-ba]'), function (el) {
    var l = el.querySelector('.ba-lbl.l'), r = el.querySelector('.ba-lbl.r');
    var auto = !RM, run = false, t0 = 0, phase = 0, raf = 0, cur = HI;
    function set(p) {
      p = Math.max(0, Math.min(1, p)); cur = p;
      el.style.setProperty('--p', p);
      var v = Math.round((1 - p) * 100);
      el.setAttribute('aria-valuenow', v); el.setAttribute('aria-valuetext', v + '% after');
    }
    function labels(a) { r.style.opacity = a; l.style.opacity = 1 - a; }
    function show(t) { var s = at(t); set(s[0]); labels(s[1]); }
    function tick(now) { if (!run) return; if (!t0) t0 = now - phase; phase = now - t0; show(phase); raf = requestAnimationFrame(tick); }
    function start() { if (!auto || run) return; run = true; t0 = 0; raf = requestAnimationFrame(tick); }
    function stop() { run = false; cancelAnimationFrame(raf); }
    function grab() { auto = false; stop(); el.classList.add('held'); }
    /* Recording hook for site-src/record_hero.cjs: show the frame t ms into the cycle. */
    el.seek = function (t) { auto = false; stop(); show(t); };
    if (auto) {
      show(0);
      if (IO) new IntersectionObserver(function (es) { es.forEach(function (en) { en.isIntersecting ? start() : stop(); }); }, { threshold: .35 }).observe(el);
      else start();
    } else { set(.5); l.style.opacity = 1; r.style.opacity = 1; }
    /* Held: the label of the side the line is moving toward shows. */
    function move(p) { if (p < cur - .002) labels(1); else if (p > cur + .002) labels(0); set(p); }
    function fromX(x) { var b = el.getBoundingClientRect(); move((x - b.left) / b.width); }
    var drag = false;
    el.addEventListener('pointerdown', function (ev) { grab(); drag = true; try { el.setPointerCapture(ev.pointerId); } catch (_) {} fromX(ev.clientX); });
    el.addEventListener('pointermove', function (ev) { if (drag) fromX(ev.clientX); });
    function up() { drag = false; }
    el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
    el.addEventListener('keydown', function (ev) {
      var k = ev.key, step = null;
      if (k === 'ArrowLeft' || k === 'ArrowDown') step = -.05; else if (k === 'ArrowRight' || k === 'ArrowUp') step = .05;
      else if (k === 'PageDown') step = -.2; else if (k === 'PageUp') step = .2;
      else if (k === 'Home') { grab(); move(1); ev.preventDefault(); return; }
      else if (k === 'End') { grab(); move(0); ev.preventDefault(); return; }
      if (step === null) return;
      /* The value counts how much After shows, so Right or Up shows more of it. */
      grab(); move(cur - step); ev.preventDefault();
    });
  });

  /* ---- Stack filter on a skill page: #stack-<name> in the address; no script shows every catch ---- */
  var rail = document.querySelector('[data-filter]');
  if (rail) {
    var links = rail.querySelectorAll('a[data-stack]');
    var entries = document.querySelectorAll('.entry[data-stack]');
    var apply = function (stack) {
      var known = false;
      [].forEach.call(links, function (a) { if (a.getAttribute('data-stack') === stack) known = true; });
      if (!known) stack = '';
      [].forEach.call(links, function (a) {
        if (a.getAttribute('data-stack') === stack) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
      });
      [].forEach.call(entries, function (e) { e.hidden = !!stack && e.getAttribute('data-stack') !== stack; });
    };
    var fromHash = function () { var m = /^#stack-(.+)$/.exec(location.hash); apply(m ? m[1] : ''); };
    [].forEach.call(links, function (a) {
      a.addEventListener('click', function (ev) {
        ev.preventDefault();
        var s = a.getAttribute('data-stack');
        history.replaceState(null, '', s ? '#stack-' + s : location.pathname + location.search);
        apply(s);
      });
    });
    window.addEventListener('hashchange', fromHash);
    fromHash();
  }

  /* ---- Home: the other-work videos ----
     They play like GIFs (autoplay, muted, loop). In dark mode a video with data-dark-src swaps to
     its dark file and poster; with reduced motion each one stops on its poster. */
  var vids = document.querySelectorAll('video.ow-v');
  if (vids.length) {
    var DARK = window.matchMedia && matchMedia('(prefers-color-scheme: dark)');
    var theme = function () {
      [].forEach.call(vids, function (v) {
        var src = v.querySelector('source');
        if (!v.getAttribute('data-dark-src') || !src) return;
        if (!v.getAttribute('data-light-src')) {
          v.setAttribute('data-light-src', src.getAttribute('src'));
          v.setAttribute('data-light-poster', v.getAttribute('poster'));
        }
        var dark = DARK && DARK.matches, want = v.getAttribute(dark ? 'data-dark-src' : 'data-light-src');
        if (src.getAttribute('src') === want) return;
        src.setAttribute('src', want);
        v.setAttribute('poster', v.getAttribute(dark ? 'data-dark-poster' : 'data-light-poster'));
        v.load();
        if (!RM) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
      });
    };
    if (RM) {
      [].forEach.call(vids, function (v) { v.removeAttribute('autoplay'); v.pause(); v.preload = 'none'; });
    }
    theme();
    if (DARK && DARK.addEventListener) DARK.addEventListener('change', theme);
  }
})();
