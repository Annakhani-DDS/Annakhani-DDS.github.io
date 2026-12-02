/* Anna Khani portfolio — small progressive enhancements.
   Every piece of content is already in index.html; this file only adds:
   1. a collapsible menu on narrow screens (Escape closes it and returns focus to the button)
   2. after an in-page link: open the case study it points to, and move keyboard focus there
   3. "current section" highlighting in the navigation
   4. the hero artwork motion: reveal, slow network signals, pause/resume control,
      off-screen pausing; nothing moves when reduced motion is requested
   5. print: closed case studies are expanded while printing, then restored
   If this file fails to load or throws, the site still works: the menu stays a plain,
   compact list (the collapsible menu's CSS only applies once html.menu-ready is set,
   which happens after its handlers are attached) and every case study opens natively. */
(function () {
  document.documentElement.classList.add('js');

  var btn = document.querySelector('.menu-btn');
  var nav = document.getElementById('site-nav');
  var menuIsCollapsible = function () { return btn && getComputedStyle(btn).display !== 'none'; };

  // 1. Mobile menu
  var closeMenu = function (returnFocus) {
    if (!btn) return;
    btn.setAttribute('aria-expanded', 'false');
    nav.classList.remove('open');
    if (returnFocus) btn.focus();
  };
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = btn.getAttribute('aria-expanded') === 'true';
      btn.setAttribute('aria-expanded', String(!open));
      nav.classList.toggle('open', !open);
      if (!open) { nav.scrollTop = 0; var first = nav.querySelector('a'); if (first) first.focus(); }
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && btn.getAttribute('aria-expanded') === 'true') closeMenu(true);
    });
    document.addEventListener('click', function (e) {
      if (btn.getAttribute('aria-expanded') === 'true' && !e.target.closest('.site-head')) closeMenu(false);
    });
    // Closing with Tab: if focus leaves the open menu, close it so focus is never on a hidden link
    nav.addEventListener('focusout', function (e) {
      if (menuIsCollapsible() && nav.classList.contains('open') && e.relatedTarget && !nav.contains(e.relatedTarget) && e.relatedTarget !== btn) closeMenu(false);
    });
    // only now does the collapsible-menu CSS apply
    document.documentElement.classList.add('menu-ready');
  }

  // 2. In-page links: reveal the destination and move focus to it
  var reveal = function (id, moveFocus) {
    if (!id) return;
    var t = document.getElementById(id);
    if (!t) return;
    // Only a link that points AT a disclosure opens it (e.g. #p-heart-cs).
    // Links to sections or project articles (#work, #resume, #p-heart) never open anything.
    if (t.tagName === 'DETAILS') t.open = true;
    if (!moveFocus) return;
    // focus the most meaningful heading: the case-study summary, or the section/article heading
    var f = t.tagName === 'DETAILS' ? t.querySelector('summary')
          : (t.querySelector('h2, h3, h4') || t);
    if (f.tagName !== 'SUMMARY' && !f.hasAttribute('tabindex')) f.setAttribute('tabindex', '-1');
    f.focus({ preventScroll: true });
  };
  document.addEventListener('click', function (e) {
    var a = e.target.closest('a[href^="#"]');
    if (!a) return;
    var id = a.getAttribute('href').slice(1);
    if (!id || id === 'main') return;          // the skip link already moves focus by itself
    if (nav && nav.contains(a) && menuIsCollapsible()) closeMenu(false);
    // let the browser scroll first, then reveal and focus without a second jump
    setTimeout(function () { reveal(id, true); }, 0);
  });
  window.addEventListener('hashchange', function () { reveal(location.hash.slice(1), false); });
  if (location.hash) reveal(location.hash.slice(1), false);

  // 3. Current-section indicator
  var links = Array.prototype.slice.call(document.querySelectorAll('#site-nav a[href^="#"]'));
  var byId = {};
  links.forEach(function (a) { byId[a.getAttribute('href').slice(1)] = a; });
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        links.forEach(function (a) { a.removeAttribute('aria-current'); });
        var a = byId[en.target.id];
        if (a) a.setAttribute('aria-current', 'true');
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    Object.keys(byId).forEach(function (id) { var s = document.getElementById(id); if (s) io.observe(s); });
  }

  // 4. Artwork motion: a short reveal, then slow signals along the network.
  //    Runs only with JavaScript, only when the user has not asked for reduced motion,
  //    pauses when the artwork is off-screen, and can be paused with the visible button.
  var root = document.documentElement;
  var figure = document.querySelector('.hero-art');
  var toggle = document.querySelector('.motion-toggle');
  var rm = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  var applyMotionPreference = function () {
    var allowed = !rm.matches;
    root.classList.toggle('motion', allowed);
    if (toggle) toggle.hidden = !allowed;
  };
  applyMotionPreference();
  if (rm.addEventListener) rm.addEventListener('change', applyMotionPreference);
  if (toggle) {
    toggle.addEventListener('click', function () {
      var paused = toggle.getAttribute('aria-pressed') !== 'true';
      toggle.setAttribute('aria-pressed', String(paused));
      toggle.querySelector('.mt-label').textContent = paused ? 'Resume animation' : 'Pause animation';
      root.classList.toggle('paused', paused);
    });
  }
  if (figure && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { figure.classList.toggle('offscreen', !en.isIntersecting); });
    }).observe(figure);
  }

  // 5. Print: expand every closed disclosure for the printout, then restore the reader's state
  var openedForPrint = [];
  window.addEventListener('beforeprint', function () {
    // beforeprint can fire more than once per print job: remember every disclosure we opened
    Array.prototype.forEach.call(document.querySelectorAll('details:not([open])'), function (d) { d.open = true; openedForPrint.push(d); });
  });
  window.addEventListener('afterprint', function () {
    openedForPrint.forEach(function (d) { d.open = false; });
    openedForPrint = [];
  });
})();
