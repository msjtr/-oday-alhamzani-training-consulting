/* إدارة الموقع: الردود والرسائل والدورات والوسائط */
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function day(d) { return new Date(d).toLocaleString("ar-SA-u-ca-gregory-nu-latn", { dateStyle: "medium", timeStyle: "short" }); }

  var COURSE_Q = { client_name: "الاسم", course: "الدورة", goals: "وضوح الأهداف", benefit: "الاستفادة", content_quality: "جودة المحتوى", hall: "تجهيزات القاعة", hall_notes: "ملاحظات القاعة", coverage: "تغطية المدرب للدورة", delivery: "إيصال المعلومة", responsiveness: "التجاوب مع الأسئلة", tools: "استخدام الأدوات", punctuality: "الالتزام بالوقت", recommend: "ينصح غيره", repeat: "يرغب بالتكرار", opinion: "رأيه في التدريب", recommendations: "توصيات", future_courses: "دورات مقترحة" };
  var SITE_Q = { visitor_name: "الاسم", role: "الصفة", heard_from: "كيف عرف عنا", site_ease: "سهولة الموقع", found: "وجد ما يبحث عنه", course_info: "وضوح معلومات الدورات", reply_speed: "سرعة الرد", format: "طريقة التدريب المفضلة", overall: "التقييم العام من 5", improve: "ما يقترح تحسينه", testimony: "المشاركة", consent: "الموافقة على النشر" };

  var TABS = {
    course_surveys: { name: "استبانة الدورات", q: COURSE_Q, title: function (r) { return r.course; }, sub: function (r) { return r.client_name || "بلا اسم"; },
      filters: [["الكل", ""], ["ينصح بالتدريب", "recommend=eq.نعم"], ["لا ينصح", "recommend=eq.لا"]] },
    site_surveys: { name: "آراء الزوار", q: SITE_Q, title: function (r) { return r.visitor_name || "زائر بلا اسم"; }, sub: function (r) { return r.role + " · " + r.overall + " من 5"; },
      badge: function (r) { return r.is_approved ? ["منشور", "ok"] : canPublish(r) ? ["بانتظار اعتمادك", "wait"] : null; },
      filters: [["الكل", ""], ["بانتظار الاعتماد", "is_approved=is.false&testimony=not.is.null&consent=like.نعم*"], ["المنشورة", "is_approved=is.true"]] },
    contact_messages: { name: "الرسائل", q: { sender_name: "المرسل", phone: "الجوال أو البريد", subject: "الخدمة", message: "الرسالة" }, title: function (r) { return r.sender_name; }, sub: function (r) { return r.subject || "بلا خدمة محددة"; },
      badge: function (r) { return r.is_handled ? ["تم الرد", "ok"] : ["جديدة", "wait"]; },
      filters: [["الكل", ""], ["الجديدة", "is_handled=is.false"], ["تم الرد", "is_handled=is.true"]] },
    services_courses: { name: "الدورات", order: "sort_order.asc,created_at.asc", title: function (r) { return r.title; }, sub: function () { return ""; }, hidden: "slug=not.in.(plant,leadership,kits)",
      badge: function (r) { return r.is_published ? ["ظاهرة", "ok"] : ["مخفية", "off"]; },
      filters: [["الكل", ""], ["الظاهرة", "is_published=is.true"], ["المخفية", "is_published=is.false"]] },
    media_files: { name: "الصور والملفات", title: function (r) { return r.title; }, sub: function (r) { return r.type === "pdf" ? "ملف PDF" : r.type === "img" ? "صورة" : "فيديو"; },
      badge: function (r) { return r.is_published ? ["ظاهر", "ok"] : ["مخفي", "off"]; },
      filters: [["الكل", ""], ["الملفات", "type=eq.pdf"], ["الصور", "type=eq.img"]] }
  };
  var state = { tab: "course_surveys", filter: 0, size: 10, page: 0, run: 0 };
  function canPublish(r) { return !!r.testimony && /^نعم/.test(r.consent || ""); }

  function fail(e) {
    if (e && e.status === 401) { API.logout().then(function () { location.replace("login.html"); }); return; }
    note("تعذّر تنفيذ العملية. أعد المحاولة.", false);
  }
  function note(text, ok) {
    var n = $("adm-note"); if (!n) return;
    n.textContent = text; n.className = "form-msg " + (ok ? "ok" : "err"); n.hidden = false;
  }
  function count(q) { return API.admin(q + "&select=id&limit=1", { headers: { Prefer: "count=exact" } }).then(function (r) { return Number((r.range || "/0").split("/")[1]) || 0; }); }

  function stats() {
    var items = [["ردود الدورات", "course_surveys?"], ["آراء الزوار", "site_surveys?"], ["آراء تنتظر اعتمادك", "site_surveys?" + TABS.site_surveys.filters[1][1]], ["رسائل جديدة", "contact_messages?is_handled=is.false"]];
    return Promise.all(items.map(function (i) { return count(i[1]); })).then(function (n) {
      $("adm-stats").replaceChildren.apply($("adm-stats"), items.map(function (i, k) {
        var c = el("div", "adm-stat"); c.append(el("strong", "", n[k]), el("span", "", i[0])); return c;
      }));
    });
  }

  function button(text, cls, fn) {
    var b = el("button", "btn btn-sm " + cls, text); b.type = "button";
    b.addEventListener("click", function () { b.disabled = true; fn().catch(fail).then(function () { b.disabled = false; }); });
    return b;
  }
  function patch(id, body) {
    return API.admin(state.tab + "?id=eq." + id, { method: "PATCH", body: body, headers: { Prefer: "return=minimal" } }).then(function () { return Promise.all([stats(), list()]); });
  }

  function row(r) {
    var t = TABS[state.tab], d = el("details", "adm-row"), s = el("summary");
    var main = el("span", "adm-main"); main.append(el("strong", "", t.title(r)), el("small", "", [t.sub(r), day(r.created_at)].filter(Boolean).join(" · ")));
    s.append(main);
    var b = t.badge && t.badge(r); if (b) s.append(el("span", "adm-badge " + b[1], b[0]));
    d.append(s);
    var body = el("div", "adm-detail");
    if (t.q) {
      var dl = el("dl");
      Object.keys(t.q).forEach(function (k) { if (r[k] == null || r[k] === "") return; var w = el("div"); w.append(el("dt", "", t.q[k]), el("dd", "", r[k])); dl.append(w); });
      body.append(dl);
    }
    var act = el("div", "adm-act");
    if (state.tab === "site_surveys" && (canPublish(r) || r.is_approved)) act.append(button(r.is_approved ? "إيقاف النشر" : "اعتماد ونشر", r.is_approved ? "btn-ghost" : "btn-gold", function () { return patch(r.id, { is_approved: !r.is_approved }); }));
    if (state.tab === "contact_messages") act.append(button(r.is_handled ? "إرجاع إلى الجديدة" : "تم الرد", r.is_handled ? "btn-ghost" : "btn-navy", function () { return patch(r.id, { is_handled: !r.is_handled }); }));
    if ("is_published" in r) act.append(button(r.is_published ? "إخفاء من الموقع" : "إظهار في الموقع", r.is_published ? "btn-ghost" : "btn-gold", function () { return patch(r.id, { is_published: !r.is_published }); }));
    if (r.url) { var a = el("a", "btn btn-sm btn-ghost", "فتح"); a.href = /^https:\/\//.test(r.url) ? r.url : "#"; a.target = "_blank"; a.rel = "noopener"; act.append(a); }
    if (act.childNodes.length) body.append(act);
    d.append(body);
    return d;
  }

  function list() {
    var t = TABS[state.tab], run = ++state.run, f = t.filters[state.filter][1];
    var q = [state.tab + "?select=*", "order=" + (t.order || "created_at.desc"), f, t.hidden].filter(Boolean).join("&");
    if (state.size) q += "&limit=" + state.size + "&offset=" + state.page * state.size;
    return API.admin(q, { headers: { Prefer: "count=exact" } }).then(function (res) {
      if (run !== state.run) return;
      var total = Number((res.range || "/0").split("/")[1]) || 0, box = $("adm-list");
      box.replaceChildren.apply(box, res.data.length ? res.data.map(row) : [el("p", "empty", "لا يوجد شيء هنا بعد.")]);
      var pages = state.size ? Math.max(1, Math.ceil(total / state.size)) : 1;
      $("adm-prev").disabled = state.page === 0; $("adm-next").disabled = state.page >= pages - 1;
      $("adm-page").textContent = "صفحة " + (state.page + 1) + " من " + pages + " · العدد " + total;
    });
  }

  function select(label, opts, value, fn) {
    var w = el("label", "adm-pick"), s = el("select");
    opts.forEach(function (o) { var x = el("option", "", o[0]); x.value = o[1]; s.append(x); });
    s.value = value; s.addEventListener("change", function () { fn(s.value); });
    w.append(el("span", "", label), s); return w;
  }

  function addForm() {
    var media = state.tab === "media_files";
    if (!media && state.tab !== "services_courses") return null;
    var d = el("details", "adm-row adm-add"), s = el("summary"); s.append(el("strong", "", media ? "+ إضافة صورة أو ملف" : "+ إضافة دورة")); d.append(s);
    var f = el("form", "adm-detail form");
    function field(label, node) { var w = el("div", "field"), l = el("label", "", label); node.id = "add-" + node.name; l.htmlFor = node.id; w.append(l, node); f.append(w); return node; }
    var ti = el("input"); ti.name = "title"; ti.required = true; ti.minLength = 2; ti.maxLength = 200; field(media ? "العنوان" : "اسم الدورة", ti);
    var ty, u;
    if (media) {
      ty = el("select"); ty.name = "type"; [["pdf", "ملف PDF"], ["img", "صورة"]].forEach(function (o) { var x = el("option", "", o[1]); x.value = o[0]; ty.append(x); }); field("النوع", ty);
      u = el("input"); u.name = "url"; u.type = "url"; u.required = true; u.pattern = "https://.*"; u.dir = "ltr"; u.placeholder = "https://"; field("الرابط المباشر للملف", u);
    }
    var b = el("button", "btn btn-gold btn-sm", "إضافة"); b.type = "submit"; f.append(b);
    f.addEventListener("submit", function (e) {
      e.preventDefault(); if (!f.reportValidity()) return; b.disabled = true;
      var body = { title: ti.value.trim() }; if (media) { body.type = ty.value; body.url = u.value.trim(); }
      API.admin(state.tab, { method: "POST", body: body, headers: { Prefer: "return=minimal" } }).then(function () { f.reset(); d.open = false; note("تمت الإضافة وظهرت في الموقع.", true); return list(); }).catch(fail).then(function () { b.disabled = false; });
    });
    d.append(f); return d;
  }

  function open(tab) {
    state.tab = tab; state.filter = 0; state.page = 0;
    Array.prototype.forEach.call($("adm-tabs").children, function (b) { b.setAttribute("aria-selected", String(b.dataset.tab === tab)); });
    var bar = el("div", "adm-bar");
    bar.append(select("عرض", TABS[tab].filters.map(function (f, i) { return [f[0], i]; }), 0, function (v) { state.filter = Number(v); state.page = 0; list().catch(fail); }),
      select("العدد", [["10", 10], ["20", 20], ["50", 50], ["100", 100], ["الكل", 0]], state.size, function (v) { state.size = Number(v); state.page = 0; list().catch(fail); }));
    var n = el("p", "form-msg"); n.id = "adm-note"; n.hidden = true;
    var box = el("div", "adm-list"); box.id = "adm-list"; box.append(el("p", "empty", "جارٍ التحميل…"));
    var nav = el("div", "adm-nav"), p = el("button", "btn btn-ghost btn-sm", "السابق"), x = el("button", "btn btn-ghost btn-sm", "التالي"), g = el("span");
    p.id = "adm-prev"; x.id = "adm-next"; g.id = "adm-page"; p.type = x.type = "button";
    p.onclick = function () { state.page--; list().catch(fail); }; x.onclick = function () { state.page++; list().catch(fail); };
    nav.append(p, g, x);
    $("adm-body").replaceChildren.apply($("adm-body"), [bar, n, addForm(), box, nav].filter(Boolean));
    list().catch(fail);
  }

  Object.keys(TABS).forEach(function (k) {
    var b = el("button", "tab", TABS[k].name); b.type = "button"; b.dataset.tab = k; b.setAttribute("role", "tab");
    b.addEventListener("click", function () { open(k); }); $("adm-tabs").append(b);
  });
  $("adm-out").addEventListener("click", function () { API.logout().then(function () { location.replace("login.html"); }); });

  API.isAdmin().then(function (yes) {
    if (!yes) { location.replace("login.html"); return; }
    $("adm-wait").hidden = true; $("admin").hidden = false;
    stats().catch(fail); open(state.tab);
  }).catch(function (e) {
    if (e.status) location.replace("login.html"); else $("adm-wait").textContent = "تعذّر الاتصال. تحقق من الإنترنت ثم حدّث الصفحة.";
  });
})();
