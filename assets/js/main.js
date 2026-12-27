/* Lumesova Lighting Studio, site behaviour. Vanilla JS, no dependencies.
   Every feature degrades gracefully: content is fully visible without JS. */
(function () {
  "use strict";

  var doc = document.documentElement;
  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var finePointer = window.matchMedia && window.matchMedia("(hover: hover) and (pointer: fine)").matches;

  function $(sel, ctx) { return (ctx || document).querySelector(sel); }
  function $$(sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); }
  function store(key, val) {
    try {
      if (val === undefined) return window.sessionStorage.getItem(key);
      window.sessionStorage.setItem(key, val);
    } catch (e) { return null; }
  }

  /* ---- iOS < 15.4 viewport height fallback (no svh support) ---- */
  function setVh() { doc.style.setProperty("--vh", window.innerHeight * 0.01 + "px"); }
  setVh();

  /* ---- Preloader: shown once per session, never blocks longer than ~1.6s ---- */
  var preloader = $(".preloader");
  function finishLoading() {
    if (doc.classList.contains("is-loaded")) return;
    doc.classList.add("is-loaded");
    startHero();
  }
  if (preloader) {
    if (store("lumesova-intro") || reduceMotion) {
      preloader.classList.add("is-skipped");
      finishLoading();
    } else {
      store("lumesova-intro", "1");
      var minTime = new Promise(function (r) { setTimeout(r, 1100); });
      var loaded = new Promise(function (r) {
        if (document.readyState === "complete") r();
        else window.addEventListener("load", r);
        setTimeout(r, 1700);
      });
      Promise.all([minTime, loaded]).then(finishLoading);
    }
  } else {
    finishLoading();
  }

  /* ---- Header: solid on scroll, hide on scroll-down, reveal on scroll-up ---- */
  var header = $(".site-header");
  var lastY = window.pageYOffset;
  var ticking = false;
  function onScroll() {
    var y = window.pageYOffset;
    if (header && !header.classList.contains("site-header--light")) {
      header.classList.toggle("is-solid", y > 40);
    }
    if (header && !doc.classList.contains("menu-open")) {
      var goingDown = y > lastY && y > 400;
      header.classList.toggle("is-hidden", goingDown && !$("[data-pbar]"));   // product pages: header stays
    }
    lastY = y;
    ticking = false;
  }
  window.addEventListener("scroll", function () {
    if (!ticking) { window.requestAnimationFrame(onScroll); ticking = true; }
  }, { passive: true });
  onScroll();

  /* ---- Mobile menu ---- */
  var toggle = $(".menu-toggle");
  var menu = $("#mobile-menu");
  var scrollPos = 0;
  function setMenu(open) {
    if (!toggle || !menu) return;
    toggle.setAttribute("aria-expanded", open ? "true" : "false");
    toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    menu.setAttribute("aria-hidden", open ? "false" : "true");
    if (open) {
      scrollPos = window.pageYOffset;
      // iOS Safari < 16 ignores overflow:hidden on body, pin the body instead.
      document.body.style.cssText = "position:fixed;top:-" + scrollPos + "px;left:0;right:0;width:100%";
      doc.classList.add("menu-open");
      header && header.classList.remove("is-hidden");
      var first = $("a", menu);
      first && setTimeout(function () { first.focus({ preventScroll: true }); }, 300);
    } else if (doc.classList.contains("menu-open")) {
      doc.classList.remove("menu-open");
      document.body.style.cssText = "";
      var prev = doc.style.scrollBehavior;
      doc.style.scrollBehavior = "auto"; // jump back instantly, not smooth-scroll
      window.scrollTo(0, scrollPos);
      doc.style.scrollBehavior = prev;
    }
    if ("inert" in HTMLElement.prototype) {
      $$("main, .site-footer, .wa-float").forEach(function (el) { el.inert = open; });
    }
  }
  if (toggle) {
    toggle.addEventListener("click", function () { setMenu(!doc.classList.contains("menu-open")); });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && doc.classList.contains("menu-open")) { setMenu(false); toggle.focus(); }
    });
    $$("a", menu).forEach(function (a) { a.addEventListener("click", function () { setMenu(false); }); });
    window.addEventListener("resize", function () {
      if (window.innerWidth >= 1080 && doc.classList.contains("menu-open")) setMenu(false);
    });
  }
  /* ---- Links like /products/#outdoor: land exactly on that section after the page loads ---- */
  function jumpToHash() {
    if (!location.hash || location.hash.length < 2) return;
    var target;
    try { target = document.getElementById(decodeURIComponent(location.hash.slice(1))); } catch (e) { return; }
    if (!target) return;
    var prev = doc.style.scrollBehavior;
    doc.style.scrollBehavior = "auto";
    target.scrollIntoView({ block: "start" });
    doc.style.scrollBehavior = prev;
  }
  jumpToHash();
  window.addEventListener("load", jumpToHash); // again once fonts/images have settled the layout

  // Same-page links (e.g. the category buttons): scroll reliably in every browser,
  // smooth where supported, instant on older Safari or with reduced motion.
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[href*="#"]');
    if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey) return;
    var url;
    try { url = new URL(a.href, location.href); } catch (err) { return; }
    if (url.pathname !== location.pathname || url.search !== location.search || !url.hash) return;
    var target = document.getElementById(decodeURIComponent(url.hash.slice(1)));
    if (!target) return;
    e.preventDefault();
    var startY = window.pageYOffset;
    try { target.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "start" }); }
    catch (err) { target.scrollIntoView(true); }
    // Safety net: if smooth scrolling did not move the page, jump straight there.
    setTimeout(function () {
      var top = target.getBoundingClientRect().top;
      if (window.pageYOffset === startY && Math.abs(top) > 120) {
        var prev = doc.style.scrollBehavior;
        doc.style.scrollBehavior = "auto";
        target.scrollIntoView(true);
        doc.style.scrollBehavior = prev;
      }
    }, 700);
    if (history.pushState) history.pushState(null, "", url.hash);
  });

  // Only re-measure on rotation, so the hero doesn't jump when the iOS toolbar collapses.
  window.addEventListener("orientationchange", function () { setTimeout(setVh, 250); });

  /* ---- Hero slideshow ---- */
  var heroStarted = false;
  function startHero() {
    if (heroStarted) return;
    heroStarted = true;
    var hero = $(".hero");
    if (!hero) return;
    var slides = $$(".hero__slide", hero);
    var dots = $$(".hero__dot", hero);
    var caption = $(".hero__caption", hero);
    if (slides.length < 2) return;
    var ms = 6500, i = 0, timer = null;
    hero.style.setProperty("--slide-ms", ms + "ms");

    function loadSlide(s) {
      var img = $("img[data-src]", s);
      if (img) {
        if (img.dataset.srcset) img.srcset = img.dataset.srcset;
        img.src = img.dataset.src;
        img.removeAttribute("data-src");
      }
    }
    function go(n) {
      slides[i].classList.remove("is-active");
      dots[i] && dots[i].classList.remove("is-active");
      dots[i] && dots[i].removeAttribute("aria-current");
      i = (n + slides.length) % slides.length;
      loadSlide(slides[i]);
      loadSlide(slides[(i + 1) % slides.length]);
      slides[i].classList.add("is-active");
      if (dots[i]) {
        dots[i].classList.remove("is-active");
        void dots[i].offsetWidth; // restart progress animation
        dots[i].classList.add("is-active");
        dots[i].setAttribute("aria-current", "true");
      }
      if (caption) {
        caption.style.opacity = 0;
        setTimeout(function () { caption.textContent = slides[i].getAttribute("data-caption") || ""; caption.style.opacity = 1; }, 300);
      }
    }
    function play() { stop(); if (!reduceMotion) timer = setInterval(function () { go(i + 1); }, ms); }
    function stop() { if (timer) clearInterval(timer); timer = null; }

    loadSlide(slides[1]);
    dots[0] && dots[0].classList.add("is-active");
    dots.forEach(function (d, n) { d.addEventListener("click", function () { go(n); play(); }); });
    document.addEventListener("visibilitychange", function () { document.hidden ? stop() : play(); });

    // Touch swipe
    var x0 = null;
    hero.addEventListener("touchstart", function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    hero.addEventListener("touchend", function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0;
      if (Math.abs(dx) > 50) { go(i + (dx < 0 ? 1 : -1)); play(); }
      x0 = null;
    }, { passive: true });
    play();
  }

  /* ---- Reveal on scroll ---- */
  var revealEls = $$("[data-reveal]");
  if ("IntersectionObserver" in window && !reduceMotion) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add("is-in"); io.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    revealEls.forEach(function (el) { io.observe(el); });
  } else {
    revealEls.forEach(function (el) { el.classList.add("is-in"); });
  }
  // Safety net: never leave content hidden.
  setTimeout(function () {
    revealEls.forEach(function (el) {
      var r = el.getBoundingClientRect();
      if (r.top < window.innerHeight && r.bottom > 0) el.classList.add("is-in");
    });
  }, 2500);

  /* ---- Animated counters ---- */
  var counters = $$("[data-count]");
  function runCounter(el) {
    var end = parseFloat(el.getAttribute("data-count"));
    if (reduceMotion) { el.textContent = end; return; }
    var t0 = null, dur = 1800;
    function step(t) {
      if (!t0) t0 = t;
      var p = Math.min((t - t0) / dur, 1);
      var eased = 1 - Math.pow(1 - p, 4);
      el.textContent = Math.round(end * eased);
      if (p < 1) window.requestAnimationFrame(step);
    }
    window.requestAnimationFrame(step);
  }
  if ("IntersectionObserver" in window) {
    var co = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { runCounter(en.target); co.unobserve(en.target); }
      });
    }, { threshold: 0.5 });
    counters.forEach(function (c) { co.observe(c); });
  }

  /* ---- Pointer light (desktop only): a soft glow that follows the cursor ---- */
  if (finePointer && !reduceMotion) {
    $$("[data-glow]").forEach(function (el) {
      // The light eases toward the cursor (no jitter) and fades in/out on enter/leave
      var tx = 0, ty = 0, x = 0, y = 0, raf = 0, started = false;
      function tick() {
        x += (tx - x) * 0.14; y += (ty - y) * 0.14;
        el.style.setProperty("--mx", x.toFixed(1) + "px");
        el.style.setProperty("--my", y.toFixed(1) + "px");
        raf = (Math.abs(tx - x) > 0.4 || Math.abs(ty - y) > 0.4) ? requestAnimationFrame(tick) : 0;
      }
      el.addEventListener("pointermove", function (e) {
        var r = el.getBoundingClientRect();
        tx = e.clientX - r.left; ty = e.clientY - r.top;
        if (!started) { x = tx; y = ty; started = true; }
        if (!raf) raf = requestAnimationFrame(tick);
      });
      el.addEventListener("pointerenter", function (e) {
        var r = el.getBoundingClientRect();
        x = tx = e.clientX - r.left; y = ty = e.clientY - r.top; started = true;
        el.style.setProperty("--mx", x + "px"); el.style.setProperty("--my", y + "px");
        el.classList.add("is-lit");
      });
      el.addEventListener("pointerleave", function () { el.classList.remove("is-lit"); started = false; });
    });
  }

  /* ---- Project filter ---- */
  var filters = $$(".filter");
  if (filters.length) {
    var tiles = $$(".tile");
    filters.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var f = btn.getAttribute("data-filter");
        filters.forEach(function (b) { b.setAttribute("aria-pressed", b === btn ? "true" : "false"); });
        tiles.forEach(function (t) {
          var show = f === "all" || (t.getAttribute("data-sector") || "").split(" ").indexOf(f) > -1;
          t.hidden = !show;
          if (show) t.classList.add("is-in");
        });
        var live = $("#filter-status");
        if (live) live.textContent = tiles.filter(function (t) { return !t.hidden; }).length + " projects shown";
      });
    });
  }

  /* ---- Product type filter (brand collection): one mixed list, filtered by type ---- */
  var pfilter = $("[data-pfilter]");
  if (pfilter) {
    var pcards = $$(".pcard[data-type]");
    pfilter.addEventListener("click", function (e) {
      var btn = e.target.closest("button");
      if (!btn) return;
      var type = btn.getAttribute("data-ptype"), n = 0;
      $$("button", pfilter).forEach(function (b) { b.setAttribute("aria-pressed", b === btn ? "true" : "false"); });
      pcards.forEach(function (c) {
        var show = type === "all" || c.getAttribute("data-type") === type;
        c.hidden = !show;
        if (show) { n++; c.classList.add("is-in"); }
      });
      var bar = $("[data-pbar]"), grid = $(".pbrowse");   // deep in the list: go back to the first result
      var top = grid.getBoundingClientRect().top + window.scrollY - bar.offsetHeight - (header ? header.offsetHeight : 0);
      if (window.scrollY > top + 4) window.scrollTo({ top: top, behavior: "instant" });
      var live = $("[data-pstatus]");
      if (live) live.textContent = n + " products shown";
    });
  }

  /* ---- Product search with suggestions, and jumping to a chosen product ---- */
  (function () {
    var bar = $("[data-pbar]");
    if (!bar) return;
    function setBar() { doc.style.setProperty("--pbar-h", bar.offsetHeight + "px"); }
    setBar();
    window.addEventListener("resize", setBar);
    $$(".jump, .psubs", bar).forEach(function (row) {   // fade the edge only while there is more to swipe to
      function more() { row.classList.toggle("has-more", row.scrollWidth - row.clientWidth - row.scrollLeft > 8); }
      row.addEventListener("scroll", more, { passive: true });
      window.addEventListener("resize", more);
      if (document.fonts && document.fonts.ready) document.fonts.ready.then(more);
      more();
      row.addEventListener("click", function (e) {   // bring the chosen filter fully into view
        var b = e.target.closest("button");
        if (b) row.scrollTo({ left: b.offsetLeft - row.offsetLeft - 40, behavior: "smooth" });
      });
    });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(setBar);

    function reveal() {
      var card = location.hash.indexOf("#p-") === 0 && document.getElementById(location.hash.slice(1));
      if (!card) return;
      for (var n = card.parentElement; n; n = n.parentElement) {   // open the tabs it sits in
        if (n.getAttribute("role") === "tabpanel") {
          var tab = document.getElementById(n.getAttribute("aria-labelledby"));
          if (tab) tab.click();
        }
      }
      if (card.hidden) { var all = $('[data-ptype="all"]'); if (all) all.click(); }
      card.classList.add("is-in", "is-found");
      function go() { card.scrollIntoView({ block: "start", behavior: "instant" }); }
      go();
      setTimeout(go, 350);
      setTimeout(function () { card.classList.remove("is-found"); }, 3200);
    }
    window.addEventListener("hashchange", reveal);
    setTimeout(reveal, 0);

    var input = $("#psearch"), box = $("#psuggest"), data = null, active = -1;
    function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
    function plain(t) { return t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, ""); }
    function open(on) { box.hidden = !on; input.setAttribute("aria-expanded", on ? "true" : "false"); if (!on) { active = -1; input.removeAttribute("aria-activedescendant"); } }
    function draw() {
      if (!data) return;
      var q = plain(input.value.trim());
      active = -1;
      if (!q) {
        box.innerHTML = '<p class="psuggest__h">Suggestions</p><div class="psuggest__chips">' +
          ["Pendants", "Floor lamps", "Wall lights", "Downlights", "Magnetic track", "Bollards", "In-ground", "FARO", "NOVALUCE", "UNILAMP"].map(function (t) {
            return '<button type="button" class="psub" data-q="' + t + '">' + t + "</button>";
          }).join("") + "</div>";
        return open(true);
      }
      var words = q.split(/\s+/);
      var hits = data.filter(function (p) { return words.every(function (w) { return p.k.indexOf(w) > -1; }); });
      hits.sort(function (a, b) { return (plain(b.n).indexOf(q) === 0) - (plain(a.n).indexOf(q) === 0); });
      box.innerHTML = hits.length
        ? '<p class="psuggest__h">' + hits.length + (hits.length === 1 ? " product" : " products") + "</p>" + hits.slice(0, 30).map(function (p, i) {
            return '<a class="psuggest__i" role="option" id="ps-' + i + '" href="' + esc(p.u) + '"><img src="' + esc(p.i) + '" alt="" width="44" height="55" loading="lazy">' +
              "<span><b>" + esc(p.n) + "</b><small>" + esc([p.b || p.c, p.t].join(" \u00b7 ")) + "</small></span></a>";
          }).join("")
        : '<p class="psuggest__h">No match</p><p class="psuggest__none">We can still source it. <a href="/contact/?interest=Specification%20and%20supply">Ask our team</a></p>';
      open(true);
    }
    function load() {
      if (data) return draw();
      fetch(bar.getAttribute("data-src")).then(function (r) { return r.json(); }).then(function (d) {
        d.forEach(function (p) { p.k = plain([p.n, p.b, p.t, p.c].join(" ")); });
        data = d;
        if (document.activeElement === input) draw();
      }).catch(function () {});
    }
    input.addEventListener("focus", load);
    input.addEventListener("click", load);
    input.addEventListener("input", load);
    input.addEventListener("keydown", function (e) {
      var opts = $$(".psuggest__i", box);
      if (e.key === "Escape") { open(false); input.blur(); return; }
      if (e.key === "Enter" && opts.length) { e.preventDefault(); opts[Math.max(active, 0)].click(); return; }
      if ((e.key !== "ArrowDown" && e.key !== "ArrowUp") || !opts.length) return;
      e.preventDefault();
      active = (active + (e.key === "ArrowDown" ? 1 : opts.length - (active < 0 ? 0 : 1))) % opts.length;
      opts.forEach(function (o, i) { o.setAttribute("aria-selected", i === active ? "true" : "false"); });
      input.setAttribute("aria-activedescendant", opts[active].id);
      opts[active].scrollIntoView({ block: "nearest" });
    });
    box.addEventListener("mousedown", function (e) { if (e.target.closest("button")) e.preventDefault(); });   // keep the field focused
    box.addEventListener("click", function (e) {
      var b = e.target.closest("[data-q]");
      if (b) { input.value = b.getAttribute("data-q"); input.focus(); draw(); return; }
      var a = e.target.closest("a");
      if (a) { open(false); input.blur(); if (a.hash === location.hash && a.pathname === location.pathname) { e.preventDefault(); reveal(); } }
    });
    document.addEventListener("click", function (e) { if (!e.target.closest(".pbar__row")) open(false); });
    document.addEventListener("focusin", function (e) { if (!e.target.closest(".psearch, .psuggest")) open(false); });
  })();

  /* ---- Enquiry form: validates, then hands off to WhatsApp or email ---- */
  var form = $("#enquiry-form");
  if (form) {
    form.setAttribute("novalidate", "");
    var status = $(".form__status", form);
    var lastVia = "whatsapp"; // e.submitter is missing on older Safari, so remember the clicked button
    $$("button[type=submit]", form).forEach(function (b) {
      b.addEventListener("click", function () { lastVia = b.value || "whatsapp"; });
    });
    function validate() {
      var ok = true;
      $$("[required]", form).forEach(function (input) {
        var field = input.closest(".field");
        var valid = input.checkValidity() && String(input.value).trim() !== "";
        field && field.classList.toggle("field--invalid", !valid);
        input.setAttribute("aria-invalid", valid ? "false" : "true");
        if (!valid && ok) { input.focus(); ok = false; }
      });
      return ok;
    }
    function compose() {
      var d = new FormData(form);
      var lines = ["Hello Lumesova, I'm " + (d.get("name") || "") + "."];
      if (d.get("interest")) lines.push("I'm interested in: " + d.get("interest"));
      if (d.get("project")) lines.push("Space: " + d.get("project"));
      if (String(d.get("message") || "").trim()) lines.push("", String(d.get("message")).trim());
      lines.push("", "Phone: " + (d.get("phone") || ""));
      if (d.get("email")) lines.push("Email: " + d.get("email"));
      return lines.join("\n");
    }
    $$("[required]", form).forEach(function (input) {
      input.addEventListener("input", function () {
        var field = input.closest(".field");
        if (field && field.classList.contains("field--invalid") && input.checkValidity()) field.classList.remove("field--invalid");
      });
    });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if ($(".hp input", form) && $(".hp input", form).value) return; // bot trap
      if (!validate()) { status.textContent = "Just your name and a phone number, please."; return; }
      var via = (e.submitter && e.submitter.value) || lastVia;
      var text = compose();
      if (via === "email") {
        var to = form.getAttribute("data-email");
        window.location.href = "mailto:" + to + "?subject=" + encodeURIComponent("Project enquiry: Lumesova") + "&body=" + encodeURIComponent(text);
      } else {
        var num = form.getAttribute("data-whatsapp");
        window.open("https://wa.me/" + num + "?text=" + encodeURIComponent(text), "_blank", "noopener");
      }
      status.textContent = via === "email" ? "Your email is ready to send. Thank you!" : "WhatsApp is opening with your message. Just press send. Thank you!";
    });
  }

  /* ---- Current year ---- */
  // Copyright shows 2026-2027, and the end year moves forward by itself after 2027.
  $$("[data-year-end]").forEach(function (el) { el.textContent = Math.max(2027, new Date().getFullYear()); });

  /* ---- Products dropdown: tap/click the arrow, keyboard, Escape, click outside ---- */
  $$("[data-menu]").forEach(function (item) {
    var btn = item.querySelector(".nav__toggle");
    if (!btn) return;
    function set(open) { item.classList.toggle("is-open", open); btn.setAttribute("aria-expanded", open ? "true" : "false"); }
    btn.addEventListener("click", function (e) { e.stopPropagation(); set(!item.classList.contains("is-open")); });
    item.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && item.classList.contains("is-open")) { set(false); btn.focus(); }
    });
    item.addEventListener("focusout", function (e) { if (!item.contains(e.relatedTarget)) set(false); });
    document.addEventListener("click", function (e) { if (!item.contains(e.target)) set(false); });
    item.querySelectorAll(".mega a").forEach(function (a) { a.addEventListener("click", function () { set(false); }); });
  });

  /* ---- Category chips: the next category page opens at the same spot, not at the top ---- */
  (function () {
    var jump = document.querySelector(".jump");
    if (!jump) return;
    var cur = jump.querySelector('[aria-current="page"]');   /* phones: show the current category in the swipe row */
    if (cur && jump.scrollWidth > jump.clientWidth) jump.scrollLeft = cur.offsetLeft - jump.offsetLeft - 16;
    try {
      var y = sessionStorage.getItem("lsJumpY");
      if (y !== null && sessionStorage.getItem("lsJumpTo") === location.pathname) {
        if ("scrollRestoration" in history) history.scrollRestoration = "manual";
        var off = parseFloat(y), moved = false;
        var place = function () { if (!moved) window.scrollTo({ top: jump.getBoundingClientRect().top + window.scrollY - off, behavior: "instant" }); };
        ["wheel", "touchstart", "keydown", "mousedown"].forEach(function (ev) { window.addEventListener(ev, function () { moved = true; }, { once: true, passive: true }); });
        place();
        requestAnimationFrame(place);
        if (document.fonts && document.fonts.ready) document.fonts.ready.then(place);
        window.addEventListener("load", place, { once: true });
        setTimeout(place, 600);
      }
      sessionStorage.removeItem("lsJumpY"); sessionStorage.removeItem("lsJumpTo");
    } catch (e) {}
    jump.addEventListener("click", function (e) {
      var a = e.target.closest("a");
      if (!a) return;
      try {
        sessionStorage.setItem("lsJumpY", String(jump.getBoundingClientRect().top));
        sessionStorage.setItem("lsJumpTo", new URL(a.href).pathname);
      } catch (err) {}
    });
  })();

  /* ---- Product tabs (Internal / External and their types). Without JS every panel simply shows ---- */
  $$("[data-tabs]").forEach(function (list) {
    var tabs = [].slice.call(list.querySelectorAll('[role="tab"]'));
    function show(t, focus) {
      tabs.forEach(function (o) {
        var on = o === t;
        o.setAttribute("aria-selected", on ? "true" : "false");
        o.tabIndex = on ? 0 : -1;
        var panel = document.getElementById(o.getAttribute("aria-controls"));
        if (panel) panel.hidden = !on;
      });
      if (focus) t.focus();
    }
    tabs.forEach(function (t, i) {
      t.addEventListener("click", function () { show(t); });
      t.addEventListener("keydown", function (e) {
        if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
          e.preventDefault();
          show(tabs[(i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length], true);
        }
      });
    });
    var first = tabs.filter(function (t) { return t.getAttribute("aria-selected") === "true"; })[0] || tabs[0];
    if (first) show(first);
  });

  /* ---- FAQ: one answer open at a time (also in browsers without <details name>) ---- */
  $$(".faq").forEach(function (faq) {
    var items = faq.querySelectorAll("details");
    items.forEach(function (d) {
      d.addEventListener("toggle", function () {
        if (!d.open) return;
        items.forEach(function (o) { if (o !== d && o.open) o.open = false; });
      });
    });
  });

  // Last line on purpose: tells the inline failsafe in <head> the whole script ran without errors.
  window.__lumesova = true;
})();
