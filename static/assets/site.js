(() => {
  const toggle = document.querySelector("[data-theme-toggle]");
  const applyTheme = (theme) => {
    document.documentElement.dataset.theme = theme;
    toggle.textContent = theme === "light" ? "Dark mode" : "Light mode";
  };
  let theme = "dark";
  try {
    if (localStorage.getItem("dry-run-theme") === "light") theme = "light";
  } catch {}
  applyTheme(theme);
  toggle.hidden = false;
  toggle.addEventListener("click", () => {
    const next =
      document.documentElement.dataset.theme === "light" ? "dark" : "light";
    applyTheme(next);
    try {
      localStorage.setItem("dry-run-theme", next);
    } catch {}
  });
  const copy = document.querySelector("[data-copy]");
  if (copy && navigator.clipboard) {
    copy.hidden = false;
    copy.addEventListener("click", async () => {
      const status = document.querySelector(".copy-status");
      try {
        await navigator.clipboard.writeText(copy.dataset.copy);
        status.textContent = "Link copied.";
      } catch {
        status.textContent = "Copy the address from your browser instead.";
      }
    });
  }
})();

(() => {
  const choices = [...document.querySelectorAll("[data-random] a[data-track]")];
  if (!choices.length) return;
  const except = new URLSearchParams(location.search).get("except");
  const others = choices.filter((link) => link.dataset.track !== except);
  const pool = others.length ? others : choices;
  location.replace(pool[Math.floor(Math.random() * pool.length)].href);
})();
