(function () {
  var url = "https://cpqskcdvyriflsejoocz.supabase.co";
  var key = "sb_publishable_EEo7Uink2_q0oL3JKoFn0A_iF__gXVT";
  var client = window.supabase.createClient(url, key);

  function productInput() {
    return document.querySelector('input[placeholder^="e.g."]');
  }

  function prefill() {
    var product = new URLSearchParams(location.search).get("product");
    var input = productInput();
    if (!product || !input || input.value) return;
    input.value = product;
  }

  function quoteForm(node) {
    return node && node.matches && node.matches("form.space-y-4") ? node : null;
  }

  document.addEventListener("submit", function (event) {
    var form = quoteForm(event.target);
    if (!form) return;
    event.preventDefault();
    event.stopPropagation();
    event.stopImmediatePropagation();

    var button = form.querySelector('button[type="submit"]');
    var selects = form.querySelectorAll("select");
    var country = selects[0] ? selects[0].value : "";
    var phone = (form.querySelector('input[type="tel"]') || {}).value || "";
    var row = {
      name: (form.querySelector('input[autocomplete="name"]') || {}).value || "",
      email: (form.querySelector('input[type="email"]') || {}).value || "",
      phone: (country + " " + phone).trim(),
      product: (productInput() || {}).value || "",
      quantity: selects[1] ? selects[1].value : "",
      message: (form.querySelector("textarea") || {}).value || ""
    };

    if (button) button.disabled = true;
    client.from("quotes").insert(row).then(function (result) {
      if (button) button.disabled = false;
      var note = form.querySelector("[data-estilo-quote]");
      if (!note) {
        note = document.createElement("p");
        note.setAttribute("data-estilo-quote", "");
        note.className = "text-sm font-semibold";
        if (button) button.insertAdjacentElement("afterend", note);
        else form.appendChild(note);
      }
      if (result.error) {
        note.style.color = "#b91c1c";
        note.textContent = "Could not save this quote. Please call Estilo or try again.";
        return;
      }
      note.style.color = "#0127BD";
      note.textContent = "Quote sent. Estilo will contact you on this number.";
      form.reset();
      prefill();
    });
  }, true);

  prefill();
  window.addEventListener("load", function () {
    prefill();
    setTimeout(prefill, 500);
    setTimeout(prefill, 1500);
  });
})();
