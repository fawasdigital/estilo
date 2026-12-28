(function () {
  var header = document.querySelector("header");
  var burger = document.querySelector(".burger");
  if (burger) burger.addEventListener("click", function () {
    burger.setAttribute("aria-expanded", header.classList.toggle("menu-open"));
  });

  [].forEach.call(document.querySelectorAll(".nav a"), function (a) {
    var to = a.getAttribute("href");
    if (to === "/" ? location.pathname === "/" : location.pathname.indexOf(to) === 0) a.setAttribute("aria-current", "page");
  });

  // Product page: the colour buttons change the shirt only; its background stays the same.
  // Product page: colour buttons, front and back views, and size measurements.
  [].forEach.call(document.querySelectorAll("[data-stage]"), function (stage) {
    var all = function (q) { return [].slice.call(stage.querySelectorAll(q)); };
    var buttons = all("[data-slug]"), views = all("[data-view]"), sizes = all("[data-size]"), fit = stage.querySelector("[data-fit]");
    var bar = document.querySelector("[data-stage-bar]");

    function dress(btn) {
      var name = btn.getAttribute("data-name"), slug = btn.getAttribute("data-slug");
      buttons.forEach(function (b) {
        b.classList.toggle("is-selected", b === btn);
        b.setAttribute("aria-pressed", b === btn);
      });
      stage.querySelector("[data-label]").textContent = name;
      ["front", "back"].forEach(function (side) {
        var next = new Image();
        next.onload = function () {
          if (!btn.classList.contains("is-selected")) return;
          all('img[data-side="' + side + '"]').forEach(function (img) {
            img.src = next.src;
            img.alt = stage.getAttribute("data-name") + " in " + name + ", " + side;
          });
          if (side === "front") { bar.querySelector("img").src = next.src; bar.querySelector("span").textContent = name; }
        };
        next.src = "/estilo/" + (side === "front" ? "cut" : "back") + "/" + stage.getAttribute("data-shirt") + "-" + slug + ".webp";
      });
    }

    buttons.forEach(function (b) { b.addEventListener("click", function () { dress(b); }); });
    var wanted = new URLSearchParams(location.search).get("colour");
    buttons.forEach(function (b) { if (b.getAttribute("data-slug") === wanted) dress(b); });

    views.forEach(function (v) {
      v.addEventListener("click", function () {
        var side = v.getAttribute("data-view");
        views.forEach(function (x) { x.setAttribute("aria-pressed", x === v); });
        all(".stage img").forEach(function (img) { img.hidden = img.getAttribute("data-side") !== side; });
        stage.querySelector("[data-view-label]").textContent = side === "front" ? "Front" : "Back";
      });
    });

    sizes.forEach(function (b) {
      b.addEventListener("click", function () {
        sizes.forEach(function (x) { x.setAttribute("aria-pressed", x === b); });
        fit.textContent = b.textContent + ", " + b.getAttribute("data-size").toLowerCase();
      });
    });
    stage.querySelector('a[href="#size-chart"]').addEventListener("click", function () { document.getElementById("size-chart").open = true; });
  });

  // Header turns solid, and the mobile buttons appear, once the first screen has gone.
  var first = document.querySelector(".hero,.lp-hero,.buy");
  function onScroll() {
    var past = !first || first.getBoundingClientRect().bottom < 80;
    document.body.classList.toggle("past", past);
    document.body.classList.toggle("scrolled", scrollY > 8);
  }
  addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  var form = document.getElementById("builder");
  if (form) form.addEventListener("click", function (e) {
    var b = e.target.closest("[data-step]");
    if (!b) return;
    var now = parseInt(form.quantity.value, 10) || 5;
    form.quantity.value = Math.max(5, now + Number(b.getAttribute("data-step")));
  });
  if (form) form.addEventListener("submit", function (e) {
    e.preventDefault();
    var msg = "Hi Estilo, I would like a quote.\nStyle: " + form.product.value + "\nQuantity: " + form.quantity.value + "\nPrint: " + form.side.value;
    window.open("https://wa.me/" + form.querySelector("[data-phone]").getAttribute("data-phone") + "?text=" + encodeURIComponent(msg), "_blank", "noopener");
  });

  // Home hero: the ring of cards. One step brings the next shirt round.
  var ring = document.querySelector(".ring");
  if (ring) {
    var ringCards = [].slice.call(ring.children);
    var still = matchMedia("(prefers-reduced-motion:reduce)").matches, at = 0, step = 0, frame, auto, count = ringCards.length;
    var lay = function (pos) {
      ringCards.forEach(function (c, i) {
        var t = ((i - pos) * 45 - 22.5) * Math.PI / 180, z = Math.cos(t);
        c.style.setProperty("--x", (Math.sin(t) - .045 * Math.sin(4 * t)).toFixed(4));
        c.style.setProperty("--s", (.52 + .52 * z).toFixed(4));
        c.style.setProperty("--y", (1 - z).toFixed(4));
        c.style.setProperty("--o", Math.min(1, Math.max(0, (z + .1) / .3)).toFixed(3));
        c.style.zIndex = Math.round(z * 10) + 10;
      });
    };
    var turn = function (to) {
      step = to;
      var from = at, start;
      ringCards.forEach(function (c, i) {
        var away = (((i - to + 1) % count) + count) % count > 3;  // only the four at the front are read out
        away ? c.setAttribute("aria-hidden", "true") : c.removeAttribute("aria-hidden");
      });
      cancelAnimationFrame(frame);
      if (still) { at = to; lay(at); return; }
      frame = requestAnimationFrame(function tick(now) {
        start = start || now;
        var p = Math.min(1, (now - start) / 900);
        at = from + (to - from) * (1 - Math.pow(1 - p, 4));
        lay(at);
        if (p < 1) frame = requestAnimationFrame(tick);
      });
    };
    // Keeps turning by itself. Rests while the pointer is on the shirts.
    var stop = function () { clearInterval(auto); };
    var go = function () {
      stop();
      if (!still) auto = setInterval(function () { if (!document.hidden) turn(step + 1); }, 2600);
    };
    // Swipe or drag to turn.
    var x0 = null;
    ring.addEventListener("pointerdown", function (e) { x0 = e.clientX; });
    window.addEventListener("pointerup", function (e) {
      if (x0 === null) return;
      var dx = e.clientX - x0;
      x0 = null;
      if (Math.abs(dx) > 36) { turn(step + (dx < 0 ? 1 : -1)); go(); }
    });
    window.addEventListener("pointercancel", function () { x0 = null; });
    ring.addEventListener("dragstart", function (e) { e.preventDefault(); });
    ring.addEventListener("pointerenter", function (e) { if (e.pointerType === "mouse") stop(); });
    ring.addEventListener("pointerleave", function (e) { if (e.pointerType === "mouse") go(); });
    go();
  }

  // Try it: print the typed name on every shirt in the line-up.
  var team = document.getElementById("team");
  if (team) {
    var NS = "http://www.w3.org/2000/svg";
    var sheets = [].slice.call(document.querySelectorAll(".mate svg"));
    var input = team.elements.team, timer, calm = matchMedia("(prefers-reduced-motion:reduce)").matches;

    // One line for short names, two balanced lines for longer ones.
    var split = function (name) {
      var words = name.split(" "), best = [name], size = name.length;
      if (name.length < 8) return best;
      for (var i = 1; i < words.length; i++) {
        var two = [words.slice(0, i).join(" "), words.slice(i).join(" ")];
        var longest = Math.max(two[0].length, two[1].length);
        if (longest < size) { best = two; size = longest; }
      }
      return best;
    };
    var print = function (svg, name, wipe) {
      var at = { x: +svg.dataset.x, y: +svg.dataset.y, w: +svg.dataset.w, max: +svg.dataset.max };
      svg.textContent = "";
      var y = 0, rows = split(name).map(function (line) {
        var t = document.createElementNS(NS, "text");
        t.textContent = line;
        t.setAttribute("x", at.x);
        t.setAttribute("font-size", 100);
        svg.appendChild(t);
        var size = Math.min(at.max, at.w / Math.max(t.getComputedTextLength(), 1) * 100);
        t.setAttribute("font-size", size);
        return { t: t, size: size };
      });
      rows.forEach(function (r) { y += r.size * 1.06; });
      y = at.y - y / 2; // centre of the print area
      rows.forEach(function (r) { r.t.setAttribute("y", y + r.size * .97); y += r.size * 1.06; });
      svg.classList.remove("print");
      if (wipe) { svg.getBoundingClientRect(); svg.classList.add("print"); }
    };
    var show = function (name, wipe) {
      sheets.forEach(function (svg, i) {
        svg.style.animationDelay = wipe ? Math.abs(i - 2) * 90 + "ms" : "";
        print(svg, name, wipe);
      });
    };
    // On phones the line-up is swiped, starting from the middle shirt.
    var line = document.querySelector(".lineup");
    line.scrollLeft = (line.scrollWidth - line.clientWidth) / 2;
    var typed = function () { return input.value.replace(/\s+/g, " ").trim(); };

    // Runs through a few examples once, and stops as soon as someone uses the box.
    var examples = ["Event crew", "Volunteers", "Class of 2027", "Sales team", "Your team"];
    var next = function () {
      if (typed() || !examples.length) return;
      show(examples.shift(), true);
      timer = setTimeout(next, 2200);
    };
    var begin = function () {
      show(typed() || "Your team");
      if (!calm && !typed() && document.activeElement !== input) {
        // Start the examples when the shirts come into view.
        var seen = new IntersectionObserver(function (hits) {
          if (!hits[0].isIntersecting) return;
          seen.disconnect();
          timer = setTimeout(next, 900);
        }, { threshold: .4 });
        seen.observe(line);
      }
    };
    if (document.fonts) document.fonts.load("20px Anton").then(begin, begin); else begin();

    input.addEventListener("focus", function () { clearTimeout(timer); examples = []; if (!typed()) show("Your team"); });
    input.addEventListener("input", function () { clearTimeout(timer); examples = []; show(typed() || "Your team"); });
    team.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!typed()) { input.focus(); return; }
      var msg = "Hi Estilo, I would like a price for shirts printed with \"" + typed() + "\".";
      window.open("https://wa.me/" + team.querySelector("[data-phone]").getAttribute("data-phone") + "?text=" + encodeURIComponent(msg), "_blank", "noopener");
    });
  }

  // Landing page: the big shirt moves through the four products. It waits while a visitor points at it or has it focused.
  (function (stage) {
    if (!stage || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    var shirts = [].slice.call(stage.querySelectorAll(".stand a")), at = 0;
    setInterval(function () {
      if (document.hidden || stage.matches(":hover,:focus-within")) return;
      shirts[at].classList.remove("on");
      at = (at + 1) % shirts.length;
      shirts[at].classList.add("on");
    }, 3600);
  })(document.querySelector("[data-show]"));

  // Landing page: the quote form opens WhatsApp with the details filled in.
  var enquiry = document.getElementById("enquiry");
  if (enquiry) enquiry.addEventListener("submit", function (e) {
    e.preventDefault();
    var v = enquiry.elements;
    var msg = "Hi Estilo, I would like a quote.\nName: " + v.namedItem("name").value.trim() + "\nPhone: " + v.namedItem("phone").value.trim() +
      "\nQuantity: " + v.namedItem("quantity").value;
    window.open("https://wa.me/" + enquiry.getAttribute("data-phone") + "?text=" + encodeURIComponent(msg), "_blank", "noopener");
  });

  // Every quote button opens a short form, which opens WhatsApp with the details filled in.
  var asks = document.querySelectorAll("[data-ask]"), chat = document.querySelector('a[href^="https://wa.me/"]');
  if (asks.length && chat && window.HTMLDialogElement) {
    var pop = document.createElement("dialog");
    pop.className = "ask-pop";
    pop.setAttribute("aria-labelledby", "ask-title");
    pop.innerHTML = '<form class="form"><button type="button" class="ask-x" aria-label="Close">&times;</button><h2 id="ask-title">Get a quote</h2><p class="note wide"></p>' +
      '<label class="wide">Name<input name="name" autocomplete="name" required maxlength="100"></label>' +
      '<label>Phone number<input name="phone" type="tel" autocomplete="tel" required minlength="8" maxlength="20" pattern="[0-9+ \\-]+" title="Numbers only"></label>' +
      '<label>Quantity<input name="quantity" type="number" min="5" placeholder="Minimum 5" inputmode="numeric" required></label>' +
      '<label class="wide">Location<input name="location" autocomplete="address-level2" placeholder="Town or district" required maxlength="100"></label>' +
      '<button class="btn wide" type="submit">Send on WhatsApp</button></form>';
    document.body.appendChild(pop);
    var askForm = pop.querySelector("form");
    var wanted = function () {
      // On a product page: that product and the colour picked. Elsewhere: empty.
      var item = document.querySelector('[data-ask]:not([data-ask=""])'), colour = document.querySelector("[data-stage] [data-label]");
      return item ? item.getAttribute("data-ask") + (colour ? ", " + colour.textContent : "") : "";
    };
    [].forEach.call(asks, function (b) {
      b.addEventListener("click", function (e) {
        e.preventDefault();
        var note = pop.querySelector(".note");
        note.textContent = wanted();
        note.hidden = !note.textContent;
        pop.showModal();
      });
    });
    pop.querySelector(".ask-x").addEventListener("click", function () { pop.close(); });
    pop.addEventListener("click", function (e) { if (e.target === pop) pop.close(); });
    askForm.addEventListener("submit", function (e) {
      e.preventDefault();
      var v = function (n) { return askForm.elements.namedItem(n).value.trim(); };
      var text = "Hi Estilo, I would like a quote." + (wanted() ? "\nProduct: " + wanted() : "") + "\nName: " + v("name") + "\nPhone: " + v("phone") + "\nQuantity: " + v("quantity") + "\nLocation: " + v("location");
      window.open(chat.href.split("?")[0] + "?text=" + encodeURIComponent(text), "_blank", "noopener");
      pop.close();
    });
  }
})();
