/* Estilo "Design your T-shirt" popup: colour, front/back preview, logo upload. */
(function () {
  if (window.__estiloDesigner) return;
  window.__estiloDesigner = true;

  var WA = "919400213500";
  var COLORS = [
    ["Royal Blue", "#004CEC"], ["Navy Blue", "#0B1F6B"], ["Red", "#E10600"], ["Maroon", "#7A1F2B"],
    ["Black", "#111111"], ["White", "#FFFFFF"], ["Dark Grey", "#4B5563"], ["Yellow", "#F5C400"],
    ["Peacock Green", "#0F7A45"], ["Olive Green", "#4A5220"], ["Ice Green", "#7ED9C3"], ["Violet", "#6D28D9"]
  ];
  var state = { color: COLORS[0], side: "front", logos: { front: null, back: null } };

  var css = "" +
    ".esd-btn{position:fixed;left:16px;bottom:16px;z-index:9998;background:#004CEC;color:#fff;border:0;border-radius:999px;padding:14px 20px;font:700 15px/1 system-ui,sans-serif;box-shadow:0 8px 24px rgba(0,76,236,.35);cursor:pointer}" +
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
    ".esd-row{display:flex;gap:10px;align-items:center}" +
    ".esd-row input[type=range]{flex:1}" +
    ".esd-sm{border:1px solid #cbd5e1;background:#fff;border-radius:8px;padding:8px 12px;cursor:pointer;font-weight:600}" +
    ".esd-act{display:flex;flex-direction:column;gap:10px;margin-top:auto}" +
    ".esd-wa{background:#16a34a;color:#fff;border:0;border-radius:12px;padding:14px;font-weight:800;font-size:15px;cursor:pointer}" +
    ".esd-dl{background:#fff;color:#004CEC;border:2px solid #004CEC;border-radius:12px;padding:12px;font-weight:800;font-size:15px;cursor:pointer}" +
    ".esd-hide{display:none!important}";
  var st = document.createElement("style");
  st.textContent = css;
  document.head.appendChild(st);

  function shade(hex, amt) {
    var n = parseInt(hex.slice(1), 16);
    var r = Math.max(0, Math.min(255, (n >> 16) + amt));
    var g = Math.max(0, Math.min(255, ((n >> 8) & 255) + amt));
    var b = Math.max(0, Math.min(255, (n & 255) + amt));
    return "#" + ((1 << 24) | (r << 16) | (g << 8) | b).toString(16).slice(1);
  }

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
    '<div class="esd-row" style="margin-top:8px"><button class="esd-sm esd-center">Centre</button><button class="esd-sm esd-rm">Remove logo</button></div></div></div>' +
    '<div class="esd-act"><button class="esd-wa">Send design on WhatsApp</button><button class="esd-dl">Download preview</button></div>' +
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
      render();
    });
    sw.appendChild(b);
  });

  function shirt(side) {
    var c = state.color[1];
    var dark = shade(c, -28);
    var light = shade(c, 22);
    var collarFill = c === "#FFFFFF" ? "#e5e7eb" : dark;
    var stroke = c === "#FFFFFF" ? "#cbd5e1" : shade(c, -45);
    var body =
      '<path d="M140 40 L70 70 L20 170 L75 195 L100 155 L100 400 L300 400 L300 155 L325 195 L380 170 L330 70 L260 40 Z" fill="' + c + '" stroke="' + stroke + '" stroke-width="2" stroke-linejoin="round"/>' +
      '<path d="M20 170 L75 195 L100 155" fill="' + dark + '" fill-opacity=".25"/><path d="M380 170 L325 195 L300 155" fill="' + dark + '" fill-opacity=".25"/>';
    var neck;
    if (side === "front") {
      neck =
        '<path d="M140 40 Q200 95 260 40 L250 28 Q200 62 150 28 Z" fill="' + collarFill + '" stroke="' + stroke + '" stroke-width="2"/>' +
        '<path d="M150 28 L168 78 L200 96 L168 62 Z" fill="' + collarFill + '" stroke="' + stroke + '" stroke-width="2" stroke-linejoin="round"/>' +
        '<path d="M250 28 L232 78 L200 96 L232 62 Z" fill="' + collarFill + '" stroke="' + stroke + '" stroke-width="2" stroke-linejoin="round"/>' +
        '<line x1="200" y1="96" x2="200" y2="170" stroke="' + stroke + '" stroke-width="2"/>' +
        '<circle cx="200" cy="116" r="4" fill="' + light + '" stroke="' + stroke + '"/><circle cx="200" cy="146" r="4" fill="' + light + '" stroke="' + stroke + '"/>';
    } else {
      neck =
        '<path d="M140 40 Q200 62 260 40 L250 28 Q200 46 150 28 Z" fill="' + collarFill + '" stroke="' + stroke + '" stroke-width="2"/>' +
        '<path d="M150 28 Q200 46 250 28" fill="none" stroke="' + stroke + '" stroke-width="1.5"/>';
    }
    return body + neck;
  }

  // Print guide rectangles per side [x, y, w, h]
  var GUIDE = { front: [212, 110, 62, 62], back: [135, 90, 130, 150] };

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
    overlay.querySelector(".esd-cn").textContent = state.color[0];
    overlay.querySelector(".esd-sn").textContent = side;
    ctl.classList.toggle("esd-hide", !L);
    if (L) size.value = L.w;
  }

  [].forEach.call(overlay.querySelectorAll(".esd-tab"), function (t) {
    t.addEventListener("click", function () {
      state.side = t.getAttribute("data-side");
      [].forEach.call(overlay.querySelectorAll(".esd-tab"), function (x) { x.classList.toggle("on", x === t); });
      render();
    });
  });

  file.addEventListener("change", function () {
    var f = file.files && file.files[0];
    if (!f) return;
    var rd = new FileReader();
    rd.onload = function () {
      var im = new Image();
      im.onload = function () {
        var g = GUIDE[state.side];
        var w = Math.min(g[2], 90);
        var h = w * (im.naturalHeight / im.naturalWidth);
        state.logos[state.side] = { src: rd.result, ratio: im.naturalHeight / im.naturalWidth, w: w, h: h, x: g[0] + (g[2] - w) / 2, y: g[1] + (g[3] - h) / 2 };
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

  overlay.querySelector(".esd-wa").addEventListener("click", function () {
    var msg = "Hi Estilo, I designed a T-shirt: colour " + state.color[0] +
      ", front logo: " + (state.logos.front ? "yes" : "no") + ", back logo: " + (state.logos.back ? "yes" : "no") +
      ". I will share my logo and design image here. Please send me a quote.";
    window.open("https://wa.me/" + WA + "?text=" + encodeURIComponent(msg), "_blank", "noopener");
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
