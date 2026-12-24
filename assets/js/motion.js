/* الحركة: شاشة الافتتاح والانتقال بينها، ظهور العناصر، الأرقام، والنقر بتأثير الموجة */
(function () {
  "use strict";

  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- شاشة الافتتاح ----------
     تظهر في كل تحميل وكل انتقال بين الصفحات:
     الشعار يظهر، ثم العبارة تنزل حرفاً حرفاً، ثم تنفتح الشاشة نصفين (≈ 3.9 ثانية). */
  var splash = document.getElementById("splash");
  var playing = false;
  var timers = [];

  function finishSplash() {
    if (!splash) return;
    timers.forEach(clearTimeout);
    splash.classList.remove("play", "closing");
    splash.classList.add("is-gone");
    playing = false;
  }

  /* تقسيم العبارة إلى كلمات (وليس حروفاً) حتى تبقى الحروف العربية متصلة */
  function buildWords(el) {
    if (!el || el.getAttribute("data-split") === "1") return;
    var words = el.textContent.trim().split(/\s+/);
    el.textContent = "";
    words.forEach(function (w, i) {
      var s = document.createElement("span");
      s.className = "ch";
      s.style.setProperty("--d", i * 260 + "ms");
      s.textContent = w;
      el.appendChild(s);
      if (i < words.length - 1) el.appendChild(document.createTextNode(" "));
    });
    el.setAttribute("data-split", "1");
  }

  if (splash) {
    buildWords(splash.querySelector(".splash-hi"));
    if (reduce) {
      finishSplash();
    } else {
      splash.classList.remove("is-gone");
      splash.classList.add("play");
      playing = true;
      timers.push(setTimeout(finishSplash, 3900));
      splash.addEventListener("click", function () { if (playing) finishSplash(); });
    }
  }

  /* عند الانتقال: الشاشة تُغلق بنفس الأسلوب ثم تُفتح في الصفحة الجديدة */
  document.addEventListener("click", function (e) {
    if (e.defaultPrevented || e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey) return;
    var a = e.target.closest && e.target.closest("a[href]");
    if (!a) return;
    var href = a.getAttribute("href");
    if (!href || href.charAt(0) === "#" || a.target || a.hasAttribute("download")) return;
    if (/^(https?:|mailto:|tel:)/i.test(href)) return;
    if (href.split("#")[0] === location.pathname.split("/").pop()) return;
    if (!splash || reduce) return;
    e.preventDefault();
    timers.forEach(clearTimeout);
    playing = false;
    splash.classList.remove("is-gone", "play");
    splash.classList.add("closing");
    setTimeout(function () { window.location.href = href; }, 720);
  });

  /* ---------- النقر بتأثير الموجة على القوالب والأزرار ---------- */
  var RIPPLE_SEL = ".card, .btn, .list-item, .channel, .tab, .stat, .file-row, .nav-list a, .bottomnav a, .gallery button.thumb, .star-btn";
  document.addEventListener("pointerdown", function (e) {
    var host = e.target.closest && e.target.closest(RIPPLE_SEL);
    if (!host || host.disabled) return;
    var r = host.getBoundingClientRect();
    var size = Math.max(r.width, r.height) * 1.6;
    var dot = document.createElement("span");
    dot.className = "ripple";
    dot.style.width = dot.style.height = size + "px";
    dot.style.left = (e.clientX - r.left - size / 2) + "px";
    dot.style.top = (e.clientY - r.top - size / 2) + "px";
    if (getComputedStyle(host).position === "static") host.style.position = "relative";
    host.classList.add("ripple-host");
    host.appendChild(dot);
    setTimeout(function () { if (dot.parentNode) dot.parentNode.removeChild(dot); }, 700);
  });

  /* ---------- ظهور العناصر عند التمرير (في الاتجاهين) ----------
     عند الدخول للشاشة: القالب وأيقوناته تتحرك ثم تستقر.
     عند الخروج: تعود لوضعها الأول، فتتحرك من جديد عند الرجوع. */
  if (!reduce && "IntersectionObserver" in window) {
    var targets = Array.prototype.slice.call(document.querySelectorAll(
      ".hero-text > *, .stat, .card, .file-row, .list-item, .gallery figure, .section-title, .page-head > *, .video-stage, .split > *, .channel, .steps li, .achv-item, .method-step, .skill, .duty, .pull-quote, .goal, .bento-card, .hv-step, .hv-quote"
    ));
    targets.forEach(function (el, i) {
      el.classList.add("reveal");
      el.style.setProperty("--d", (i % 4) * 90 + "ms");
    });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        entry.target.classList.toggle("in", entry.isIntersecting);
      });
    }, { threshold: 0.2, rootMargin: "0px 0px -6% 0px" });
    targets.forEach(function (el) { io.observe(el); });
  }

  /* ---------- الأرقام: تعدّ عند الظهور، وتعود للصفر عند الخروج ---------- */
  (function () {
    var nodes = Array.prototype.slice.call(document.querySelectorAll("[data-count]"));
    if (!nodes.length || reduce || !("IntersectionObserver" in window)) return;

    function render(el, v) {
      var d = Number(el.getAttribute("data-decimals") || 0);
      var plain = el.getAttribute("data-plain") === "1";
      var num = plain ? String(Math.round(v)) : v.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
      el.textContent = (el.getAttribute("data-prefix") || "") + num + (el.getAttribute("data-suffix") || "");
    }
    function run(el) {
      var target = Number(el.getAttribute("data-count"));
      var start = null;
      cancelAnimationFrame(el._raf || 0);
      function step(t) {
        if (start === null) start = t;
        var k = Math.min(1, (t - start) / 1500);
        render(el, target * (1 - Math.pow(1 - k, 3)));
        if (k < 1) el._raf = requestAnimationFrame(step);
      }
      el._raf = requestAnimationFrame(step);
    }
    function reset(el) {
      cancelAnimationFrame(el._raf || 0);
      render(el, 0);
    }
    nodes.forEach(reset);
    var io2 = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) run(en.target); else reset(en.target);
      });
    }, { threshold: 0.6 });
    nodes.forEach(function (el) { io2.observe(el); });
  })();
})();
