/* BHUMI EAIMS - Client-side helpers */
(function () {
    "use strict";

    // Attach CSRF token to any custom fetch/htmx requests.
    const csrf = document.querySelector('meta[name="csrf-token"]')?.content;
    if (csrf && window.htmx) {
        window.htmx.on("htmx:configRequest", (evt) => {
            evt.detail.headers["X-CSRFToken"] = csrf;
        });
    }

    // Auto-dismiss non-error alerts after 4.5s
    document.querySelectorAll(".alert").forEach((el) => {
        if (!el.classList.contains("alert-error") &&
            !el.classList.contains("alert-danger")) {
            setTimeout(() => {
                el.style.transition = "opacity .35s ease";
                el.style.opacity = "0";
                setTimeout(() => el.remove(), 400);
            }, 4500);
        }
    });

    // Confirm before destructive actions
    document.querySelectorAll("[data-confirm]").forEach((el) => {
        el.addEventListener("click", (e) => {
            if (!confirm(el.dataset.confirm)) e.preventDefault();
        });
    });
})();
