/* الاتصال بقاعدة البيانات (Supabase) بلا مكتبات */
(function () {
  "use strict";
  var CFG = window.SITE_CONFIG || {};
  var KEY = "oday-session";

  function readSession() { try { return JSON.parse(localStorage.getItem(KEY) || "null"); } catch (e) { return null; } }
  function saveSession(s) {
    try { s ? localStorage.setItem(KEY, JSON.stringify(s)) : localStorage.removeItem(KEY); } catch (e) { /* التخزين مغلق */ }
    mem = s;
  }
  var mem = readSession();

  function call(path, opts, token) {
    opts = opts || {};
    var h = Object.assign({ apikey: CFG.SUPABASE_KEY }, opts.headers || {});
    if (token) h.Authorization = "Bearer " + token;
    if (opts.body) h["Content-Type"] = "application/json";
    return fetch(CFG.SUPABASE_URL + path, { method: opts.method || "GET", headers: h, body: opts.body ? JSON.stringify(opts.body) : undefined, cache: "no-store" })
      .then(function (r) {
        return r.text().then(function (t) {
          var d = null;
          try { d = t ? JSON.parse(t) : null; } catch (e) { d = null; }
          if (!r.ok) { var er = new Error((d && (d.msg || d.message || d.error_description)) || "HTTP " + r.status); er.status = r.status; throw er; }
          return { data: d, range: r.headers.get("content-range") };
        });
      });
  }
  function keep(d) {
    var s = { access: d.access_token, refresh: d.refresh_token, exp: Date.now() + (d.expires_in || 3600) * 1000 };
    saveSession(s);
    return s;
  }
  function token() {
    if (!mem) return Promise.reject(Object.assign(new Error("no session"), { status: 401 }));
    if (mem.exp - Date.now() > 60000) return Promise.resolve(mem.access);
    return call("/auth/v1/token?grant_type=refresh_token", { method: "POST", body: { refresh_token: mem.refresh } })
      .then(function (r) { return keep(r.data).access; });
  }

  window.API = {
    /* الزائر */
    insert: function (table, row) { return call("/rest/v1/" + table, { method: "POST", body: row, headers: { Prefer: "return=minimal" } }); },
    read: function (query) { return call("/rest/v1/" + query).then(function (r) { return r.data || []; }); },
    /* الدخول */
    login: function (email, password) {
      return call("/auth/v1/token?grant_type=password", { method: "POST", body: { email: email, password: password } }).then(function (r) { return keep(r.data); });
    },
    recover: function (email, back) { return call("/auth/v1/recover?redirect_to=" + encodeURIComponent(back), { method: "POST", body: { email: email } }); },
    adopt: function (p) { return keep({ access_token: p.get("access_token"), refresh_token: p.get("refresh_token"), expires_in: Number(p.get("expires_in")) }); },
    setPassword: function (pw) { return token().then(function (t) { return call("/auth/v1/user", { method: "PUT", body: { password: pw } }, t); }); },
    logout: function () {
      var done = function () { saveSession(null); };
      return token().then(function (t) { return call("/auth/v1/logout", { method: "POST" }, t); }).then(done, done);
    },
    isAdmin: function () { return token().then(function (t) { return call("/rest/v1/rpc/am_i_admin", { method: "POST", body: {} }, t); }).then(function (r) { return r.data === true; }); },
    /* المشرف */
    admin: function (path, opts) { return token().then(function (t) { return call("/rest/v1/" + path, opts, t); }); }
  };
})();
