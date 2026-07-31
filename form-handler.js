/* Restoration Direct — form handling
   ------------------------------------------------------------------
   PASTE THE FORM ENDPOINT BELOW. Both forms use it.
   Sign up at formspree.io (or web3forms.com), create a form, and paste
   the endpoint URL it gives you between the quotes.
   Until this is filled in, the forms will show an error instead of sending.
   ------------------------------------------------------------------ */
var RD_FORM_ENDPOINT = "";

var RD_MAX_UPLOAD_MB = 10;

(function () {
  "use strict";

  function status(form, message, state) {
    var el = form.querySelector(".formstatus");
    if (!el) return;
    el.textContent = message;
    el.className = "formstatus" + (state ? " is-" + state : "");
    if (state === "error") el.setAttribute("role", "alert");
  }

  function firstInvalid(form) {
    var fields = form.querySelectorAll("input, select, textarea");
    for (var i = 0; i < fields.length; i++) {
      var f = fields[i];
      if (f.type === "hidden" || f.classList.contains("hp")) continue;
      if (f.required && !String(f.value).trim()) {
        return { field: f, message: "Fill in every field marked with an asterisk. Start with " + label(f) + "." };
      }
      if (f.type === "email" && f.value && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(f.value)) {
        return { field: f, message: "That email address does not look right. Check " + label(f) + "." };
      }
      if (f.type === "tel" && f.value && f.value.replace(/[^0-9]/g, "").length < 8) {
        return { field: f, message: "That phone number looks too short. Check " + label(f) + "." };
      }
      if (f.type === "file" && f.files && f.files.length) {
        var total = 0;
        for (var j = 0; j < f.files.length; j++) total += f.files[j].size;
        if (total > RD_MAX_UPLOAD_MB * 1024 * 1024) {
          return { field: f, message: "Attachments come to more than " + RD_MAX_UPLOAD_MB + " MB. Send the largest ones by email after you submit." };
        }
      }
    }
    return null;
  }

  function label(field) {
    var l = field.form.querySelector('label[for="' + field.id + '"]');
    return l ? l.textContent.replace("*", "").trim().toLowerCase() : "that field";
  }

  function send(form) {
    var data = new FormData(form);
    data.append("_subject", form.getAttribute("data-subject") || "Website enquiry");
    data.append("_page", window.location.pathname);

    return fetch(RD_FORM_ENDPOINT, {
      method: "POST",
      body: data,
      headers: { Accept: "application/json" }
    }).then(function (res) {
      if (!res.ok) throw new Error("Bad response " + res.status);
      return res;
    });
  }

  function track(name) {
    if (typeof window.gtag === "function") window.gtag("event", name);
  }

  function bind(form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();

      if (form.querySelector('input[name="_gotcha"]') && form.querySelector('input[name="_gotcha"]').value) return;

      var problem = firstInvalid(form);
      if (problem) {
        status(form, problem.message, "error");
        problem.field.focus();
        return;
      }

      if (!RD_FORM_ENDPOINT) {
        status(form, "This form is not connected yet. Call us on the number at the top of the page and we will take the details.", "error");
        return;
      }

      var button = form.querySelector('button[type="submit"]');
      var original = button ? button.textContent : "";
      if (button) { button.disabled = true; button.textContent = "Sending\u2026"; }
      status(form, "Sending\u2026", "busy");

      send(form).then(function () {
        track(form.id === "claim-form" ? "claim_referral" : "capability_statement_request");
        window.location.href = form.getAttribute("data-redirect");
      }).catch(function () {
        if (button) { button.disabled = false; button.textContent = original; }
        status(form, "That did not send. Try again, or email the details through \u2014 the address is in the footer.", "error");
      });
    });
  }

  ["claim-form", "cap-form"].forEach(function (id) {
    var f = document.getElementById(id);
    if (f) bind(f);
  });

})();
