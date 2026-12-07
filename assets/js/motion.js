/* شاشة التحية، انتقال الصفحات، وظهور العناصر عند التمرير */
(function () {
  "use strict";

  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- شاشة التحية: تظهر مرة واحدة لكل جلسة ---------- */
  var splash = document.getElementById("splash");
  if (splash) {
    var seen = false;
    try { seen = sessionStorage.getItem("splash-seen") === "1"; } catch (e) { /* تجاهل */ }
    if (seen) {
      splash.classList.add("is-gone");
    } else {
      try { sessionStorage.setItem("splash-seen", "1"); } catch (e) { /* تجاهل */ }
      var hide = function () {
        if (splash.classList.contains("is-hidden")) return;
        splash.classList.add("is-hidden");
        setTimeout(function () { splash.classList.add("is-gone"); }, 650);
      };
      splash.addEventListener("click", hide);
      setTimeout(hide, reduce ? 300 : 2300);
    }
  }

  /* ---------- انتقال الصفحات ---------- */
  document.body.classList.add("page-enter");
  setTimeout(function () { document.body.classList.remove("page-enter"); }, 800);

  document.addEventListener("click", function (e) {
    if (e.defaultPrevented || e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey) return;
    var a = e.target.closest && e.target.closest("a[href]");
    if (!a) return;
    var href = a.getAttribute("href");
    if (!href || href.charAt(0) === "#" || a.target || a.hasAttribute("download")) return;
    if (/^(https?:|mailto:|tel:)/i.test(href)) return;
    if (reduce) return;
    var sameFile = href.split("#")[0] === location.pathname.split("/").pop();
    if (sameFile) return;
    e.preventDefault();
    document.body.classList.add("page-leave");
    setTimeout(function () { window.location.href = href; }, 240);
  });

  /* ---------- ظهور العناصر عند التمرير ---------- */
  if (reduce || !("IntersectionObserver" in window)) return;

  var targets = Array.prototype.slice.call(document.querySelectorAll(
    ".hero-text > *, .stat, .card, .file-row, .list-item, .gallery figure, .section-title, .page-head > *, .video-stage, .split > *"
  ));
  var index = 0;
  targets.forEach(function (el) {
    el.classList.add("reveal");
    el.style.setProperty("--d", (index % 4) * 90 + "ms");
    index++;
  });

  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) return;
      var el = entry.target;
      el.classList.add("in");
      io.unobserve(el);
      /* بعد انتهاء الحركة نزيل الكلاسات حتى تعمل تأثيرات التمرير والضغط بحرية */
      setTimeout(function () {
        el.classList.remove("reveal", "in");
        el.style.removeProperty("--d");
      }, 1100);
    });
  }, { threshold: 0.12, rootMargin: "0px 0px -40px 0px" });

  targets.forEach(function (el) { io.observe(el); });
})();

/* ---------- الأرقام: تعدّ عند الظهور، وتعود للصفر عند الخروج، فتعدّ من جديد عند العودة ---------- */
(function () {
  "use strict";
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var nodes = Array.prototype.slice.call(document.querySelectorAll("[data-count]"));
  if (!nodes.length || reduce || !("IntersectionObserver" in window)) return;

  function render(el, v) {
    var d = Number(el.getAttribute("data-decimals") || 0);
    var num = d ? v.toFixed(d) : Math.round(v).toLocaleString("en-US");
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
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (en.isIntersecting) run(en.target); else reset(en.target);
    });
  }, { threshold: 0.6 });
  nodes.forEach(function (el) { io.observe(el); });
})();
