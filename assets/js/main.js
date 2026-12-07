/* عدي الهمزاني للتدريب والتطوير — سلوك الواجهة (بدون مكتبات) */
(function () {
  "use strict";

  var CFG = window.SITE_CONFIG || {};
  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  /* ---------- رابط منصة تيرا ---------- */
  $$("[data-terra-link]").forEach(function (a) {
    if (CFG.TERRA_URL) {
      a.setAttribute("href", CFG.TERRA_URL);
      a.setAttribute("target", "_blank");
      a.setAttribute("rel", "noopener");
    } else {
      a.setAttribute("aria-disabled", "true");
      a.addEventListener("click", function (e) { e.preventDefault(); });
    }
  });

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

  /* ---------- مشغّل الفيديو ---------- */
  $$(".video-stage").forEach(function (stage) {
    var btn = $(".play-overlay", stage);
    var note = stage.parentNode.querySelector(".video-note");
    var src = stage.getAttribute("data-src");
    if (!btn) return;
    btn.addEventListener("click", function () {
      if (!src) {
        if (note) note.textContent = "هذا الفيديو قيد الإضافة. يتم عرضه هنا فور إضافة رابطه في ملف الإعدادات.";
        return;
      }
      var v = document.createElement("video");
      v.src = src;
      v.controls = true;
      v.autoplay = true;
      v.playsInline = true;
      v.setAttribute("preload", "metadata");
      v.setAttribute("poster", stage.getAttribute("data-poster") || "");
      stage.innerHTML = "";
      stage.appendChild(v);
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

  /* ---------- اختيار النجوم ---------- */
  $$(".stars").forEach(function (wrap) {
    var input = $("input[type='hidden']", wrap);
    var btns = $$(".star-btn", wrap);
    var label = wrap.parentNode.querySelector(".star-label");
    function paint(value) {
      btns.forEach(function (b) {
        b.setAttribute("aria-pressed", String(Number(b.getAttribute("data-value")) <= value));
      });
      if (label) label.textContent = value ? value + " من 5" : "اختر التقييم";
    }
    btns.forEach(function (b) {
      b.addEventListener("click", function () {
        var v = Number(b.getAttribute("data-value"));
        input.value = String(v);
        paint(v);
        wrap.parentNode.querySelector(".field-error") && (wrap.parentNode.querySelector(".field-error").hidden = true);
      });
    });
    paint(0);
  });

  /* ---------- النماذج ---------- */
  function showMsg(form, type, text) {
    var box = $(".form-msg", form);
    if (!box) return;
    box.className = "form-msg " + (type === "ok" ? "ok" : "err");
    box.textContent = text;
    box.hidden = false;
    box.setAttribute("role", type === "ok" ? "status" : "alert");
  }

  function sendPayload(payload) {
    if (CFG.FORM_ENDPOINT) {
      var headers = Object.assign({ "Content-Type": "application/json" }, CFG.FORM_HEADERS || {});
      return fetch(CFG.FORM_ENDPOINT, { method: "POST", headers: headers, body: JSON.stringify(payload) })
        .then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return true; });
    }
    /* لا توجد نقطة استقبال بعد: نفتح البريد برسالة جاهزة */
    var subject = payload.form_type === "evaluation" ? "تقييم دورة" : "طلب خدمة أو تواصل";
    var body = Object.keys(payload).filter(function (k) { return k !== "form_type"; })
      .map(function (k) { return k + ": " + payload[k]; }).join("\n");
    window.location.href = "mailto:" + CFG.email + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
    return Promise.resolve(false);
  }

  $$("form[data-form]").forEach(function (form) {
    var type = form.getAttribute("data-form");
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var msg = $(".form-msg", form);
      if (msg) msg.hidden = true;

      /* التحقق من النجوم */
      var ratingErr = false;
      $$(".stars", form).forEach(function (wrap) {
        var input = $("input[type='hidden']", wrap);
        var err = wrap.parentNode.querySelector(".field-error");
        if (!input.value && wrap.hasAttribute("data-required")) {
          ratingErr = true;
          if (err) err.hidden = false;
        }
      });
      if (ratingErr) { showMsg(form, "err", "يرجى اختيار التقييم لكل بند قبل الإرسال."); return; }
      if (!form.checkValidity()) { form.reportValidity(); return; }

      var data = new FormData(form);
      var payload = { form_type: type };
      data.forEach(function (v, k) { if (String(v).trim() !== "") payload[k] = String(v).trim(); });
      payload.created_at = new Date().toISOString();
      payload.page = location.pathname;

      var btn = $("button[type='submit']", form);
      if (btn) { btn.disabled = true; btn.textContent = "جارٍ الإرسال…"; }

      sendPayload(payload).then(function (saved) {
        if (saved === false && !CFG.FORM_ENDPOINT) {
          showMsg(form, "ok", "فتحنا برنامج البريد لإرسال رسالتك. إذا لم يُفتح، راسلنا مباشرة على " + CFG.email + ".");
        } else {
          showMsg(form, "ok", type === "evaluation"
            ? "شكراً لمشاركتك! تم استلام تقييمك بنجاح وسيتم مراجعته ونشره في لوحة آراء العملاء."
            : "تم استلام رسالتك بنجاح، سيتواصل معك فريق عدي الهمزاني في أقرب وقت.");
        }
        form.reset();
        $$(".stars", form).forEach(function (wrap) {
          $$(".star-btn", wrap).forEach(function (b) { b.setAttribute("aria-pressed", "false"); });
          var lbl = wrap.parentNode.querySelector(".star-label");
          if (lbl) lbl.textContent = "اختر التقييم";
        });
      }).catch(function () {
        showMsg(form, "err", "تعذّر إرسال الرسالة الآن. يرجى المحاولة لاحقاً أو التواصل عبر واتساب.");
      }).then(function () {
        if (btn) { btn.disabled = false; btn.textContent = btn.getAttribute("data-label") || "إرسال"; }
      });
    });
  });

  /* ---------- تعبئة نموذج التواصل من رابط الخدمة ?service=ID ---------- */
  var params = new URLSearchParams(location.search);
  var preset = params.get("service");
  if (preset) {
    var sel = $("select[name='service']");
    if (sel) {
      var opt = $("option[value='" + preset.replace(/'/g, "") + "']", sel);
      if (opt) sel.value = preset;
    }
  }
})();
