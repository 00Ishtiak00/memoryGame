/* Dark / light mode toggle (no localStorage dependency required at runtime) */
(function () {
  const html = document.documentElement;
  const btn = document.getElementById("themeToggle");
  const stored = (function () { try { return localStorage.getItem("theme"); } catch (e) { return null; } })();
  if (stored) html.setAttribute("data-bs-theme", stored);

  function setIcon() {
    if (!btn) return;
    const dark = html.getAttribute("data-bs-theme") === "dark";
    btn.innerHTML = dark
      ? '<i class="bi bi-sun-fill"></i>'
      : '<i class="bi bi-moon-stars-fill"></i>';
  }
  setIcon();

  if (btn) {
    btn.addEventListener("click", () => {
      const next = html.getAttribute("data-bs-theme") === "dark" ? "light" : "dark";
      html.setAttribute("data-bs-theme", next);
      try { localStorage.setItem("theme", next); } catch (e) {}
      setIcon();
    });
  }
})();
