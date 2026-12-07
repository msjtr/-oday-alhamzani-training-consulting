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
