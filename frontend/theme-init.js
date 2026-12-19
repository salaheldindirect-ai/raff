try {
  var savedScheme = localStorage.getItem("color-scheme");
  var metaEl = document.querySelector('meta[name="color-scheme"]');
  if (metaEl) metaEl.content = savedScheme || "light dark";
  var savedPalette = localStorage.getItem("raff-palette") || localStorage.getItem("sv-palette");
  if (savedPalette === "sage" || savedPalette === "linen") {
    document.documentElement.dataset.palette = savedPalette;
  }
  var savedLang = localStorage.getItem("raff-lang") || localStorage.getItem("sv-lang");
  if (savedLang === "en") {
    document.documentElement.lang = "en";
    document.documentElement.dir = "ltr";
  }
} catch (e) {}
