// Suivi limité au site publié. Les aperçus locaux ne contactent pas Matomo.
(() => {
  if (location.origin !== "https://herofall.net") return;

  const key = "herofall.audience.v1";
  const labels = {
    fr: ["Désactiver la mesure d’audience", "Activer la mesure d’audience"],
    en: ["Disable analytics", "Enable analytics"],
    es: ["Desactivar la medición de audiencia", "Activar la medición de audiencia"],
    it: ["Disattiva le statistiche", "Attiva le statistiche"],
    id: ["Nonaktifkan analitik", "Aktifkan analitik"],
    tr: ["Analizi kapat", "Analizi aç"],
    pl: ["Wyłącz statystyki", "Włącz statystyki"],
    de: ["Besucherstatistik deaktivieren", "Besucherstatistik aktivieren"]
  };

  function enabled() {
    try {
      // Respecter aussi les refus déjà enregistrés par la version précédente.
      const saved = JSON.parse(localStorage.getItem(key));
      return !(saved?.allowed === false && saved.until > Date.now());
    } catch { return false; }
  }

  const tracking = enabled();
  const links = document.querySelector(".pied nav");
  const button = document.createElement("button");
  button.type = "button";
  button.className = "audience-manage";
  links.append(button);

  function translate() {
    const t = labels[document.documentElement.lang] || labels.fr;
    button.textContent = t[tracking ? 0 : 1];
  }
  translate();
  document.addEventListener("langue", translate);

  button.onclick = () => {
    try {
      localStorage.setItem(key, JSON.stringify({allowed: !tracking, until: Date.now() + 180 * 86400000}));
    } catch {
      button.disabled = true;
      return;
    }
    location.reload();
  };
  function refresh() {
    if (enabled() !== tracking) location.reload();
  }
  window.addEventListener("storage", event => {
    if (event.key === key || event.key === null) refresh();
  });
  window.addEventListener("pageshow", event => { if (event.persisted) refresh(); });
  if (!tracking) return;

  const queue = window._paq = window._paq || [];
  queue.push(["disableCookies"]);
  queue.push(["disableBrowserFeatureDetection"]);
  queue.push(["setTrackerUrl", "https://ixelia.matomo.cloud/matomo.php"]);
  queue.push(["setSiteId", "20"]);
  queue.push(["setCustomUrl", location.origin + location.pathname]);
  if (document.referrer) {
    try { queue.push(["setReferrerUrl", new URL(document.referrer).origin]); } catch {}
  }
  queue.push(["trackPageView"]);
  queue.push(["enableLinkTracking"]);
  const script = document.createElement("script");
  script.async = true;
  script.referrerPolicy = "no-referrer";
  script.src = "https://cdn.matomo.cloud/ixelia.matomo.cloud/matomo.js";
  document.head.append(script);
})();
