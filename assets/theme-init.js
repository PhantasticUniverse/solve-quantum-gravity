(() => {
  try {
    const t = window.localStorage.getItem("sqg-theme");
    if (t === "light" || t === "dark") {
      document.documentElement.dataset.theme = t;
      const m = document.querySelector('meta[name="color-scheme"]');
      if (m) m.content = t;
    }
  } catch (_) {}
})();
