/* شرائح أفقية: تتحرك تلقائياً، وتتوقف عند المرور أو اللمس، وتظهر تحتها مسار يبيّن الموضع */
(function () {
  "use strict";
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var DELAY = 4500;

  document.querySelectorAll("[data-carousel]").forEach(function (el) {
    var bar = document.createElement("div");
    bar.className = "car-bar";
    bar.setAttribute("aria-hidden", "true");
    var fill = document.createElement("span");
    bar.appendChild(fill);
    el.parentNode.insertBefore(bar, el.nextSibling);

    var rtl = getComputedStyle(el).direction === "rtl";
    var paused = false, timer = null;

    function max() { return el.scrollWidth - el.clientWidth; }
    function pos() { return Math.abs(el.scrollLeft); }
    function step() {
      var item = el.firstElementChild;
      if (!item) return el.clientWidth;
      var gap = parseFloat(getComputedStyle(el).columnGap) || 0;
      return item.getBoundingClientRect().width + gap;
    }
    function paint() {
      var m = max();
      var ratio = m > 0 ? pos() / m : 0;
      var visible = m > 0 ? el.clientWidth / el.scrollWidth : 1;
      fill.style.width = Math.max(visible * 100, 12) + "%";
      fill.style.insetInlineStart = (ratio * (100 - Math.max(visible * 100, 12))) + "%";
    }
    function next() {
      if (paused || max() <= 2) return;
      var dir = rtl ? -1 : 1;
      if (pos() >= max() - 2) {
        el.scrollTo({ left: 0, behavior: reduce ? "auto" : "smooth" });
      } else {
        el.scrollBy({ left: dir * step(), behavior: reduce ? "auto" : "smooth" });
      }
    }
    function start() { if (!reduce && !timer) timer = setInterval(next, DELAY); }
    function stop() { clearInterval(timer); timer = null; }

    el.addEventListener("scroll", paint, { passive: true });
    el.addEventListener("pointerenter", function () { paused = true; });
    el.addEventListener("pointerleave", function () { paused = false; });
    el.addEventListener("touchstart", function () { paused = true; }, { passive: true });
    el.addEventListener("touchend", function () { setTimeout(function () { paused = false; }, 3000); }, { passive: true });
    window.addEventListener("resize", paint);

    /* لا تتحرك إلا وهي ظاهرة على الشاشة */
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (e) { e.isIntersecting ? start() : stop(); });
      }).observe(el);
    } else { start(); }
    paint();
  });
})();
