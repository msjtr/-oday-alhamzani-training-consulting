/* عدي الهمزاني للتدريب والتطوير — سلوك الواجهة (بدون مكتبات) */
(function () {
  "use strict";

  var CFG = window.SITE_CONFIG || {};
  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  /* ---------- Drawer (الجوال) ---------- */
  var sidebar = $(".sidebar");
  var scrim = $(".scrim");
  var menuBtn = $(".menu-btn");
  function setDrawer(open) {
    if (!sidebar) return;
    sidebar.classList.toggle("open", open);
    if (scrim) scrim.classList.toggle("show", open);
    if (menuBtn) menuBtn.setAttribute("aria-expanded", String(open));
  }
  if (menuBtn) menuBtn.addEventListener("click", function () { setDrawer(!sidebar.classList.contains("open")); });
  if (scrim) scrim.addEventListener("click", function () { setDrawer(false); });
  $$(".drawer-close").forEach(function (b) { b.addEventListener("click", function () { setDrawer(false); }); });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") { setDrawer(false); closeLightbox(); }
  });
  $$(".sidebar a").forEach(function (a) { a.addEventListener("click", function () { setDrawer(false); }); });

  /* ---------- Lightbox للصور ---------- */
  var lb = null;
  function openLightbox(src, caption, alt) {
    closeLightbox();
    lb = document.createElement("div");
    lb.className = "lightbox";
    lb.setAttribute("role", "dialog");
    lb.setAttribute("aria-modal", "true");
    lb.setAttribute("aria-label", caption || "عرض الصورة");
    lb.innerHTML =
      '<button class="close" type="button">إغلاق ✕</button>' +
      '<div><img alt="" /><p></p></div>';
    var img = lb.querySelector("img");
    img.src = src;
    img.alt = alt || caption || "";
    lb.querySelector("p").textContent = caption || "";
    lb.addEventListener("click", function (e) { if (e.target === lb) closeLightbox(); });
    lb.querySelector(".close").addEventListener("click", closeLightbox);
    document.body.appendChild(lb);
    lb.querySelector(".close").focus();
  }
  function closeLightbox() {
    if (lb && lb.parentNode) lb.parentNode.removeChild(lb);
    lb = null;
  }
  $$("[data-lightbox]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      openLightbox(btn.getAttribute("data-lightbox"), btn.getAttribute("data-caption"), btn.getAttribute("data-alt"));
    });
  });

  /* ---------- فلاتر التبويبات (الخدمات / الملفات) ---------- */
  function wireFilter(tabsSel, itemSel, emptySel) {
    var tabs = $$(tabsSel);
    if (!tabs.length) return;
    tabs.forEach(function (tab) {
      tab.addEventListener("click", function () {
        var f = tab.getAttribute("data-filter");
        tabs.forEach(function (t) { t.setAttribute("aria-selected", String(t === tab)); });
        var count = 0;
        $$(itemSel).forEach(function (el) {
          var cats = (el.getAttribute("data-cat") || "").split(" ");
          var show = f === "all" || cats.indexOf(f) !== -1;
          el.hidden = !show;
          if (show) count++;
        });
        var empty = $(emptySel);
        if (empty) empty.hidden = count !== 0;
      });
    });
  }
  wireFilter(".tabs[data-scope='services'] .tab", "[data-service-item]", "[data-empty='services']");
  wireFilter(".tabs[data-scope='files'] .tab", "[data-file-item]", "[data-empty='files']");

  /* ---------- اختيار خدمة وعرض تفاصيلها ---------- */
  var serviceItems = $$("[data-service-item]");
  function selectService(id) {
    var found = false;
    $$("[data-service-detail]").forEach(function (d) {
      var on = d.getAttribute("data-service-detail") === id;
      d.hidden = !on;
      if (on) found = true;
    });
    serviceItems.forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.getAttribute("data-service-item") === id));
    });
    return found;
  }
  serviceItems.forEach(function (b) {
    b.addEventListener("click", function () {
      selectService(b.getAttribute("data-service-item"));
    });
  });
  if (serviceItems.length) {
    var initial = (location.hash || "").replace("#", "") || (serviceItems[0] && serviceItems[0].getAttribute("data-service-item"));
    if (!selectService(initial)) selectService(serviceItems[0].getAttribute("data-service-item"));
  }

  /* ---------- النماذج ---------- */
  var TABLES = { course_survey: "course_surveys", site_survey: "site_surveys", contact: "contact_messages" };
  var THANKS = {
    course_survey: "نشكرك من أعماق قلوبنا على تخصيصك الوقت لمشاركة رأيك. ملاحظاتك تساعدنا على تحسين جودة الدورات التدريبية.",
    site_survey: "شكرًا لوقتك. وصلتنا مشاركتك وسنستفيد منها في تحسين الموقع والخدمة.",
    contact: "وصلتنا رسالتك، وسيتواصل معك فريق عدي الهمزاني."
  };
  function showMsg(form, type, text) {
    var box = $(".form-msg", form);
    if (!box) return;
    box.className = "form-msg " + type;
    box.textContent = text;
    box.hidden = false;
    box.setAttribute("role", type === "ok" ? "status" : "alert");
  }

  /* سؤال الموافقة على النشر يظهر عند كتابة مشاركة */
  var testimony = $("#testimony"), consentBox = $("[data-consent]");
  function syncConsent() {
    if (!testimony || !consentBox) return;
    var on = testimony.value.trim() !== "";
    consentBox.hidden = !on;
    $("select", consentBox).disabled = !on;
  }
  if (testimony) { testimony.addEventListener("input", syncConsent); syncConsent(); }

  $$("form[data-form]").forEach(function (form) {
    var type = form.getAttribute("data-form");
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!form.checkValidity()) { form.reportValidity(); return; }
      var row = {};
      new FormData(form).forEach(function (v, k) { v = String(v).trim(); if (v) row[k] = v; });
      var bot = row.website; delete row.website;
      if (type === "contact") {
        var svc = $("select", form);
        row = { sender_name: row.name, phone: row.phone, message: row.message };
        if (svc.value) row.subject = svc.options[svc.selectedIndex].text;
      }
      if (row.overall) row.overall = Number(row.overall);
      var btn = $("button[type='submit']", form);
      btn.disabled = true; btn.textContent = "جارٍ الإرسال…";
      (bot ? Promise.resolve() : window.API.insert(TABLES[type], row)).then(function () {
        form.reset(); syncConsent();
        showMsg(form, "ok", THANKS[type]);
      }).catch(function () {
        /* الإجابات تبقى في النموذج ليعيد الزائر المحاولة */
        showMsg(form, "err", "لم يتم الإرسال، وإجاباتك ما زالت محفوظة أمامك. أعد المحاولة أو راسلنا على واتساب " + CFG.phoneDisplay + ".");
      }).then(function () { btn.disabled = false; btn.textContent = btn.getAttribute("data-label"); });
    });
  });

  /* اختيار الخدمة تلقائياً عند القدوم من صفحة الخدمات */
  var svcSel = $("form[data-form='contact'] #service"), want = new URLSearchParams(location.search).get("service");
  if (svcSel && want && $$("option", svcSel).some(function (o) { return o.value === want; })) svcSel.value = want;

  /* ---------- محتوى من قاعدة البيانات (المكتوب في الصفحة يبقى عند تعذر الاتصال) ---------- */
  function make(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function quiet() {}
  var courseList = $("[data-courses]"), courseSel = $("#course");
  if (window.API && (courseList || courseSel)) {
    API.read("services_courses?select=title&is_published=is.true&slug=not.in.(plant,leadership,kits)&order=sort_order.asc,created_at.asc").then(function (rows) {
      if (!rows.length) return;
      if (courseList) courseList.replaceChildren.apply(courseList, rows.map(function (r) { return make("li", "", r.title); }));
      if (courseSel) {
        var cur = courseSel.value;
        $$("option", courseSel).slice(1).forEach(function (o) { o.remove(); });
        rows.forEach(function (r) { var o = make("option", "", r.title); o.value = r.title; courseSel.append(o); });
        if (cur) courseSel.value = cur;
      }
    }).catch(quiet);
  }
  var testi = $("[data-testimonials]");
  if (window.API && testi) {
    API.read("rpc/approved_testimonials").then(function (rows) {
      if (!rows.length) return;
      var grid = $(".testi-grid", testi);
      rows.slice(0, 9).forEach(function (r) {
        var f = make("figure", "testi-card"), st = make("div", "testi-stars", "★★★★★".slice(0, r.rating));
        st.setAttribute("aria-label", r.rating + " من 5");
        f.append(st, make("blockquote", "", r.testimony), make("figcaption", "", r.author || "أحد العملاء"));
        grid.append(f);
      });
      testi.hidden = false;
    }).catch(quiet);
  }
  function safe(u) { return /^https:\/\//.test(u); }
  var files = $("[data-db-files]");
  if (window.API && files) {
    API.read("media_files?select=title,url&type=eq.pdf&is_published=is.true&order=sort_order.asc,created_at.desc").then(function (rows) {
      rows = rows.filter(function (r) { return safe(r.url); });
      if (!rows.length) return;
      rows.forEach(function (r) {
        var a = make("a", "file-link"); a.href = r.url; a.target = "_blank"; a.rel = "noopener";
        a.append(make("span", "file-tag", "PDF"), make("strong", "", r.title), make("span", "file-go", "فتح ←"));
        files.append(a);
      });
      files.hidden = false; $("[data-files-empty]").hidden = true;
    }).catch(quiet);
  }
  var gal = $("[data-db-images]");
  if (window.API && gal) {
    API.read("media_files?select=title,url&type=eq.img&is_published=is.true&order=sort_order.asc,created_at.desc").then(function (rows) {
      rows.filter(function (r) { return safe(r.url); }).reverse().forEach(function (r) {
        var f = make("figure", "ev-fig"), b = make("button", "thumb"), i = make("img");
        b.type = "button"; i.src = r.url; i.alt = r.title; i.loading = "lazy"; b.append(i);
        b.addEventListener("click", function () { openLightbox(r.url, r.title, r.title); });
        f.append(b, make("figcaption", "", r.title)); gal.prepend(f);
      });
    }).catch(quiet);
  }

  /* الملصقات: تظهر ثمانية ثم الباقي بالضغط */
  var more = $("[data-more-posters]"), posters = $$(".poster");
  if (more) {
    posters.slice(8).forEach(function (p) { p.hidden = true; });
    more.addEventListener("click", function () { posters.forEach(function (p) { p.hidden = false; }); more.parentNode.hidden = true; });
  }
})();
