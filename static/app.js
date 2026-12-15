/* مسارك ٢ — app */
(function () {
  "use strict";

  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const app = $("#app");
  const state = { token: localStorage.getItem("masarak_token") || "", user: null, route: "" };

  /* ---------------- helpers ---------------- */
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const num = (n) => (n == null ? "0" : String(n));
  const ar = (n) => String(n);

  async function api(path, opts = {}) {
    const headers = { "Content-Type": "application/json", ...(opts.headers || {}) };
    if (state.token) headers.Authorization = "Bearer " + state.token;
    const res = await fetch("/api" + path, { ...opts, headers });
    let body = null;
    try { body = await res.json(); } catch (e) { body = null; }
    if (!res.ok) {
      const err = new Error((body && (body.error || body.message)) || "حصلت مشكلة، جرّب تاني");
      err.status = res.status;
      err.body = body;
      throw err;
    }
    return body;
  }

  function toast(msg, ms = 2600) {
    const t = $("#toast");
    t.textContent = msg;
    t.hidden = false;
    clearTimeout(t._h);
    t._h = setTimeout(() => (t.hidden = true), ms);
  }

  function go(hash) {
    if (location.hash === hash) render();
    else location.hash = hash;
  }

  function setNav(name) {
    $$("[data-nav]").forEach((a) => a.classList.toggle("active", a.dataset.nav === name));
  }

  function reveal() {
    const els = $$(".reveal:not(.in)");
    if (!("IntersectionObserver" in window)) { els.forEach((e) => e.classList.add("in")); return; }
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); }
      });
    }, { rootMargin: "0px 0px -40px 0px", threshold: 0.05 });
    els.forEach((e) => { e.classList.add("pre"); io.observe(e); });
    setTimeout(() => $$(".reveal.pre").forEach((e) => e.classList.add("in")), 1400);
  }

  function countUp(el) {
    const target = Number(el.dataset.count || 0);
    if (!target) { el.textContent = "0"; return; }
    const dur = 900, t0 = performance.now();
    function step(t) {
      const p = Math.min(1, (t - t0) / dur);
      el.textContent = ar(Math.round(target * (1 - Math.pow(1 - p, 3))));
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  /* ---------------- auth ---------------- */
  const modal = $("#authModal");
  let authMode = "login";

  function openAuth(mode) {
    authMode = mode || "login";
    $("#authTitle").textContent = authMode === "login" ? "أهلاً بيك تاني" : "اعمل حسابك في دقيقة";
    $("#authSub").textContent = authMode === "login" ? "سجّل دخولك وكمّل من مكانك." : "اسم، إيميل، وباسورد — وخلاص.";
    $("#authSubmit").textContent = authMode === "login" ? "دخول" : "إنشاء الحساب";
    $$("#authSeg button").forEach((b) => b.classList.toggle("on", b.dataset.mode === authMode));
    $$("[data-only=register]", modal).forEach((el) => (el.style.display = authMode === "register" ? "block" : "none"));
    $("#authError").hidden = true;
    modal.hidden = false;
    setTimeout(() => { const i = $("input[name=" + (authMode === "register" ? "name" : "email") + "]", modal); i && i.focus(); }, 60);
  }
  function closeAuth() { modal.hidden = true; }

  $("#authClose").onclick = closeAuth;
  modal.addEventListener("click", (e) => { if (e.target === modal) closeAuth(); });
  $$("#authSeg button").forEach((b) => (b.onclick = () => openAuth(b.dataset.mode)));
  $("#loginBtn").onclick = () => openAuth("login");
  $("#registerBtn").onclick = () => openAuth("register");

  $("#authForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const f = e.target;
    const el = (n) => (f.elements && f.elements[n]) || f.querySelector('[name="' + n + '"]');
    const payload = { email: (el("email").value || "").trim(), password: el("password").value || "" };
    if (authMode === "register") payload.name = (el("name").value || "").trim();
    const btn = $("#authSubmit");
    btn.disabled = true;
    $("#authError").hidden = true;
    try {
      const out = await api(authMode === "login" ? "/login" : "/register", { method: "POST", body: JSON.stringify(payload) });
      state.token = out.token;
      localStorage.setItem("masarak_token", out.token);
      state.user = out.user;
      closeAuth();
      paintUser();
      toast(authMode === "login" ? "نوّرت يا " + (out.user.name || "") : "حسابك جاهز 🎉");
      render();
    } catch (err) {
      const box = $("#authError");
      box.textContent = err.message || "مش عارف أعمل دخول، جرّب تاني";
      box.hidden = false;
    } finally {
      btn.disabled = false;
    }
  });

  async function loadUser() {
    if (!state.token) { state.user = null; return; }
    try {
      const out = await api("/me");
      state.user = out.user || out;
    } catch (e) {
      if (e.status === 401) { state.token = ""; localStorage.removeItem("masarak_token"); state.user = null; }
    }
  }

  function paintUser() {
    const box = $("#topbarActions");
    if (state.user) {
      box.innerHTML = '<a class="user-chip" href="#/me"><span class="avatar">' + esc((state.user.name || "؟").trim().charAt(0)) +
        '</span><span>' + esc((state.user.name || "").split(" ")[0]) + '</span></a>' +
        '<button class="btn ghost sm" id="logoutBtn">خروج</button>';
      $("#logoutBtn").onclick = async () => {
        try { await api("/logout", { method: "POST" }); } catch (e) {}
        state.token = ""; state.user = null; localStorage.removeItem("masarak_token");
        paintUser(); render(); toast("خرجت، في رعاية الله");
      };
    } else {
      box.innerHTML = '<button class="btn ghost" id="loginBtn">دخول</button><button class="btn primary" id="registerBtn">حساب جديد</button>';
      $("#loginBtn").onclick = () => openAuth("login");
      $("#registerBtn").onclick = () => openAuth("register");
    }
  }

  /* ---------------- guide chat ---------------- */
  const guideState = { open: false, history: [], busy: false };

  function guideMarkup(idPrefix) {
    return '<div class="guide-head"><div class="avatar">م</div><div><h3>المرشد</h3><p>بيجاوبك من بيانات مسارك نفسها</p></div>' +
      '<button class="modal-close" data-close-sheet style="position:static;margin-inline-start:auto"' +
      (idPrefix === "sheet" ? "" : ' hidden') + '>×</button></div>' +
      '<div class="guide-log" id="' + idPrefix + '-log"></div>' +
      '<div class="chips-row" id="' + idPrefix + '-chips"></div>' +
      '<form class="guide-input" id="' + idPrefix + '-form"><input name="q" placeholder="اسألني: أبدأ منين؟ فين كورس مجاني لبايثون؟" autocomplete="off"><button type="submit" aria-label="إرسال"><svg viewBox="0 0 24 24"><path d="M3 20l18-8L3 4v6l12 2-12 2z"/></svg></button></form>';
  }

  function pushMsg(prefix, who, payload) {
    const log = $("#" + prefix + "-log");
    if (!log) return;
    const el = document.createElement("div");
    el.className = "msg " + (who === "me" ? "me" : "bot");
    if (who === "me") {
      el.textContent = payload;
    } else {
      el.innerHTML = esc(payload.reply || "");
      if (payload.cards && payload.cards.length) {
        const wrap = document.createElement("div");
        wrap.className = "msg-cards";
        wrap.innerHTML = payload.cards.map((c) =>
          '<a class="msg-card" href="' + esc(c.url || "#") + '"><div><div class="t">' + esc(c.title || "") +
          '</div><div class="s">' + esc(c.sub || "") + '</div></div><span class="tag">' + esc(c.tag || "") + '</span></a>'
        ).join("");
        el.appendChild(wrap);
      }
      if (payload.chips && payload.chips.length) renderChips(prefix, payload.chips);
    }
    log.appendChild(el);
    log.scrollTop = log.scrollHeight;
  }

  function renderChips(prefix, chips) {
    const row = $("#" + prefix + "-chips");
    if (!row) return;
    row.innerHTML = chips.slice(0, 6).map((c) => '<button type="button">' + esc(c) + "</button>").join("");
    $$("button", row).forEach((b) => (b.onclick = () => askGuide(prefix, b.textContent)));
  }

  function typing(prefix, on) {
    const log = $("#" + prefix + "-log");
    if (!log) return;
    let el = log.querySelector(".typing-msg");
    if (on && !el) {
      el = document.createElement("div");
      el.className = "msg bot typing-msg";
      el.innerHTML = '<span class="typing"><i></i><i></i><i></i></span>';
      log.appendChild(el);
      log.scrollTop = log.scrollHeight;
    } else if (!on && el) el.remove();
  }

  async function askGuide(prefix, text) {
    text = (text || "").trim();
    if (!text || guideState.busy) return;
    guideState.busy = true;
    pushMsg(prefix, "me", text);
    $("#" + prefix + "-chips").innerHTML = "";
    typing(prefix, true);
    try {
      const out = await api("/v2/guide", { method: "POST", body: JSON.stringify({ message: text }) });
      typing(prefix, false);
      pushMsg(prefix, "bot", out);
    } catch (e) {
      typing(prefix, false);
      pushMsg(prefix, "bot", { reply: e.message || "حصلت مشكلة، جرّب تاني." });
    } finally {
      guideState.busy = false;
    }
  }

  function bindGuide(prefix) {
    const form = $("#" + prefix + "-form");
    if (!form) return;
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const v = form.q.value;
      form.q.value = "";
      askGuide(prefix, v);
    });
    const log = $("#" + prefix + "-log");
    if (!log.dataset.seeded) {
      log.dataset.seeded = "1";
      pushMsg(prefix, "bot", {
        reply: "أهلاً! أنا المرشد بتاع مسارك 👋\nمحتار تبدأ منين؟ عايز تعرف أنسب تراك ليك؟ أو فين كورس مجاني لمهارة معينة؟ اسألني.",
        chips: ["أبدأ منين؟", "إيه أنسب تراك ليا؟", "فين كورس مجاني؟", "إيه الفجوة عندي؟"],
      });
    }
  }

  /* floating sheet */
  const sheet = document.createElement("div");
  sheet.className = "sheet";
  sheet.innerHTML = guideMarkup("sheet");
  const backdrop = document.createElement("div");
  backdrop.className = "sheet-backdrop";
  document.body.appendChild(backdrop);
  document.body.appendChild(sheet);

  function openSheet() {
    sheet.classList.add("open"); backdrop.classList.add("on");
    bindGuide("sheet");
    setTimeout(() => sheet.querySelector("input[name=q]").focus(), 350);
  }
  function closeSheet() { sheet.classList.remove("open"); backdrop.classList.remove("on"); }
  backdrop.onclick = closeSheet;
  $("#guideFab").onclick = openSheet;
  sheet.addEventListener("click", (e) => { if (e.target.closest("[data-close-sheet]")) closeSheet(); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") { closeSheet(); closeAuth(); } });

  /* ---------------- views ---------------- */
  async function viewHome() {
    setNav("home");
    app.innerHTML = '<section class="hero"><div><span class="eyebrow">من موادك… لشغلانة</span>' +
      '<h1>من موادك الدراسية<br><span class="grad">لشغلانة بتعرف تعملها</span></h1>' +
      '<p class="lede">مسارك بيحوّل موادك لمهارات، ويوريك الفجوة بينك وبين كل تخصص، ويديك خطة تعلّم مجانية بلينكات جاهزة — ومعاك مرشد يجاوبك جوّه الموقع.</p>' +
      '<div class="hero-cta"><button class="btn primary" id="ctaStart">ابدأ دلوقتي</button>' +
      '<button class="btn ghost" id="ctaGuide">اسأل المرشد</button></div>' +
      '<div id="dashStrip"></div>' +
      '<div class="hero-stats" id="heroStats">' +
      '<div class="stat"><b id="stTracks">53</b><span>تخصص</span></div>' +
      '<div class="stat"><b id="stSkills">154</b><span>مهارة</span></div>' +
      '<div class="stat"><b id="stFaculty">261</b><span>مادة كليّة</span></div>' +
      '<div class="stat"><b id="stJobs">0</b><span>وظيفة متاحة</span></div></div></div>' +
      '<div class="hero-art"><div class="orbit-card oc1"><h4>الفجوة بتاعتك</h4><p>ناقصك ٤ مهارات لـ«محلل بيانات»</p>' +
      '<div class="bar"><i style="width:64%"></i></div></div>' +
      '<div class="orbit-card oc2"><h4>المرشد</h4><p>«أبدأ منين؟» → خطة ٤ خطوات على مقاسك</p>' +
      '<div class="bar"><i style="width:82%"></i></div></div>' +
      '<div class="orbit-card oc3"><h4>وظائف اليوم</h4><p>وظائف مصر والعالم بنسبة تطابق</p>' +
      '<div class="bar"><i style="width:47%"></i></div></div></div></section>' +

      '<section class="section"><div class="section-head"><div><h2>مسارك بيمشي في ٤ خطوات</h2>' +
      '<p>مش محاضرات نظرية — كل خطوة بتطلع نتيجة تقدر تشوفها.</p></div></div>' +
      '<div class="steps reveal">' +
      '<div class="step"><b class="num">01</b><h4>ضيف موادك</h4><p>اكتب موادك الدراسية أو اختار مواد كليتك، والموقع يستخرج منها مهاراتك لوحده.</p></div>' +
      '<div class="step"><b class="num">02</b><h4>شوف التخصصات</h4><p>٥٣ تخصص مرتبين بالأنسب لمهاراتك، وكل تخصص بمهاراته الحقيقية.</p></div>' +
      '<div class="step"><b class="num">03</b><h4>اعرف الفجوة</h4><p>إيه اللي ناقصك بالظبط لكل تخصص، مرتب بالأهمية مش بالترتيب الأبجدي.</p></div>' +
      '<div class="step"><b class="num">04</b><h4>امشي على الخطة</h4><p>كل مهارة بلينك كورس مجاني جاهز، ووظائف اليوم اللي تناسبك.</p></div></div></section>' +

      '<section class="section"><div class="section-head"><div><h2>تخصصات مختارة</h2><p>من ٥٣ تخصص في ١٥ مجال.</p></div>' +
      '<a class="btn ghost sm" href="#/explore">شوف الكل</a></div><div class="grid" id="homeTracks">' +
      '<div class="skeleton"></div><div class="skeleton"></div><div class="skeleton"></div></div></section>' +

      '<section class="section"><div class="section-head"><div><h2>المرشد معاك في كل خطوة</h2>' +
      '<p>مش بوت ردود جاهزة — بيقرأ التخصصات والمهارات والكورسات والوظائف اللي في الموقع ويرد منها.</p></div></div>' +
      '<div class="guide-wrap" id="homeGuide">' + guideMarkup("home") + '</div></section>';

    bindGuide("home");
    $("#ctaGuide").onclick = () => go("#/guide");
    $("#ctaStart").onclick = () => (state.user ? go("#/explore") : openAuth("register"));

    try {
      const out = await api("/v2/home");
      if (state.user) {
        try {
          const [sk, mt, pf] = await Promise.all([api("/skills"), api("/matches"), api("/profile")]);
          const best = (mt.matches || [])[0];
          const strip = $("#dashStrip");
          if (strip) strip.innerHTML = '<div class="steps reveal" style="grid-template-columns:repeat(4,1fr);margin-bottom:22px">' +
            '<div class="step"><b class="num">' + ((sk.skills || []).length) + '</b><h4>مهارة عندك</h4></div>' +
            '<div class="step"><b class="num">' + (best ? Math.round(best.match_pct) + "%" : "-") + '</b><h4>أعلى تطابق</h4></div>' +
            '<div class="step"><b class="num" style="font-size:15px">' + esc(best ? (best.title_ar || best.title) : "-") + '</b><h4>أقرب تخصص</h4></div>' +
            '<div class="step"><b class="num" style="font-size:15px">' + esc((pf.profile && pf.profile.target_job_title_ar) || "-") + '</b><h4>هدفك</h4></div></div>';
          reveal();
        } catch (e) {}
      }
      const s = out.stats || {};
      const put = (id, v) => { const el = $("#" + id); if (el && v != null) el.textContent = ar(v); };
      put("stTracks", s.tracks); put("stSkills", s.skills); put("stFaculty", s.faculty_courses); put("stJobs", s.jobs);
      $("#homeTracks").innerHTML = (out.tracks || []).slice(0, 6).map((t) =>
        '<a class="card reveal" href="#/track/' + t.id + '"><div class="cat">' + esc(t.category_label) + "</div>" +
        "<h3>" + esc(t.title_ar || t.title) + "</h3>" +
        '<div class="meta"><span class="chip cyan">' + t.n_skills + " مهارة</span>" +
        (t.top_skills || []).slice(0, 3).map((s) => '<span class="chip">' + esc(s) + "</span>").join("") + "</div>" +
        '<span class="card-cta">افتح التخصص <svg viewBox="0 0 24 24"><path d="M8 5l8 7-8 7z"/></svg></span></a>'
      ).join("");
      reveal();
    } catch (e) { /* keep skeletons silent */ }
  }

  async function viewExplore() {
    setNav("jobs");
    app.innerHTML = '<section class="section"><div class="section-head"><div><h2>التخصصات</h2>' +
      '<p>اختار المجال، وافتح التخصص تشوف مهاراته وخريطة التعلّم المجانية.</p></div></div>' +
      '<div class="filters" id="catFilters"></div><div class="grid" id="tracks">' +
      '<div class="skeleton"></div><div class="skeleton"></div><div class="skeleton"></div></div></section>';
    try {
      const out = await api("/v2/explore");
      const cats = [{ key: "", label: "الكل", count: out.tracks.length }].concat(out.categories || []);
      const f = $("#catFilters");
      f.innerHTML = cats.map((c) => '<button data-cat="' + esc(c.key) + '"' + (c.key === "" ? ' class="on"' : "") + ">" +
        esc(c.label) + " <span style=\"opacity:.6\">" + c.count + "</span></button>").join("");
      const paint = (cat) => {
        const list = cat ? out.tracks.filter((t) => t.category === cat) : out.tracks;
        $("#tracks").innerHTML = list.map((t) =>
          '<a class="card reveal" href="#/track/' + t.id + '"><div class="cat">' + esc(t.category_label) + "</div>" +
          "<h3>" + esc(t.title_ar || t.title) + "</h3>" +
          '<div class="meta"><span class="chip cyan">' + t.n_skills + " مهارة</span>" +
          (t.top_skills || []).slice(0, 3).map((s) => '<span class="chip">' + esc(s) + "</span>").join("") + "</div>" +
          '<span class="card-cta">افتح <svg viewBox="0 0 24 24"><path d="M8 5l8 7-8 7z"/></svg></span></a>').join("");
        reveal();
      };
      $$("#catFilters button").forEach((b) => (b.onclick = () => {
        $$("#catFilters button").forEach((x) => x.classList.remove("on"));
        b.classList.add("on");
        paint(b.dataset.cat);
      }));
      paint("");
    } catch (e) {
      $("#tracks").innerHTML = '<p class="muted">مش قادر أجيب التخصصات دلوقتي: ' + esc(e.message) + "</p>";
    }
  }

  function trackBlurb(t) {
    const job = t.job || {};
    const skills = [];
    (t.stages || []).forEach((st) => st.skills.forEach((s) => skills.push(s.skill_ar || s.skill)));
    const top = skills.slice(0, 4).join("، ");
    const cat = job.category_label || "";
    return "تخصص في مجال " + cat + (top ? "، وأهم مهاراته: " + top : "") +
      ". الخريطة تحت مقسومة ٣ مراحل — ابدأ بالأساسيات وامشي بالترتيب، وكل مهارة معاها كورسها المجاني.";
  }

  async function viewTrack(id) {
    setNav("jobs");
    app.innerHTML = '<div class="track-hero reveal" id="trackHero"><div class="skeleton" style="height:120px"></div></div><div id="stages"></div>';
    try {
      const t = await api("/v2/track/" + id);
      const job = t.job || {};
      $("#trackHero").innerHTML = '<span class="eyebrow">' + esc(job.category_label || "") + "</span>" +
        "<h1>" + esc(job.title_ar || job.title) + "</h1>" +
        (job.title_ar && job.title !== job.title_ar ? '<p class="muted" style="font-family:var(--num);margin-top:4px">' + esc(job.title) + "</p>" : "") +
        '<p class="desc">' + esc(trackBlurb(t)) + "</p>" +
        '<div class="meta"><span class="chip cyan">' + t.total_skills + " مهارة</span>" +
        (state.user ? '<span class="chip gold">عندك ' + t.have_count + "</span>" : "") +
        '<button class="btn violet sm" id="addSkillBtn">ضيف مهارة لمهاراتي</button></div>';
      $("#addSkillBtn").onclick = () => (state.user ? go("#/me") : openAuth("register"));

      const stages = (t.stages || []).map((st) =>
        '<div class="stage reveal"><div class="stage-head"><span class="dot"></span><b>' + esc(st.label) + "</b>" +
        '<span class="chip" style="margin-inline-start:auto">' + st.skills.length + " مهارة</span></div>" +
        st.skills.map((s) => '<div class="skill-row' + (s.have ? " have" : "") + '">' +
          '<div><div class="nm">' + esc(s.skill_ar || s.skill) + (s.skill_ar && s.skill !== s.skill_ar ? ' <span class="ar">' + esc(s.skill) + "</span>" : "") + "</div></div>" +
          (s.have ? '<span class="badge-have">عندك ✓</span>' : "") +
          '<div class="links">' + (s.resources || []).map((r) =>
            '<a class="res" target="_blank" rel="noopener" href="' + esc(r.url) + '">▶ ' + esc(r.title) + "</a>").join("") +
          ((s.resources || []).length ? "" : '<span class="chip">مفيش مصدر مسجّل</span>') + "</div></div>").join("") +
        "</div>").join("");
      $("#stages").innerHTML = stages || '<p class="muted">مفيش مهارات مسجّلة للتخصص ده.</p>';
      reveal();
    } catch (e) {
      $("#trackHero").innerHTML = '<p class="muted">' + esc(e.message) + "</p>";
    }
  }

  async function viewJobs() {
    setNav("feed");
    app.innerHTML = '<section class="section"><div class="section-head"><div><h2>وظائف اليوم</h2>' +
      '<p>بتتحدّث كل يوم من مصادر مختلفة. نسبة التطابق محسوبة على مهاراتك.</p></div></div>' +
      '<div class="filters" id="jobFilters"><button data-c="" class="on">الكل</button><button data-c="eg">مصر</button><button data-c="world">العالم</button></div>' +
      '<div id="jobsList"><div class="skeleton" style="height:90px;margin-bottom:10px"></div><div class="skeleton" style="height:90px"></div></div></section>';
    const paint = async (country) => {
      const box = $("#jobsList");
      box.innerHTML = '<div class="skeleton" style="height:90px"></div>';
      try {
        const out = await api("/v2/jobs?limit=30" + (country ? "&country=" + country : ""));
        if (!out.jobs.length) { box.innerHTML = '<p class="muted">مفيش وظائف متاحة دلوقتي — بتتحدّث كل يوم.</p>'; return; }
        box.innerHTML = out.jobs.map((j) =>
          '<div class="job reveal"><div class="job-main"><h4>' + esc(j.title) + "</h4>" +
          '<div class="sub"><span>' + esc(j.company || "") + "</span>" +
          (j.location ? "<span>· " + esc(j.location) + "</span>" : "") +
          (j.remote ? '<span class="chip cyan">عن بُعد</span>' : "") +
          '<span class="chip">' + esc(j.field_label || "") + "</span></div></div>" +
          '<div class="match"><b>' + (j.match_pct || 0) + "%</b><span>تطابق</span><div class=\"bar\"><i style=\"width:" + (j.match_pct || 0) + '%"></i></div></div>' +
          (j.apply_url ? '<a class="btn ghost sm" target="_blank" rel="noopener" href="' + esc(j.apply_url) + '">قدّم</a>' : "") + "</div>").join("");
        reveal();
      } catch (e) {
        box.innerHTML = '<p class="muted">' + esc(e.message) + "</p>";
      }
    };
    $$("#jobFilters button").forEach((b) => (b.onclick = () => {
      $$("#jobFilters button").forEach((x) => x.classList.remove("on"));
      b.classList.add("on");
      paint(b.dataset.c);
    }));
    paint("");
  }

  async function viewCourses() {
    setNav("courses");
    app.innerHTML = '<section class="section"><div class="section-head"><div><h2>الكورسات</h2>' +
      '<p>المجاني لوحده والمدفوع لوحده — مفيش خلط.</p></div></div>' +
      '<div class="filters" id="courseFilters"><button data-p="free" class="on">مجاني</button><button data-p="paid">مدفوع</button></div>' +
      '<form id="courseSearch" style="margin-bottom:20px;display:flex;gap:10px"><input name="q" placeholder="دوّر على كورس… (مثال: بايثون)" style="flex:1;background:rgba(255,255,255,.05);border:1px solid var(--line);border-radius:14px;padding:12px 16px;color:var(--ink);font-family:inherit;outline:none">' +
      '<button class="btn primary sm" type="submit">بحث</button></form>' +
      '<div class="grid" id="coursesList"><div class="skeleton"></div><div class="skeleton"></div><div class="skeleton"></div></div></section>';
    let pricing = "free";
    const paint = async (q) => {
      const box = $("#coursesList");
      box.innerHTML = '<div class="skeleton"></div><div class="skeleton"></div>';
      try {
        const out = await api("/v2/courses?pricing=" + pricing + "&limit=30" + (q ? "&q=" + encodeURIComponent(q) : ""));
        if (!out.courses.length) { box.innerHTML = '<p class="muted">مفيش نتايج للبحث ده.</p>'; return; }
        box.innerHTML = out.courses.map((c) =>
          '<a class="card course reveal" target="_blank" rel="noopener" href="' + esc(c.url) + '">' +
          '<div class="prov">' + esc(c.provider) + "</div><h3>" + esc(c.title) + "</h3>" +
          '<p class="desc">' + esc(c.summary || "") + "</p>" +
          '<div class="meta">' + (c.level ? '<span class="chip">' + esc(c.level) + "</span>" : "") +
          (c.duration_min ? '<span class="chip">' + Math.round(c.duration_min / 60) + " ساعة</span>" : "") +
          '<span class="chip ' + (c.pricing === "free" ? "cyan" : "gold") + '">' + (c.pricing === "free" ? "مجاني" : "مدفوع") + "</span>" +
          "</div></a>").join("");
        reveal();
      } catch (e) { box.innerHTML = '<p class="muted">' + esc(e.message) + "</p>"; }
    };
    $$("#courseFilters button").forEach((b) => (b.onclick = () => {
      $$("#courseFilters button").forEach((x) => x.classList.remove("on"));
      b.classList.add("on"); pricing = b.dataset.p; paint($("#courseSearch").q.value);
    }));
    $("#courseSearch").addEventListener("submit", (e) => { e.preventDefault(); paint(e.target.q.value.trim()); });
    paint("");
  }


  async function viewMySkills() {
    setNav("courses");
    if (!state.user) {
      app.innerHTML = '<section class="section" style="text-align:center;max-width:520px;margin:0 auto">' +
        '<h2>مهاراتي</h2><p class="muted" style="margin:12px 0 24px">سجّل دخول عشان تضيف موادك ومواد كليتك، والموقع يستخرج مهاراتك ويحسب الفجوة.</p>' +
        '<button class="btn primary" id="meLogin">دخول</button> <button class="btn ghost" id="meRegister">حساب جديد</button></section>';
      $("#meLogin").onclick = () => openAuth("login");
      $("#meRegister").onclick = () => openAuth("register");
      return;
    }
    app.innerHTML = '<section class="section"><div class="section-head"><div><h2>مهاراتي</h2>' +
      '<p>مواد كليتك أو كورساتك أو مهاراتك — وكلها بتتحول لمهارات في ملفك.</p></div></div>' +
      '<div class="filters" id="myTabs"><button class="on" data-t="faculty">مواد كليتي</button>' +
      '<button data-t="add">ضيف مادة/كورس</button><button data-t="skill">ضيف مهارة</button></div>' +
      '<div id="myBody"></div>' +
      '<div class="section" style="padding-top:34px"><div class="section-head"><div><h3 style="font-size:20px">اللي عندك دلوقتي</h3></div></div><div id="myCourses"></div></div>' +
      '</section>';
    const body = $("#myBody");
    const loadMine = async () => {
      try {
        const out = await api("/courses");
        const list = out.courses || [];
        $("#myCourses").innerHTML = list.length
          ? list.map((c) => '<div class="job"><div class="job-main"><h4>' + esc(c.title) + "</h4>" +
              '<div class="sub">' + (c.skills || []).map((k) => '<span class="chip">' + esc(k.name) + "</span>").join("") + "</div></div></div>").join("")
          : '<p class="muted">لسه مضفتش حاجة.</p>';
      } catch (e) {}
    };
    const paintFaculty = async () => {
      body.innerHTML = '<div class="skeleton" style="height:120px"></div>';
      try {
        const out = await api("/catalog");
        const deps = out.departments || [];
        const all = out.catalog || [];
        body.innerHTML = '<div class="filters" id="depFilters">' + deps.map((d, i) =>
          '<button data-d="' + esc(d.key) + '"' + (i === 0 ? ' class="on"' : "") + ">" + esc(d.label) + "</button>").join("") +
          '</div><div class="filters" id="yearFilters">' + [1,2,3,4,5].map((y) =>
          '<button data-y="' + y + '"' + (y === 1 ? ' class="on"' : "") + ">سنة " + y + "</button>").join("") +
          '</div><div class="grid" id="catGrid"></div>';
        let dep = deps[0] ? deps[0].key : "", year = 1;
        const paint = () => {
          const rows = all.filter((c) => c.department === dep && String(c.level) === String(year));
          $("#catGrid").innerHTML = rows.length ? rows.map((c) =>
            '<div class="card"><div class="cat">' + esc(c.title_en || "") + "</div><h3>" + esc(c.title) + "</h3>" +
            '<div class="meta">' + (c.skills || []).slice(0, 3).map((k) => '<span class="chip">' + esc(k) + "</span>").join("") + "</div>" +
            '<button class="btn ghost sm" data-add="' + c.id + '" style="margin-top:10px">ضيفها</button></div>').join("")
            : '<p class="muted">مفيش مواد للسنة دي في القسم ده.</p>';
          $$("#catGrid [data-add]").forEach((b) => (b.onclick = async () => {
            if (b.disabled) return;
            const label = b.textContent;
            b.disabled = true;
            b.textContent = "بيتضاف…";
            b.classList.add("busy");
            try {
              const r = await api("/courses/from-catalog", { method: "POST", body: JSON.stringify({ catalog_id: Number(b.dataset.add) }) });
              toast("اتضافت — " + ((r.skills || []).length) + " مهارة");
              b.textContent = "اتضافت ✓";
              loadMine();
            } catch (e) {
              toast(e.message);
              b.textContent = label;
            } finally {
              b.disabled = false;
              b.classList.remove("busy");
              setTimeout(() => { if (b.textContent === "اتضافت ✓") b.textContent = label; }, 2500);
            }
          }));
        };
        $$("#depFilters button").forEach((b) => (b.onclick = () => {
          $$("#depFilters button").forEach((x) => x.classList.remove("on")); b.classList.add("on"); dep = b.dataset.d; paint();
        }));
        $$("#yearFilters button").forEach((b) => (b.onclick = () => {
          $$("#yearFilters button").forEach((x) => x.classList.remove("on")); b.classList.add("on"); year = Number(b.dataset.y); paint();
        }));
        paint();
      } catch (e) { body.innerHTML = '<p class="muted">' + esc(e.message) + "</p>"; }
    };
    const paintAdd = () => {
      body.innerHTML = '<div class="card" style="max-width:560px"><h3>ضيف مادة أو كورس</h3>' +
        '<p class="desc">اكتب الاسم والوصف، والموقع يستخرج المهارات لوحده.</p>' +
        '<form id="addCourse" style="margin-top:10px"><label class="field"><span>اسم المادة</span><input name="title" required placeholder="مثال: قواعد البيانات"></label>' +
        '<label class="field"><span>وصف قصير (اختياري)</span><textarea name="description" placeholder="SQL, ERD, normalization…"></textarea></label>' +
        '<button class="btn primary wide" type="submit">أضف</button></form></div>';
      $("#addCourse").addEventListener("submit", async (e) => {
        e.preventDefault();
        const f = e.target;
        try {
          const out = await api("/courses", { method: "POST", body: JSON.stringify({ title: f.title.value.trim(), description: f.description.value.trim() }) });
          toast((out.extracted_skills || []).length ? "اتضافت — " + out.extracted_skills.length + " مهارة" : "اتضافت");
          f.reset(); loadMine();
        } catch (err) { toast(err.message); }
      });
    };
    const paintSkill = () => {
      body.innerHTML = '<div class="card" style="max-width:560px"><h3>ضيف مهارة</h3>' +
        '<label class="field"><span>دوّر على مهارة</span><input id="skillSearch" placeholder="Python, SQL, تحليل بيانات…" autocomplete="off"></label>' +
        '<div id="skillResults" style="display:flex;flex-direction:column;gap:8px"></div></div>';
      let tmr;
      $("#skillSearch").addEventListener("input", (e) => {
        clearTimeout(tmr);
        const q = e.target.value.trim();
        if (q.length < 2) { $("#skillResults").innerHTML = ""; return; }
        tmr = setTimeout(async () => {
          try {
            const out = await api("/skills/search?q=" + encodeURIComponent(q));
            const items = (out.skills || []).slice(0, 8);
            $("#skillResults").innerHTML = items.map((k) =>
              '<button class="btn ghost sm" data-id="' + k.id + '" style="justify-content:space-between">' +
              '<span>' + esc(k.name_ar || k.name) + ' <span class="muted tiny">' + esc(k.name) + "</span></span><span>+</span></button>").join("") ||
              '<p class="muted tiny">مفيش نتايج</p>';
            $$("#skillResults button").forEach((b) => (b.onclick = async () => {
              try { await api("/skills/add", { method: "POST", body: JSON.stringify({ skill_id: Number(b.dataset.id) }) }); toast("اتضافت ✓"); loadMine(); }
              catch (err) { toast(err.message); }
            }));
          } catch (err) {}
        }, 220);
      });
    };
    $$("#myTabs button").forEach((b) => (b.onclick = () => {
      $$("#myTabs button").forEach((x) => x.classList.remove("on"));
      b.classList.add("on");
      if (b.dataset.t === "faculty") paintFaculty();
      else if (b.dataset.t === "add") paintAdd();
      else paintSkill();
    }));
    paintFaculty();
    loadMine();
  }

  async function viewProfile() {
    setNav("profile");
    if (!state.user) {
      app.innerHTML = '<section class="section" style="text-align:center;max-width:520px;margin:0 auto">' +
        '<h2>ملفي</h2><p class="muted" style="margin:12px 0 24px">سجّل دخول تعدّل بياناتك وهدفك.</p>' +
        '<button class="btn primary" id="meLogin">دخول</button></section>';
      $("#meLogin").onclick = () => openAuth("login");
      return;
    }
    app.innerHTML = '<section class="section"><div class="section-head"><div><h2>ملفي</h2><p>بياناتك وهدفك — بنحسب عليها الأنسب ليك.</p></div></div>' +
      '<div class="card" style="max-width:620px"><form id="profForm">' +
      '<label class="field"><span>الاسم</span><input value="' + esc(state.user.name || "") + '" disabled></label>' +
      '<label class="field"><span>الجامعة</span><input name="university" placeholder="جامعة بورسعيد"></label>' +
      '<label class="field"><span>التخصص</span><input name="major" placeholder="نظم معلومات"></label>' +
      '<label class="field"><span>السنة الدراسية</span><input name="study_year" placeholder="الثالثة"></label>' +
      '<label class="field"><span>هدفك (التخصص المستهدف)</span><select name="target_job_id" id="targetSel"><option value="">اختار مسار…</option></select></label>' +
      '<button class="btn primary wide" type="submit">حفظ</button></form></div>' +
      '<div class="section" style="padding-top:30px"><div class="section-head"><div><h3 style="font-size:20px">أقرب التخصصات ليك</h3></div></div><div class="grid" id="myMatches"></div></div></section>';
    try {
      const [prof, tracks] = await Promise.all([api("/profile"), api("/v2/explore")]);
      const p = prof.profile || {};
      const f = $("#profForm");
      f.university.value = p.university || "";
      f.major.value = p.major || "";
      f.study_year.value = p.study_year || "";
      $("#targetSel").innerHTML = '<option value="">اختار مسار…</option>' + tracks.tracks.map((t) =>
        '<option value="' + t.id + '"' + (String(p.target_job_id) === String(t.id) ? " selected" : "") + ">" + esc(t.title_ar || t.title) + "</option>").join("");
    } catch (e) {}
    $("#profForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = e.target;
      try {
        await api("/profile", { method: "PUT", body: JSON.stringify({
          university: f.university.value.trim(), major: f.major.value.trim(),
          study_year: f.study_year.value.trim(),
          target_job_id: f.target_job_id.value ? Number(f.target_job_id.value) : null,
        }) });
        toast("اتحفظ ✓");
      } catch (err) { toast(err.message); }
    });
    try {
      const out = await api("/matches");
      const top = (out.matches || []).slice(0, 6);
      $("#myMatches").innerHTML = top.length ? top.map((m) =>
        '<a class="card" href="#/track/' + m.job_id + '"><div class="cat">' + esc(m.category || "") + "</div>" +
        "<h3>" + esc(m.title_ar || m.title) + "</h3>" +
        '<div class="meta"><span class="chip cyan">' + m.match_pct + "% تطابق</span></div></a>").join("")
        : '<p class="muted">ضيف موادك الأول من «مهاراتي».</p>';
    } catch (e) {}
  }

  async function viewMe() {
    setNav("me");
    if (!state.user) {
      app.innerHTML = '<section class="section" style="text-align:center;max-width:520px;margin:0 auto">' +
        '<h2>مهاراتي والفجوة</h2><p class="muted" style="margin:12px 0 24px">سجّل دخول عشان الموقع يحسب مهاراتك والفجوة بينك وبين كل تخصص.</p>' +
        '<button class="btn primary" id="meLogin">دخول</button> <button class="btn ghost" id="meRegister">حساب جديد</button></section>';
      $("#meLogin").onclick = () => openAuth("login");
      $("#meRegister").onclick = () => openAuth("register");
      return;
    }
    app.innerHTML = '<section class="section"><div class="section-head"><div><h2>مهاراتي</h2>' +
      '<p>ضيف موادك أو مهاراتك، والموقع يستخرج المهارات ويحسب الفجوة.</p></div></div>' +
      '<div style="display:grid;grid-template-columns:1fr 1fr;gap:16px" id="meGrid">' +
      '<div class="card"><h3>ضيف مادة أو كورس</h3><p class="desc">اكتب اسم المادة والوصف، والموقع يستخرج منها المهارات.</p>' +
      '<form id="addCourse" style="margin-top:10px"><label class="field"><span>اسم المادة</span><input name="title" required placeholder="مثال: قواعد البيانات"></label>' +
      '<label class="field"><span>وصف قصير (اختياري)</span><textarea name="description" placeholder="SQL, ERD, normalization…"></textarea></label>' +
      '<button class="btn primary wide" type="submit">أضف المادة</button></form></div>' +
      '<div class="card"><h3>ضيف مهارة مباشرة</h3><p class="desc">دوّر على المهارة واختارها من القائمة.</p>' +
      '<label class="field"><span>دوّر على مهارة</span><input id="skillSearch" placeholder="Python, SQL, تحليل بيانات…" autocomplete="off"></label>' +
      '<div id="skillResults" style="display:flex;flex-direction:column;gap:8px"></div></div></div>' +
      '<div class="section" style="padding-top:34px"><div class="section-head"><div><h3 style="font-size:20px">موادّي ومهاراتي</h3></div></div><div id="myCourses"></div></div>' +
      '<div class="section" style="padding-top:0"><div class="section-head"><div><h3 style="font-size:20px">أقرب التخصصات ليك</h3><p>محسوبة من مهاراتك الحالية.</p></div></div><div class="grid" id="myMatches"></div></div>';

    const loadMine = async () => {
      try {
        const out = await api("/courses");
        const list = out.courses || [];
        $("#myCourses").innerHTML = list.length
          ? list.map((c) => '<div class="job"><div class="job-main"><h4>' + esc(c.title) + "</h4>" +
              '<div class="sub">' + (c.skills || []).map((s) => '<span class="chip">' + esc(s.name) + "</span>").join("") + "</div></div></div>").join("")
          : '<p class="muted">لسه مضفتش حاجة — ابدأ بمادة من موادك.</p>';
      } catch (e) {}
      try {
        const out = await api("/matches");
        const top = (out.matches || []).slice(0, 6);
        $("#myMatches").innerHTML = top.map((m) =>
          '<a class="card" href="#/track/' + m.job_id + '"><div class="cat">' + esc(m.category || "") + "</div>" +
          "<h3>" + esc(m.title_ar || m.title) + "</h3>" +
          '<div class="meta"><span class="chip cyan">' + m.match_pct + "% تطابق</span></div></a>").join("") ||
          '<p class="muted">ضيف مهاراتك الأول.</p>';
      } catch (e) {}
    };

    $("#addCourse").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = e.target;
      try {
        const out = await api("/courses", { method: "POST", body: JSON.stringify({ title: f.title.value.trim(), description: f.description.value.trim() }) });
        const n = (out.extracted_skills || []).length;
        toast(n ? "تم — طلّعنا " + n + " مهارة من المادة" : "تمت الإضافة (مفيش مهارات اتعرفت)");
        f.reset(); loadMine();
      } catch (err) { toast(err.message); }
    });

    let tmr;
    $("#skillSearch").addEventListener("input", (e) => {
      clearTimeout(tmr);
      const q = e.target.value.trim();
      if (q.length < 2) { $("#skillResults").innerHTML = ""; return; }
      tmr = setTimeout(async () => {
        try {
          const out = await api("/skills/search?q=" + encodeURIComponent(q));
          const items = (out.skills || []).slice(0, 8);
          $("#skillResults").innerHTML = items.map((s) =>
            '<button class="btn ghost sm" data-id="' + s.id + '" style="justify-content:space-between">' +
            '<span>' + esc(s.name_ar || s.name) + ' <span class="muted tiny">' + esc(s.name) + "</span></span><span>+</span></button>").join("") ||
            '<p class="muted tiny">مفيش نتايج</p>';
          $$("#skillResults button").forEach((b) => (b.onclick = async () => {
            try { await api("/skills/add", { method: "POST", body: JSON.stringify({ skill_id: Number(b.dataset.id) }) }); toast("اتضافت ✓"); loadMine(); }
            catch (err) { toast(err.message); }
          }));
        } catch (err) {}
      }, 220);
    });

    loadMine();
  }

  function viewGuide() {
    setNav("guide");
    app.innerHTML = '<section class="section"><div class="section-head"><div><h2>المرشد</h2>' +
      '<p>اسألني أي حاجة عن الموقع: تبدأ منين، أنسب تراك، كورس مجاني، فجوتك، أو الوظائف.</p></div></div>' +
      '<div class="guide-wrap">' + guideMarkup("page") + "</div></section>";
    bindGuide("page");
  }


  /* ---------------- credits ---------------- */
  // Names come from one place. Fill the five student names here and they appear
  // in the footer and on the credits page.
  const CREDITS = {
    // The 15 names drop in here; the layout below handles them in columns.
    students: [],
    supervisor: "د. لمياء المنشاوي",
  };

  function renderCredits() {
    const box = $("#credits");
    if (!box) return;
    const names = CREDITS.students.filter(Boolean);
    box.innerHTML =
      '<div class="credits-head"><b>إعداد وتصميم:</b> <span>' + (names.length ? names.length + " طالب" : "") + "</span></div>" +
      (names.length
        ? '<ul class="credits-grid">' + names.map((n) => "<li>" + esc(n) + "</li>").join("") + "</ul>"
        : "") +
      '<div class="credits-sup"><b>تحت إشراف:</b> ' + esc(CREDITS.supervisor) + "</div>";
  }

  /* ---------------- theme ---------------- */
  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    const lbl = $("#themeLabel");
    if (lbl) lbl.textContent = theme === "light" ? "غامق" : "فاتح";
    const tb = $("#themeToggle");
    if (tb) tb.setAttribute("aria-label", theme === "light" ? "التبديل للوضع الغامق" : "التبديل للوضع الفاتح");
    const icon = $("#themeIcon");
    if (icon) {
      icon.innerHTML = theme === "light"
        ? '<path d="M12 4V2m0 20v-2m8-8h2M2 12h2m13.66-5.66 1.42-1.42M4.92 19.08l1.42-1.42m11.32 0 1.42 1.42M4.92 4.92l1.42 1.42" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="12" cy="12" r="4.2" fill="currentColor"/>'
        : '<path d="M12 3a9 9 0 1 0 9 9 7 7 0 0 1-9-9z"/>';
    }
  }
  function initTheme() {
    const saved = localStorage.getItem("masarak_theme");
    const prefers = window.matchMedia && window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark";
    const q = new URLSearchParams(location.search).get("theme");
    applyTheme(q === "light" || q === "dark" ? q : (saved || "dark"));
    const btn = $("#themeToggle");
    if (btn) btn.onclick = () => {
      const next = (document.documentElement.getAttribute("data-theme") === "light") ? "dark" : "light";
      applyTheme(next);
      localStorage.setItem("masarak_theme", next);
    };
  }

  /* ---------------- router ---------------- */
  async function render() {
    renderCredits();
    const hash = (location.hash || "#/").replace(/^#\/?/, "");
    const [seg, param] = hash.split("/");
    window.scrollTo({ top: 0, behavior: "instant" in document.documentElement.style ? "instant" : "auto" });
    app.innerHTML = "";
    try {
      if (!seg || seg === "dashboard") await viewHome();
      else if (seg === "explore" || seg === "jobs") await viewExplore();
      else if (seg === "track" && param) await viewTrack(param);
      else if (seg === "feed") await viewJobs();
      else if (seg === "courses" || seg === "me") await viewMySkills();
      else if (seg === "profile") await viewProfile();
      else if (seg === "guide") viewGuide();
      else await viewHome();
    } catch (e) {
      app.innerHTML = '<section class="section"><p class="muted">حصلت مشكلة: ' + esc(e.message) + "</p></section>";
    }
  }

  window.addEventListener("hashchange", render);
  window.addEventListener("scroll", () => {
    $("#topbar").classList.toggle("scrolled", window.scrollY > 12);
  }, { passive: true });

  (async function boot() {
    initTheme();
    await loadUser();
    paintUser();
    await render();
  })();
})();
