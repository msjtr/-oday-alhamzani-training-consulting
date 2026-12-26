/* صفحة الدخول */
(function () {
  "use strict";
  var $ = function (id) { return document.getElementById(id); };
  var msg = $("auth-msg");
  function show(text, ok) { msg.textContent = text; msg.className = "form-msg auth-msg " + (ok ? "ok" : "err"); msg.hidden = false; }
  function panel(name) {
    document.querySelectorAll("[data-panel]").forEach(function (p) { p.hidden = p.getAttribute("data-panel") !== name; });
    msg.hidden = true;
  }
  document.querySelectorAll("[data-go]").forEach(function (b) { b.addEventListener("click", function () { panel(b.getAttribute("data-go")); }); });

  function enter() {
    return API.isAdmin().then(function (yes) {
      if (yes) { location.replace("admin.html"); return; }
      return API.logout().then(function () { show("هذا الحساب ليس ضمن مشرفي الموقع."); });
    });
  }
  function wire(id, run) {
    var f = $(id), b = f.querySelector("[type=submit]");
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!f.checkValidity()) { f.reportValidity(); return; }
      msg.hidden = true; b.disabled = true;
      run(f).catch(function (er) {
        if (er.status === 400 || er.status === 401) show("البريد أو كلمة المرور غير صحيحة.");
        else if (er.status === 422) show("كلمة المرور غير مقبولة. اختر كلمة أقوى ومختلفة عن السابقة.");
        else if (er.status === 429) show("محاولات كثيرة. انتظر قليلاً ثم أعد المحاولة.");
        else show("تعذّر الاتصال. تحقق من الإنترنت وأعد المحاولة.");
      }).then(function () { b.disabled = false; });
    });
  }
  wire("login-form", function (f) { return API.login(f.elements.email.value.trim(), f.elements.password.value).then(enter); });
  wire("reset-form", function (f) {
    return API.recover(f.elements.email.value.trim(), location.origin + location.pathname)
      .then(function () { show("إن كان البريد مسجلاً فسيصله رابط الاستعادة.", true); });
  });
  wire("newpass-form", function (f) { return API.setPassword(f.elements.password.value).then(enter); });

  var p = new URLSearchParams(location.hash.slice(1));
  if (p.get("access_token")) {
    API.adopt(p);
    history.replaceState(null, "", location.pathname);
    if (p.get("type") === "recovery" || p.get("type") === "invite") panel("newpass"); else enter();
  } else if (p.get("error_description")) {
    history.replaceState(null, "", location.pathname);
    show("الرابط منتهٍ أو مستخدم من قبل. اطلب رابطاً جديداً.");
  } else {
    API.isAdmin().then(function (yes) { if (yes) location.replace("admin.html"); }).catch(function () {});
  }
})();
