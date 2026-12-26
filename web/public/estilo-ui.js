(function () {
  var header = document.querySelector("header");
  var burger = document.querySelector(".burger");
  var root = document.documentElement;
  if (burger) burger.addEventListener("click", function () {
    burger.setAttribute("aria-expanded", header.classList.toggle("menu-open"));
  });

  [].forEach.call(document.querySelectorAll(".nav a"), function (a) {
    if (location.pathname.indexOf(a.getAttribute("href")) === 0) a.setAttribute("aria-current", "page");
  });

  // The page takes on the colour of the shirt.
  [].forEach.call(document.querySelectorAll("[data-stage]"), function (stage) {
    var shirt = stage.querySelector("[data-shirt]");
    var label = stage.querySelector("[data-label]");
    var buttons = [].slice.call(stage.querySelectorAll("[data-slug]"));

    function dress(btn) {
      var name = btn.getAttribute("data-name");
      [root, stage].forEach(function (el) {
        el.style.setProperty("--field", btn.getAttribute("data-field"));
        el.style.setProperty("--on", btn.getAttribute("data-on"));
      });
      buttons.forEach(function (b) {
        b.classList.toggle("is-selected", b === btn);
        b.setAttribute("aria-pressed", b === btn);
      });
      label.textContent = name;
      var next = new Image();
      next.alt = shirt.getAttribute("data-name") + " in " + name;
      next.onload = function () { if (btn.classList.contains("is-selected")) shirt.replaceChildren(next); };
      next.src = "/estilo/cut/" + shirt.getAttribute("data-shirt") + "-" + btn.getAttribute("data-slug") + ".webp";
    }

    buttons.forEach(function (b) { b.addEventListener("click", function () { dress(b); }); });
    var wanted = new URLSearchParams(location.search).get("colour");
    buttons.forEach(function (b) { if (b.getAttribute("data-slug") === wanted) dress(b); });
  });

  // Header turns solid, and the mobile buttons appear, once the first screen has gone.
  var first = document.querySelector(".hero");
  function onScroll() {
    var past = !first || first.getBoundingClientRect().bottom < 80;
    document.body.classList.toggle("past", past);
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

  // Products page: style filter and colour preview on each card.
  var tabs = document.querySelector(".tabs");
  if (tabs) tabs.addEventListener("click", function (e) {
    var tab = e.target.closest("[data-filter]");
    if (!tab) return;
    var want = tab.getAttribute("data-filter");
    [].forEach.call(tabs.children, function (t) { t.setAttribute("aria-pressed", t === tab); });
    [].forEach.call(document.querySelectorAll(".item"), function (card) {
      card.hidden = want !== "all" && card.getAttribute("data-kind") !== want;
    });
  });
  [].forEach.call(document.querySelectorAll(".item"), function (card) {
    if (!card.querySelector(".sw")) return;
    card.querySelector(".sw").addEventListener("click", function (e) {
      var b = e.target.closest("[data-slug]");
      if (!b) return;
      var slug = b.getAttribute("data-slug"), name = b.getAttribute("data-name");
      [].forEach.call(b.parentNode.children, function (x) { x.setAttribute("aria-pressed", x === b); });
      var img = card.querySelector(".shot img");
      img.src = "/estilo/cut/" + card.getAttribute("data-img") + "-" + slug + ".webp";
      img.alt = card.querySelector("h2").textContent + " in " + name;
      card.querySelector(".shade b").textContent = name;
      [].forEach.call(card.querySelectorAll(".shot, .acts .btn:not(.line)"), function (a) {
        a.href = a.pathname + "?colour=" + slug;
      });
    });
  });
})();
