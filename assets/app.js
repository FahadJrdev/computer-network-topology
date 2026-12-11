/* ============================================================
   BAEC HQ computer network topology project — site behaviour
   Vanilla JS, no build step, no network dependencies.
   ============================================================ */
(function () {
  "use strict";

  var NS = "cnt.";
  var root = document.documentElement;

  var store = {
    get: function (k, d) { try { var v = localStorage.getItem(NS + k); return v === null ? d : v; } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem(NS + k, v); } catch (e) {} }
  };

  /* Fallback only — the inline script in each <head> applies these before the
     first paint. Repeating them here keeps the file self-contained. */
  var savedTheme = store.get("theme", null);
  if (savedTheme === "dark" || savedTheme === "light") root.setAttribute("data-theme", savedTheme);
  if (store.get("nav", "") === "collapsed") root.setAttribute("data-nav", "collapsed");

  /* ---------------------------------------------------------
     1. The one place the site structure is written down
     --------------------------------------------------------- */
  var NAV = [
    ["Orientation", [
      ["index.html", "00", "Start here"],
      ["report.html", "01", "The report and downloads"]
    ]],
    ["The network", [
      ["background.html", "02", "Network topology basics"],
      ["organisation.html", "03", "BAEC Head Quarter, as documented"]
    ]],
    ["Analysis", [
      ["analysis.html", "04", "Topology analysis"],
      ["addressing.html", "05", "IP addressing and subnetting"]
    ]],
    ["The improved design", [
      ["redesign.html", "06", "Improved design"],
      ["plan.html", "07", "Implementation plan"],
      ["lab.html", "08", "Lab and device configurations"]
    ]],
    ["Results", [
      ["evaluation.html", "09", "Failure evaluation"],
      ["conclusion.html", "10", "Conclusion and references"]
    ]],
    ["The viva", [
      ["qa.html", "11", "Q&A: defend the project"],
      ["cheatsheet.html", "12", "Cheat sheet"]
    ]]
  ];

  var FOLD_KEY = "folded";

  function loadFolded() {
    try { return JSON.parse(store.get(FOLD_KEY, "[]")); } catch (e) { return []; }
  }
  function saveFolded(list) { store.set(FOLD_KEY, JSON.stringify(list)); }

  function here() { return location.pathname.split("/").pop() || "index.html"; }

  function renderNav() {
    var mount = document.querySelector(".sidebar");
    if (!mount) return;
    var cur = here();
    var folded = loadFolded();

    var html =
      '<a class="brand" href="index.html">' +
        '<span class="brand-sub">Computer network course project</span>' +
        '<span class="brand-name">The network topology of a real office building: BAEC Head Quarter, Dhaka</span>' +
      "</a>";

    NAV.forEach(function (group) {
      var title = group[0];
      var hasCurrent = group[1].some(function (i) { return i[0] === cur; });
      var isFolded = !hasCurrent && folded.indexOf(title) !== -1;
      html += '<div class="navgroup' + (isFolded ? " is-folded" : "") +
              '" data-group="' + title.replace(/"/g, "&quot;") + '">' +
              '<button class="navlabel" type="button" aria-expanded="' + (!isFolded) + '">' +
                "<span>" + title + "</span><span class=\"fold\" aria-hidden=\"true\">&#9662;</span>" +
              "</button>";
      group[1].forEach(function (item) {
        html += '<a class="navlink" href="' + item[0] + '"' +
                (item[0] === cur ? ' aria-current="page"' : "") + ">" +
                '<span class="n">' + item[1] + "</span><span>" + item[2] + "</span></a>";
      });
      html += "</div>";
    });

    html += '<div class="sidebar-foot">' +
              '<button class="btn" type="button" data-theme-toggle></button>' +
              '<button class="btn" type="button" data-nav-collapse ' +
                'title="Hide the menu (press [ )">&#8676; Hide menu</button>' +
            "</div>";
    mount.innerHTML = html;
  }

  /* the floating button that brings the rail back once it is hidden */
  function renderNavShow() {
    if (document.querySelector(".navshow")) return;
    var b = document.createElement("button");
    b.className = "btn navshow";
    b.type = "button";
    b.setAttribute("data-nav-expand", "");
    b.setAttribute("title", "Show the menu (press [ )");
    b.setAttribute("aria-label", "Show navigation");
    b.innerHTML = "&#9776; Menu";
    document.body.appendChild(b);
  }

  function setRail(collapsed) {
    if (collapsed) root.setAttribute("data-nav", "collapsed");
    else root.removeAttribute("data-nav");
    store.set("nav", collapsed ? "collapsed" : "open");
  }

  function renderPageNav() {
    var mount = document.querySelector("[data-pagenav]");
    if (!mount) return;
    var flat = [];
    NAV.forEach(function (g) { g[1].forEach(function (i) { flat.push(i); }); });
    var cur = here();
    var idx = -1;
    for (var i = 0; i < flat.length; i++) if (flat[i][0] === cur) { idx = i; break; }
    if (idx < 0) return;
    var html = "";
    if (idx > 0) {
      html += '<a href="' + flat[idx - 1][0] + '"><span class="dir">← Previous</span>' +
              '<span class="ttl">' + flat[idx - 1][2] + "</span></a>";
    } else { html += "<span></span>"; }
    if (idx < flat.length - 1) {
      html += '<a class="next" href="' + flat[idx + 1][0] + '"><span class="dir">Next →</span>' +
              '<span class="ttl">' + flat[idx + 1][2] + "</span></a>";
    }
    mount.className = "pagenav";
    mount.innerHTML = html;
  }

  /* ---------------------------------------------------------
     2. Theme, drawer, folding — one delegated listener
     --------------------------------------------------------- */
  function currentTheme() {
    return root.getAttribute("data-theme") ||
      (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  }

  function paintThemeButtons() {
    var t = currentTheme();
    Array.prototype.forEach.call(document.querySelectorAll("[data-theme-toggle]"), function (b) {
      b.textContent = t === "dark" ? "☀ Light" : "☾ Dark";
      b.setAttribute("aria-label", "Switch to " + (t === "dark" ? "light" : "dark") + " theme");
    });
  }

  function closeDrawer() {
    var side = document.querySelector(".sidebar");
    if (side) side.classList.remove("open");
    var btn = document.querySelector("[data-menu]");
    if (btn) btn.setAttribute("aria-expanded", "false");
    var scrim = document.querySelector(".scrim");
    if (scrim) scrim.remove();
  }

  document.addEventListener("click", function (ev) {
    if (ev.target.closest("[data-theme-toggle]")) {
      var next = currentTheme() === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", next);
      store.set("theme", next);
      paintThemeButtons();
      document.dispatchEvent(new CustomEvent("themechange"));
      return;
    }

    var m = ev.target.closest("[data-menu]");
    if (m) {
      var side = document.querySelector(".sidebar");
      if (!side) return;
      if (side.classList.contains("open")) { closeDrawer(); return; }
      side.classList.add("open");
      m.setAttribute("aria-expanded", "true");
      var scrim = document.createElement("div");
      scrim.className = "scrim";
      scrim.addEventListener("click", closeDrawer);
      document.body.appendChild(scrim);
      return;
    }

    if (ev.target.closest(".scrim")) { closeDrawer(); return; }

    if (ev.target.closest("[data-nav-collapse]")) { setRail(true); return; }
    if (ev.target.closest("[data-nav-expand]")) { setRail(false); return; }

    var lab = ev.target.closest(".navlabel");
    if (lab) {
      var grp = lab.closest(".navgroup");
      var nowFolded = grp.classList.toggle("is-folded");
      lab.setAttribute("aria-expanded", nowFolded ? "false" : "true");
      var name = grp.getAttribute("data-group");
      var list = loadFolded().filter(function (n) { return n !== name; });
      if (nowFolded) list.push(name);
      saveFolded(list);
    }
  });

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") { closeDrawer(); return; }
    /* "[" toggles the rail — but never while typing in a code cell or the search box */
    if (e.key === "[" && !e.ctrlKey && !e.metaKey && !e.altKey) {
      var t = e.target;
      if (t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA" || t.isContentEditable)) return;
      e.preventDefault();
      setRail(root.getAttribute("data-nav") !== "collapsed");
    }
  });

  var mq = window.matchMedia("(prefers-color-scheme: dark)");
  var onScheme = function () { if (!root.getAttribute("data-theme")) paintThemeButtons(); };
  mq.addEventListener ? mq.addEventListener("change", onScheme) : mq.addListener(onScheme);

  /* The pages are written with real Greek letters, but nobody types ω into a
     search box — they type "omega". Index both. */
  var GREEK = {
    "α": "alpha", "β": "beta", "γ": "gamma", "Γ": "gamma", "δ": "delta", "Δ": "delta",
    "ε": "epsilon", "ζ": "zeta", "θ": "theta", "λ": "lambda", "μ": "mu", "ξ": "xi",
    "π": "pi", "ρ": "rho", "σ": "sigma", "τ": "tau", "υ": "upsilon", "φ": "phi",
    "χ": "chi", "ψ": "psi", "ω": "omega", "Ω": "omega"
  };

  function haystack(el) {
    if (el.__hay) return el.__hay;
    var text = el.textContent;
    var extra = [];
    for (var ch in GREEK) {
      if (text.indexOf(ch) !== -1 && extra.indexOf(GREEK[ch]) === -1) extra.push(GREEK[ch]);
    }
    el.__hay = (text + " " + extra.join(" ")).toLowerCase();
    return el.__hay;
  }

  /* ---------------------------------------------------------
     3. Q&A — quiz mode, search, reviewed-count
     --------------------------------------------------------- */
  function wireQA() {
    var cards = Array.prototype.slice.call(document.querySelectorAll(".qa"));
    if (!cards.length) return;

    var pageKey = "done-" + (document.body.dataset.page || here());
    var done = {};
    try { done = JSON.parse(store.get(pageKey, "{}")) || {}; } catch (e) { done = {}; }

    var sections = Array.prototype.slice.call(document.querySelectorAll("[data-qa-sec]"));
    function refreshSections() {
      sections.forEach(function (sec) {
        var any = false, n = sec.nextElementSibling;
        while (n && !n.hasAttribute("data-qa-sec")) {
          if (n.classList.contains("qa") && !n.classList.contains("hidden")) { any = true; break; }
          n = n.nextElementSibling;
        }
        sec.hidden = !any;
      });
    }

    var counter = document.querySelector("[data-counter]");
    function refreshCount() {
      if (!counter) return;
      var visible = cards.filter(function (c) { return !c.classList.contains("hidden"); });
      var n = visible.filter(function (c) { return c.dataset.done === "1"; }).length;
      counter.textContent = n + " / " + visible.length + " reviewed";
    }

    cards.forEach(function (card) {
      var id = card.id || "";
      if (done[id]) card.dataset.done = "1";
      var box = card.querySelector(".qa-done");
      if (box) {
        box.checked = card.dataset.done === "1";
        box.addEventListener("change", function () {
          card.dataset.done = box.checked ? "1" : "0";
          done[id] = box.checked;
          store.set(pageKey, JSON.stringify(done));
          refreshCount();
        });
        box.addEventListener("click", function (e) { e.stopPropagation(); });
      }
      var head = card.querySelector(".qa-head");
      if (head) {
        head.addEventListener("click", function () {
          if (document.body.classList.contains("quiz")) card.classList.toggle("revealed");
        });
      }
    });

    var quizBtn = document.querySelector("[data-quiz]");
    if (quizBtn) {
      var on = store.get("quiz", "0") === "1";
      var applyQuiz = function () {
        document.body.classList.toggle("quiz", on);
        quizBtn.setAttribute("aria-pressed", on ? "true" : "false");
        quizBtn.textContent = on ? "✓ Quiz mode" : "Quiz mode";
        if (!on) cards.forEach(function (c) { c.classList.remove("revealed"); });
      };
      applyQuiz();
      quizBtn.addEventListener("click", function () {
        on = !on; store.set("quiz", on ? "1" : "0"); applyQuiz();
      });
    }

    var revealAll = document.querySelector("[data-reveal-all]");
    if (revealAll) {
      revealAll.addEventListener("click", function () {
        var anyHidden = cards.some(function (c) { return !c.classList.contains("revealed"); });
        cards.forEach(function (c) { c.classList.toggle("revealed", anyHidden); });
      });
    }

    var search = document.querySelector("[data-search]");
    if (search) {
      search.addEventListener("input", function () {
        var q = search.value.trim().toLowerCase();
        cards.forEach(function (card) {
          var hit = !q || haystack(card).indexOf(q) !== -1;
          card.classList.toggle("hidden", !hit);
        });
        refreshSections();
        refreshCount();
      });
    }

    refreshSections();
    refreshCount();
  }

  /* ---------------------------------------------------------
     Subnet calculator (addressing page)
     --------------------------------------------------------- */
  function ipToInt(ip) {
    var p = ip.split(".");
    if (p.length !== 4) return null;
    var n = 0;
    for (var i = 0; i < 4; i++) {
      if (!/^\d{1,3}$/.test(p[i]) || +p[i] > 255) return null;
      n = n * 256 + (+p[i]);
    }
    return n;
  }
  function intToIp(n) {
    return [n >>> 24, (n >>> 16) & 255, (n >>> 8) & 255, n & 255].join(".");
  }
  function wireCalc() {
    var box = document.querySelector("[data-subnet-calc]");
    if (!box) return;
    var inp = box.querySelector("[data-calc-in]");
    var out = box.querySelector("[data-calc-out]");
    function run() {
      var m = inp.value.trim().match(/^([\d.]+)\s*\/\s*(\d{1,2})$/);
      var ip = m ? ipToInt(m[1]) : null;
      var pre = m ? +m[2] : -1;
      if (ip === null || pre < 0 || pre > 32) {
        out.innerHTML = "<dt>Error</dt><dd>Type an address with a prefix, for example 192.168.10.1/24</dd>";
        return;
      }
      var size = Math.pow(2, 32 - pre);
      var mask = pre === 0 ? 0 : (0xFFFFFFFF << (32 - pre)) >>> 0;
      var net = (ip & mask) >>> 0;
      var bc = (net + size - 1) >>> 0;
      var usable = pre >= 31 ? (pre === 31 ? 2 : 1) : size - 2;
      var first = pre >= 31 ? net : net + 1, last = pre >= 31 ? bc : bc - 1;
      var priv = (net >>> 24) === 10 || (net >>> 20) === (172 * 16 + 1) || (net >>> 16) === (192 * 256 + 168);
      var rows = [
        ["Network", intToIp(net) + "/" + pre],
        ["Subnet mask", intToIp(mask)],
        ["Addresses in block", size.toLocaleString()],
        ["Usable hosts", usable.toLocaleString() + "  (2^" + (32 - pre) + (pre < 31 ? " − 2" : "") + ")"],
        ["Host range", intToIp(first) + " – " + intToIp(last)],
        ["Broadcast", pre >= 31 ? "none" : intToIp(bc)],
        ["Type", priv ? "private (RFC 1918)" : "public"]
      ];
      out.innerHTML = rows.map(function (r) { return "<dt>" + r[0] + "</dt><dd>" + r[1] + "</dd>"; }).join("");
    }
    box.querySelector("[data-calc-go]").addEventListener("click", run);
    inp.addEventListener("keydown", function (e) { if (e.key === "Enter") run(); });
    Array.prototype.forEach.call(box.querySelectorAll("[data-calc-preset]"), function (b) {
      b.addEventListener("click", function () { inp.value = b.getAttribute("data-calc-preset"); run(); });
    });
    run();
  }

  /* ---------------------------------------------------------
     Failure simulator (evaluation page), data from analysis/results.json
     --------------------------------------------------------- */
  function wireSim() {
    var box = document.querySelector("[data-failsim]");
    var data = window.FAILSIM;
    if (!box || !data) return;
    var tabs = box.querySelector("[data-sim-tabs]");
    var devs = box.querySelector("[data-sim-devs]");
    var fill = box.querySelector("[data-sim-fill]");
    var read = box.querySelector("[data-sim-read]");
    var cur = "documented";
    function show(dev) {
      var d = data[cur], cut = dev ? d.failures[dev] : 0, ok = d.total - cut;
      var pct = Math.round(1000 * ok / d.total) / 10;
      fill.style.width = pct + "%";
      fill.className = "sim-fill" + (cut === d.total ? " dead" : cut > 0 ? " hurt" : "");
      read.innerHTML = dev
        ? "<strong>" + dev + "</strong> broken: <strong>" + ok + " of " + d.total + "</strong> computers still online (" + pct + " %)" +
          (cut === d.total ? ". The whole building is offline." : cut > 0 ? ". " + cut + " computers cut off." : ". Nobody notices.")
        : "Nothing broken: all " + d.total + " computers online. Click a device.";
      Array.prototype.forEach.call(devs.children, function (b) { b.setAttribute("aria-pressed", b.textContent === dev ? "true" : "false"); });
    }
    function paint() {
      tabs.innerHTML = Object.keys(data).map(function (k) {
        return '<button class="btn" type="button" data-k="' + k + '" aria-pressed="' + (k === cur) + '">' + data[k].label + "</button>";
      }).join("");
      var names = Object.keys(data[cur].failures).sort(function (a, b) {
        var fa = data[cur].failures[a], fb = data[cur].failures[b];
        return (fb - fa) || a.localeCompare(b);
      });
      devs.innerHTML = names.map(function (n) {
        var c = data[cur].failures[n];
        return '<button class="sim-dev' + (c === data[cur].total ? " crit" : "") + '" type="button">' + n + "</button>";
      }).join("");
      show(null);
    }
    tabs.addEventListener("click", function (e) {
      var b = e.target.closest("[data-k]");
      if (b) { cur = b.getAttribute("data-k"); paint(); }
    });
    devs.addEventListener("click", function (e) {
      var b = e.target.closest(".sim-dev");
      if (b) show(b.textContent);
    });
    paint();
  }

  function init() {
    renderNav();
    renderNavShow();
    renderPageNav();
    paintThemeButtons();
    wireQA();
    wireCalc();
    wireSim();
  }

  document.readyState === "loading"
    ? document.addEventListener("DOMContentLoaded", init)
    : init();
})();
