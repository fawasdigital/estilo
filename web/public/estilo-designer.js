/* Estilo "Design your T-shirt" popup: colour, front/back preview, logo upload. */
(function () {
  if (window.__estiloDesigner) return;
  window.__estiloDesigner = true;

  var WA = "919400213500";
  // Designs are uploaded here so the WhatsApp message can link to them (WhatsApp links cannot attach files).
  var STORE = "https://zphbyomezpwsczpcofjb.supabase.co/storage/v1/object/";
  var KEY = "sb_publishable_EjydrElykSSL-AyUuziwsw_oZ6Vo5IN";
  var MIN = 5;
  var SIZES = ["S", "M", "L", "XL", "XXL", "XXXL"];
  var MAX = 25 * 1024 * 1024;
  var COLORS = [
    ["Royal Blue", "#004CEC"], ["Navy Blue", "#0B1F6B"], ["Red", "#E10600"], ["Maroon", "#7A1F2B"],
    ["Black", "#111111"], ["White", "#FFFFFF"], ["Dark Grey", "#4B5563"], ["Yellow", "#F5C400"],
    ["Peacock Green", "#0F7A45"], ["Olive Green", "#4A5220"], ["Ice Green", "#7ED9C3"], ["Violet", "#6D28D9"]
  ];
  var state = { color: COLORS[0], side: "front", logos: { front: null, back: null }, qty: {} }; // qty: colour name -> { size: pieces }

  var css = "" +
    ".esd-btn{position:fixed;left:16px;bottom:16px;z-index:9998;background:#111214;color:#fff;border:0;border-radius:999px;padding:14px 20px;font:700 15px/1 system-ui,sans-serif;box-shadow:0 8px 24px rgba(0,76,236,.35);cursor:pointer}" +
    ".esd-btn:hover{background:#0127BD}" +
    ".esd-inline{display:inline-flex;align-items:center;gap:8px;background:#fff;color:#004CEC;border:2px solid #004CEC;border-radius:16px;padding:14px 24px;font:800 16px/1 system-ui,sans-serif;cursor:pointer}" +
    ".esd-inline:hover{background:#004CEC;color:#fff}" +
    ".esd-ov{position:fixed;inset:0;z-index:99999;background:rgba(15,23,42,.6);display:none;align-items:center;justify-content:center;padding:12px}" +
    ".esd-ov.on{display:flex}" +
    ".esd-box{background:#fff;border-radius:20px;width:min(980px,100%);max-height:95vh;overflow:auto;display:flex;flex-direction:column;font-family:system-ui,sans-serif;color:#0f172a}" +
    ".esd-head{display:flex;align-items:center;justify-content:space-between;padding:16px 22px;border-bottom:1px solid #e5e7eb}" +
    ".esd-head h2{margin:0;font-size:22px;font-weight:800}" +
    ".esd-x{background:none;border:0;font-size:28px;line-height:1;cursor:pointer;color:#475569}" +
    ".esd-body{display:flex;flex-wrap:wrap}" +
    ".esd-stage{flex:1 1 440px;background:#f1f5f9;padding:16px;display:flex;flex-direction:column;align-items:center;gap:12px}" +
    ".esd-tabs{display:flex;gap:8px}" +
    ".esd-tab{border:2px solid #cbd5e1;background:#fff;color:#334155;border-radius:10px;padding:8px 22px;font-weight:700;cursor:pointer}" +
    ".esd-tab.on{background:#1f2937;border-color:#1f2937;color:#fff}" +
    ".esd-svg{width:100%;max-width:420px;height:auto;touch-action:none;user-select:none;-webkit-user-select:none}" +
    ".esd-note{font-size:12px;color:#64748b;text-align:center}" +
    ".esd-panel{flex:1 1 300px;padding:20px 22px;display:flex;flex-direction:column;gap:18px}" +
    ".esd-panel h3{margin:0 0 8px;font-size:14px;color:#475569;text-transform:uppercase;letter-spacing:.04em}" +
    ".esd-sw{display:flex;flex-wrap:wrap;gap:10px}" +
    ".esd-c{width:34px;height:34px;border-radius:50%;border:2px solid #cbd5e1;cursor:pointer;padding:0}" +
    ".esd-c.on{outline:3px solid #004CEC;outline-offset:2px}" +
    ".esd-up{display:flex;align-items:center;justify-content:center;gap:8px;border:2px dashed #004CEC;color:#004CEC;border-radius:12px;padding:14px;font-weight:700;cursor:pointer;background:#f8faff}" +
    ".esd-row{display:flex;flex-wrap:wrap;gap:10px;align-items:center}" +
    ".esd-row input[type=range]{flex:1}" +
    ".esd-sm{border:1px solid #cbd5e1;background:#fff;border-radius:8px;padding:8px 12px;cursor:pointer;font-weight:600}" +
    ".esd-act{display:flex;flex-direction:column;gap:10px;margin-top:auto}" +
    ".esd-wa{background:#16a34a;color:#fff;border:0;border-radius:12px;padding:14px;font-weight:800;font-size:15px;cursor:pointer}" +
    ".esd-dl{background:#fff;color:#004CEC;border:2px solid #004CEC;border-radius:12px;padding:12px;font-weight:800;font-size:15px;cursor:pointer}" +
    ".esd-sizes{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}" +
    ".esd-sizes label{display:flex;align-items:center;border:1px solid #cbd5e1;border-radius:8px;overflow:hidden;font-weight:700;font-size:15px;cursor:text}" +
    ".esd-sizes label:focus-within{border-color:#0B1230;box-shadow:0 0 0 1px #0B1230}" +
    ".esd-sizes label.on{background:#E9EEF8;border-color:#0A3BB5}" +
    ".esd-sizes span{flex:none;width:50px;text-align:center}" +
    ".esd-sizes input{flex:1;min-width:0;width:100%;height:44px;box-sizing:border-box;border:0;outline:0;background:none;text-align:center;font:600 16px/1 inherit;font-family:inherit;color:inherit;-moz-appearance:textfield;appearance:textfield}" +
    ".esd-sizes input::-webkit-inner-spin-button{display:none}" +
    ".esd-wa:disabled{opacity:.6;cursor:wait}" +
    ".esd-open{color:#15803d;font-weight:800;text-align:center}" +
    ".esd-hide{display:none!important}";
  var st = document.createElement("style");
  st.textContent = css;
  document.head.appendChild(st);

  var overlay = document.createElement("div");
  overlay.className = "esd-ov";
  overlay.innerHTML =
    '<div class="esd-box" role="dialog" aria-modal="true" aria-label="Design your T-shirt">' +
    '<div class="esd-head"><h2>Design your T-shirt</h2><button class="esd-x" aria-label="Close">&times;</button></div>' +
    '<div class="esd-body">' +
    '<div class="esd-stage">' +
    '<div class="esd-tabs"><button class="esd-tab on" data-side="front">Front</button><button class="esd-tab" data-side="back">Back</button></div>' +
    '<svg class="esd-svg" viewBox="0 0 400 440" xmlns="http://www.w3.org/2000/svg"></svg>' +
    '<div class="esd-note">Drag your logo to move it. Dashed lines are guides and will not be printed.</div>' +
    '</div>' +
    '<div class="esd-panel">' +
    '<div><h3>T-shirt colour: <span class="esd-cn"></span></h3><div class="esd-sw"></div></div>' +
    '<div><h3>Logo on <span class="esd-sn">front</span></h3>' +
    '<label class="esd-up">Upload logo<input type="file" accept="image/*" hidden></label>' +
    '<div class="esd-ctl esd-hide" style="margin-top:12px"><div class="esd-row"><span>Size</span><input class="esd-size" type="range" min="30" max="200" value="80"></div>' +
    '<div class="esd-row" style="margin-top:8px"><button class="esd-sm esd-center">Centre</button><button class="esd-sm esd-rm">Remove logo</button><button class="esd-sm esd-bg">Remove background</button></div><div class="esd-note esd-msg" role="status" style="margin-top:8px"></div></div></div>' +
    '<div><h3>Sizes and pieces in <span class="esd-qn"></span></h3><div class="esd-sizes">' +
    SIZES.map(function (z) { return '<label><span>' + z + '</span><input type="number" min="0" inputmode="numeric" placeholder="0" data-size="' + z + '" aria-label="Pieces in size ' + z + '"></label>'; }).join("") + '</div>' +
    '<div class="esd-note esd-sum" style="margin-top:8px;text-align:left"></div></div>' +
    '<div class="esd-act"><div class="esd-note esd-status" role="status"></div><a class="esd-open esd-hide" rel="noopener">Open WhatsApp</a><button class="esd-wa">Send design on WhatsApp</button><button class="esd-dl">Download preview</button></div>' +
    '</div></div></div>';
  document.body.appendChild(overlay);

  var svg = overlay.querySelector(".esd-svg");
  var sw = overlay.querySelector(".esd-sw");
  var file = overlay.querySelector("input[type=file]");
  var ctl = overlay.querySelector(".esd-ctl");
  var size = overlay.querySelector(".esd-size");

  COLORS.forEach(function (c, i) {
    var b = document.createElement("button");
    b.className = "esd-c" + (i === 0 ? " on" : "");
    b.style.background = c[1];
    b.title = c[0];
    b.setAttribute("aria-label", c[0]);
    b.addEventListener("click", function () {
      state.color = c;
      [].forEach.call(sw.children, function (x) { x.classList.remove("on"); });
      b.classList.add("on");
      fillSizes();
      render();
    });
    sw.appendChild(b);
  });

  // Real shirt photos (white), tinted to the chosen colour.
  var photos = {}, tinted = {};
  ["front", "back"].forEach(function (side) {
    var im = new Image();
    im.onload = function () { if (overlay.classList.contains("on")) render(); };
    im.src = "/hero/polo-" + side + ".webp";
    photos[side] = im;
    var collar = new Image();
    collar.onload = im.onload;
    collar.src = "/hero/polo-collar-" + side + ".webp";
    photos[side + "Collar"] = collar;
  });

  function shirt(side) {
    var hex = state.color[1], key = side + hex, im = photos[side];
    var collar = photos[side + "Collar"];
    if (!im.complete || !im.naturalWidth || !collar.complete || !collar.naturalWidth) return "";
    if (!tinted[key]) {
      var c = document.createElement("canvas");
      c.width = im.naturalWidth; c.height = im.naturalHeight;
      var x = c.getContext("2d");
      x.drawImage(im, 0, 0);
      x.drawImage(collar, 0, 0, c.width, c.height); // collar and cuffs are a separate layer
      if (hex !== "#FFFFFF") {
        var n = parseInt(hex.slice(1), 16), rgb = [n >> 16, (n >> 8) & 255, n & 255];
        var img = x.getImageData(0, 0, c.width, c.height), d = img.data;
        for (var i = 0; i < d.length; i += 4) {
          var k = (0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2]) / 238;
          var lift = (k - 0.9) * 70; // keeps folds visible on dark colours
          for (var j = 0; j < 3; j++) d[i + j] = rgb[j] * k + lift;
        }
        x.putImageData(img, 0, 0);
      }
      tinted[key] = c.toDataURL("image/png");
    }
    return '<image href="' + tinted[key] + '" x="0" y="20" width="400" height="400" style="pointer-events:none"/>';
  }

  // Print guide rectangles per side [x, y, w, h]
  var GUIDE = { front: [224, 138, 62, 62], back: [140, 112, 120, 140] };

  var sizeInputs = [].slice.call(overlay.querySelectorAll(".esd-sizes input"));

  function pieces(c) {
    var q = state.qty[c[0]] || {};
    return SIZES.reduce(function (t, z) { return t + (q[z] || 0); }, 0);
  }
  function sizeList(c) { // "M 4, L 6"
    var q = state.qty[c[0]] || {};
    return SIZES.filter(function (z) { return q[z]; }).map(function (z) { return z + " " + q[z]; }).join(", ");
  }
  function ordered() {
    return COLORS.filter(function (c) { return pieces(c) > 0; });
  }
  function total() {
    return ordered().reduce(function (t, c) { return t + pieces(c); }, 0);
  }
  function showQty() {
    var list = ordered().map(function (c) { return c[0] + ": " + sizeList(c); });
    overlay.querySelector(".esd-sum").textContent = list.length
      ? list.join(". ") + " \u2014 total " + total() + (total() === 1 ? " piece" : " pieces")
      : "Enter how many you need in each size. Minimum " + MIN + " pieces. Pick another colour to add more.";
  }
  sizeInputs.forEach(function (box) {
    box.addEventListener("input", function () {
      var n = Math.max(0, Math.min(100000, Math.floor(+box.value) || 0)), name = state.color[0];
      (state.qty[name] = state.qty[name] || {})[box.getAttribute("data-size")] = n;
      box.parentNode.classList.toggle("on", n > 0);
      showQty();
      overlay.querySelector(".esd-status").textContent = "";
    });
    box.addEventListener("blur", fillSizes); // shows the number that was kept
  });
  function fillSizes() {
    var q = state.qty[state.color[0]] || {};
    sizeInputs.forEach(function (box) {
      var n = q[box.getAttribute("data-size")] || 0;
      box.value = n || "";
      box.parentNode.classList.toggle("on", n > 0);
    });
  }
  showQty();

  function render() {
    var side = state.side;
    var g = GUIDE[side];
    var html = '<g>' + shirt(side) + '</g>' +
      '<rect x="' + g[0] + '" y="' + g[1] + '" width="' + g[2] + '" height="' + g[3] + '" fill="none" stroke="#e11d48" stroke-dasharray="4 3" class="esd-guide"/>';
    var L = state.logos[side];
    if (L) {
      html += '<image class="esd-logo" href="' + L.src + '" x="' + L.x + '" y="' + L.y + '" width="' + L.w + '" height="' + L.h + '" style="cursor:move" preserveAspectRatio="xMidYMid meet"/>';
    }
    svg.innerHTML = html;
    overlay.querySelector(".esd-cn").textContent = overlay.querySelector(".esd-qn").textContent = state.color[0];
    overlay.querySelector(".esd-sn").textContent = side;
    ctl.classList.toggle("esd-hide", !L);
    if (L) size.value = L.w;
    overlay.querySelector(".esd-bg").textContent = L && L.orig ? "Restore background" : "Remove background";
  }

  [].forEach.call(overlay.querySelectorAll(".esd-tab"), function (t) {
    t.addEventListener("click", function () {
      state.side = t.getAttribute("data-side");
      [].forEach.call(overlay.querySelectorAll(".esd-tab"), function (x) { x.classList.toggle("on", x === t); });
      render();
    });
  });

  file.addEventListener("change", function () {
    overlay.querySelector(".esd-msg").textContent = "";
    var f = file.files && file.files[0];
    if (!f) return;
    overlay.querySelector(".esd-status").textContent = "";
    if (f.size > MAX) { file.value = ""; overlay.querySelector(".esd-msg").textContent = "This file is over 25 MB. Please choose a smaller one, or send it in WhatsApp as a document."; return; }
    var rd = new FileReader();
    rd.onload = function () {
      var im = new Image();
      im.onload = function () {
        var g = GUIDE[state.side];
        var w = Math.min(g[2], 90);
        var h = w * (im.naturalHeight / im.naturalWidth);
        state.logos[state.side] = { file: f, src: rd.result, ratio: im.naturalHeight / im.naturalWidth, w: w, h: h, x: g[0] + (g[2] - w) / 2, y: g[1] + (g[3] - h) / 2 };
        file.value = "";
        render();
      };
      im.src = rd.result;
    };
    rd.readAsDataURL(f);
  });

  size.addEventListener("input", function () {
    var L = state.logos[state.side];
    if (!L) return;
    var cx = L.x + L.w / 2, cy = L.y + L.h / 2;
    L.w = +size.value;
    L.h = L.w * L.ratio;
    L.x = cx - L.w / 2;
    L.y = cy - L.h / 2;
    var im = svg.querySelector(".esd-logo");
    im.setAttribute("x", L.x); im.setAttribute("y", L.y); im.setAttribute("width", L.w); im.setAttribute("height", L.h);
  });
  overlay.querySelector(".esd-center").addEventListener("click", function () {
    var L = state.logos[state.side];
    if (!L) return;
    var g = GUIDE[state.side];
    L.x = g[0] + (g[2] - L.w) / 2; L.y = g[1] + (g[3] - L.h) / 2;
    render();
  });
  overlay.querySelector(".esd-rm").addEventListener("click", function () {
    state.logos[state.side] = null;
    render();
  });

  // Remove a plain background: clear pixels that match the edge colour and touch the edge.
  function cutBackground(img) {
    var scale = Math.min(1, Math.sqrt(16e6 / (img.naturalWidth * img.naturalHeight))); // phones cap canvases near 16 MP
    var w = Math.max(1, Math.round(img.naturalWidth * scale)), h = Math.max(1, Math.round(img.naturalHeight * scale));
    var c = document.createElement("canvas");
    c.width = w; c.height = h;
    var x = c.getContext("2d");
    x.drawImage(img, 0, 0, w, h);
    var data = x.getImageData(0, 0, w, h), d = data.data;
    var edge = [];
    for (var u = 0; u < w; u++) edge.push(u, (h - 1) * w + u);
    for (var v = 0; v < h; v++) edge.push(v * w, v * w + w - 1);
    var solid = edge.filter(function (p) { return d[p * 4 + 3] > 200; });
    if (solid.length < edge.length / 2) return null; // already transparent
    var bg = [0, 1, 2].map(function (k) {
      var list = solid.map(function (p) { return d[p * 4 + k]; }).sort(function (a, b) { return a - b; });
      return list[list.length >> 1];
    });
    function dist(p) {
      return Math.max(Math.abs(d[p * 4] - bg[0]), Math.abs(d[p * 4 + 1] - bg[1]), Math.abs(d[p * 4 + 2] - bg[2]));
    }
    var seen = new Uint8Array(w * h), stack = [], cleared = 0;
    function visit(p) {
      if (seen[p]) return;
      seen[p] = 1;
      var diff = dist(p);
      if (diff <= 40) { d[p * 4 + 3] = 0; cleared++; stack.push(p); }
      else if (diff <= 90) d[p * 4 + 3] = Math.round(d[p * 4 + 3] * (diff - 40) / 50); // soft edge
    }
    edge.forEach(visit);
    while (stack.length) {
      var p = stack.pop(), px = p % w;
      if (px > 0) visit(p - 1);
      if (px < w - 1) visit(p + 1);
      if (p >= w) visit(p - w);
      if (p < w * (h - 1)) visit(p + w);
    }
    if (!cleared || cleared === w * h) return null;
    x.putImageData(data, 0, 0);
    return c.toDataURL("image/png");
  }

  var msg = overlay.querySelector(".esd-msg");
  overlay.querySelector(".esd-bg").addEventListener("click", function () {
    var L = state.logos[state.side];
    if (!L) return;
    msg.textContent = "";
    if (L.orig) { L.src = L.orig; L.orig = null; render(); return; }
    var img = new Image();
    img.onload = function () {
      var out = cutBackground(img);
      if (!out) { msg.textContent = "No plain background found on this logo."; return; }
      L.orig = L.src;
      L.src = out;
      render();
    };
    img.src = L.src;
  });

  // Drag the logo
  var drag = null;
  function pt(e) {
    var r = svg.getBoundingClientRect();
    return { x: (e.clientX - r.left) * 400 / r.width, y: (e.clientY - r.top) * 440 / r.height };
  }
  svg.addEventListener("pointerdown", function (e) {
    if (!e.target.classList || !e.target.classList.contains("esd-logo")) return;
    var L = state.logos[state.side], p = pt(e);
    drag = { dx: p.x - L.x, dy: p.y - L.y };
    svg.setPointerCapture(e.pointerId);
  });
  svg.addEventListener("pointermove", function (e) {
    if (!drag) return;
    var L = state.logos[state.side], p = pt(e);
    L.x = Math.max(20, Math.min(380 - L.w, p.x - drag.dx));
    L.y = Math.max(40, Math.min(400 - L.h, p.y - drag.dy));
    var im = svg.querySelector(".esd-logo");
    im.setAttribute("x", L.x); im.setAttribute("y", L.y);
  });
  svg.addEventListener("pointerup", function () { drag = null; });

  function snapshot(side, cb) {
    var prev = state.side;
    state.side = side;
    render();
    var clone = svg.cloneNode(true);
    clone.setAttribute("width", 800); clone.setAttribute("height", 880);
    [].forEach.call(clone.querySelectorAll(".esd-guide"), function (n) { n.remove(); });
    var img = new Image();
    img.onload = function () {
      var c = document.createElement("canvas");
      c.width = 800; c.height = 880;
      var x = c.getContext("2d");
      x.fillStyle = "#fff"; x.fillRect(0, 0, 800, 880);
      x.drawImage(img, 0, 0, 800, 880);
      state.side = prev; render();
      cb(c);
    };
    img.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(new XMLSerializer().serializeToString(clone));
  }

  overlay.querySelector(".esd-dl").addEventListener("click", function () {
    snapshot("front", function (f) {
      snapshot("back", function (b) {
        var c = document.createElement("canvas");
        c.width = 1600; c.height = 880;
        var x = c.getContext("2d");
        x.drawImage(f, 0, 0); x.drawImage(b, 800, 0);
        var a = document.createElement("a");
        a.download = "estilo-tshirt-design.png";
        a.href = c.toDataURL("image/png");
        a.click();
      });
    });
  });

  // Front and back of every ordered colour on one sheet, one colour per row.
  function sheet(colors, done) {
    var keep = state.color, c = document.createElement("canvas"), x = c.getContext("2d"), i = 0;
    var k = Math.min(1, Math.sqrt(16e6 / (1600 * 880 * colors.length)));
    c.width = Math.floor(1600 * k); c.height = Math.floor(880 * colors.length * k);
    x.scale(k, k);
    (function next() {
      if (i === colors.length) { state.color = keep; render(); return done(c); }
      state.color = colors[i];
      snapshot("front", function (f) {
        snapshot("back", function (b) {
          x.drawImage(f, 0, i * 880);
          x.drawImage(b, 800, i * 880);
          x.fillStyle = "#111"; x.font = "bold 36px sans-serif";
          x.fillText(colors[i][0] + " - " + pieces(colors[i]) + " pcs (" + sizeList(colors[i]) + ")", 28, i * 880 + 56);
          i++; next();
        });
      });
    })();
  }

  function toBlob(canvas) {
    return new Promise(function (ok, no) {
      canvas.toBlob(function (b) { b ? ok(b) : no(new Error("image")); }, "image/png");
    });
  }

  function upload(path, blob) {
    return fetch(STORE + "designs/" + path, { method: "POST", headers: { apikey: KEY, "Content-Type": blob.type }, body: blob })
      .then(function (r) {
        if (!r.ok) throw new Error("upload " + r.status);
        return STORE + "public/designs/" + path;
      });
  }

  var waBtn = overlay.querySelector(".esd-wa");
  var status = overlay.querySelector(".esd-status");
  var openLink = overlay.querySelector(".esd-open");

  function waUrl(links) {
    return "https://wa.me/" + WA + "?text=" + encodeURIComponent(
      "Hi Estilo, I designed a T-shirt and would like a quote.\n\n" +
      ordered().map(function (c) { return c[0] + ": " + pieces(c) + " pcs (" + sizeList(c) + ")"; }).join("\n") +
      "\nTotal: " + total() + " pieces" +
      "\nColours: " + ordered().length +
      "\nFront logo: " + (state.logos.front ? "yes" : "no") +
      "\nBack logo: " + (state.logos.back ? "yes" : "no") +
      (links ? "\n\n" + links : ""));
  }

  function go(url) {
    openLink.href = url;
    openLink.classList.remove("esd-hide");
    location.href = url; // same tab, so phones do not block it as a pop-up
  }

  waBtn.addEventListener("click", function () {
    openLink.classList.add("esd-hide");
    if (!state.logos.front && !state.logos.back) { status.textContent = "Upload your logo on the front or back first."; return; }
    if (total() < MIN) { status.textContent = total() ? "Add at least " + MIN + " pieces in all." : "Choose your sizes and add at least " + MIN + " pieces."; sizeInputs[0].focus(); return; }
    waBtn.disabled = true;
    status.textContent = "Saving your design\u2026";
    var id = Date.now().toString(36) + "-" + Array.prototype.map.call(crypto.getRandomValues(new Uint8Array(8)), function (n) { return (n + 256).toString(16).slice(1); }).join("");
    sheet(ordered(), function (canvas) {
      var jobs = [toBlob(canvas).then(function (b) { return upload(id + "/design.png", b); })
        .then(function (u) { return "Design: " + u; })];
      ["front", "back"].forEach(function (side) {
        var L = state.logos[side];
        if (!L) return;
        var name = side === "front" ? "Front" : "Back";
        var ext = (/\.([a-z0-9]+)$/i.exec(L.file.name) || [0, "png"])[1].toLowerCase();
        // The customer's own file, byte for byte: no resizing or re-compression.
        jobs.push(upload(id + "/logo-" + side + "." + ext, L.file).then(function (u) { return name + " logo (original): " + u; }));
        if (L.orig) {
          jobs.push(fetch(L.src).then(function (r) { return r.blob(); })
            .then(function (b) { return upload(id + "/logo-" + side + "-no-background.png", b); })
            .then(function (u) { return name + " logo (background removed): " + u; }));
        }
      });
      Promise.all(jobs).then(function (links) {
        status.textContent = "Design saved. Press send in WhatsApp.";
        go(waUrl(links.join("\n")));
      }).catch(function () {
        status.textContent = "Could not save the design. Use Download preview and attach it in WhatsApp.";
        openLink.href = waUrl("I will attach my design here.");
        openLink.classList.remove("esd-hide");
      }).then(function () { waBtn.disabled = false; });
    });
  });

  function open() { overlay.classList.add("on"); document.body.style.overflow = "hidden"; render(); }
  function close() { overlay.classList.remove("on"); document.body.style.overflow = ""; }
  overlay.querySelector(".esd-x").addEventListener("click", close);
  overlay.addEventListener("click", function (e) { if (e.target === overlay) close(); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });

  // Pages with their own design buttons only need them wired up.
  var own = [].slice.call(document.querySelectorAll("[data-design]"));
  own.forEach(function (b) { b.addEventListener("click", open); });
  window.estiloDesigner = { open: open };
  if (own.length) return;

  // Floating button on every other page
  var fb = document.createElement("button");
  fb.className = "esd-btn";
  fb.textContent = "👕 Design your T-shirt";
  fb.addEventListener("click", open);
  document.body.appendChild(fb);

  // Inline button next to the hero "Get Quote" link (after hydration)
  setTimeout(function () {
    var a = [].slice.call(document.querySelectorAll("a")).filter(function (x) { return /^get quote/i.test(x.textContent.trim()); })[0];
    if (a && a.parentNode && !document.querySelector(".esd-inline")) {
      var b = document.createElement("button");
      b.className = "esd-inline";
      b.textContent = "Design your T-shirt";
      b.addEventListener("click", open);
      a.parentNode.appendChild(b);
    }
  }, 1500);

  // Inline button right after "Call Estilo" (product pages)
  function addNextToCall() {
    var c = [].slice.call(document.querySelectorAll("a")).filter(function (x) { return /^call estilo/i.test(x.textContent.trim()); })[0];
    if (!c || !c.parentNode || c.parentNode.querySelector(".esd-call")) return;
    var b = document.createElement("button");
    b.type = "button";
    b.className = "esd-call inline-flex items-center justify-center px-6 py-3 rounded-xl text-sm font-semibold";
    b.style.cssText = "background:#16a34a;color:#fff;border:0;cursor:pointer;box-shadow:0 4px 12px rgba(22,163,74,.3)";
    b.textContent = "\uD83D\uDC55 Design your T-shirt";
    b.addEventListener("click", open);
    c.insertAdjacentElement("afterend", b);
    fb.style.display = "none";
  }
  addNextToCall();
  setTimeout(addNextToCall, 800);
  setTimeout(addNextToCall, 2500);

  window.estiloDesigner = { open: open };
})();
