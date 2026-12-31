(() => {
  const key = "site-language";
  const homes = { en: "/", pt: "/pt-br/" };
  let saved;
  try { saved = localStorage.getItem(key); } catch (_) {}

  if (location.pathname === homes.en && new URLSearchParams(location.search).get("lang") !== "en") {
    const preferred = (navigator.languages || [navigator.language])[0] || "en";
    const language = saved === "pt" || saved === "en"
      ? saved : preferred.toLowerCase().startsWith("pt") ? "pt" : "en";
    if (language === "pt") {
      location.replace(homes.pt + location.search + location.hash);
    }
  }

  for (const link of document.querySelectorAll(".header-theme-locale a[hreflang]")) {
    const language = link.hreflang.split("-")[0];
    link.addEventListener("click", () => {
      try {
        localStorage.setItem(key, language);
      } catch (_) {
        // Keep the explicit choice when the browser blocks storage.
        if (language === "en" && link.pathname === homes.en) {
          link.search = "?lang=en";
        }
      }
    });
  }
})();
