document.addEventListener("DOMContentLoaded", function () {
  // ---------- Loader ----------
  var loader = document.getElementById("page-loader");
  if (loader) setTimeout(function () { loader.classList.add("hidden"); }, 200);

  // ---------- Dark / Light mode ----------
  var root = document.documentElement;
  var savedTheme = localStorage.getItem("mojiza-theme") || "light";
  applyTheme(savedTheme);

  document.querySelectorAll(".theme-toggle").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var current = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      applyTheme(current);
      localStorage.setItem("mojiza-theme", current);
    });
  });

  function applyTheme(theme) {
    root.setAttribute("data-theme", theme);
    // Bootstrap 5'ning o'zining ichki dark-mode komponentlari (jadval,
    // alert, modal va h.k.) faqat shu atribut orqali yoqiladi — aks holda
    // jadvallar bizning mavzuimizdan qat'i nazar hamisha och (light)
    // ko'rinishda qolib ketadi.
    root.setAttribute("data-bs-theme", theme);
    updateThemeIcon(theme);
  }

  function updateThemeIcon(theme) {
    document.querySelectorAll(".theme-toggle i").forEach(function (icon) {
      icon.className = theme === "dark" ? "bi bi-sun" : "bi bi-moon-stars";
    });
  }

  // ---------- Password show/hide ----------
  document.querySelectorAll(".toggle-password").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var targetId = btn.getAttribute("data-target");
      var input = document.getElementById(targetId);
      if (!input) return;
      if (input.type === "password") {
        input.type = "text";
        btn.querySelector("i").className = "bi bi-eye-slash";
      } else {
        input.type = "password";
        btn.querySelector("i").className = "bi bi-eye";
      }
    });
  });

  // ---------- Sidebar toggle (mobile) ----------
  var sidebarToggle = document.querySelector(".sidebar-toggle-btn");
  var sidebar = document.querySelector(".sidebar");
  var sidebarBackdrop = document.querySelector(".sidebar-backdrop");

  function closeSidebar() {
    if (sidebar) sidebar.classList.remove("open");
    if (sidebarBackdrop) sidebarBackdrop.classList.remove("open");
  }

  if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener("click", function () {
      sidebar.classList.toggle("open");
      if (sidebarBackdrop) sidebarBackdrop.classList.toggle("open");
    });
  }
  if (sidebarBackdrop) {
    sidebarBackdrop.addEventListener("click", closeSidebar);
  }
  if (sidebar) {
    sidebar.querySelectorAll(".nav-link").forEach(function (link) {
      link.addEventListener("click", closeSidebar);
    });
  }

  // ---------- O'chirishni tasdiqlash modali (umumiy) ----------
  var deleteModalEl = document.getElementById("deleteConfirmModal");
  if (deleteModalEl && window.bootstrap) {
    var deleteModal = new bootstrap.Modal(deleteModalEl);
    var deleteForm = document.getElementById("deleteConfirmForm");
    var deleteNameSpan = document.getElementById("deleteConfirmName");

    document.querySelectorAll(".btn-delete-trigger").forEach(function (btn) {
      btn.addEventListener("click", function () {
        deleteForm.setAttribute("action", btn.dataset.deleteUrl);
        deleteNameSpan.textContent = btn.dataset.name || "";
        deleteModal.show();
      });
    });
  }
});
