// Mesure du site uniquement. Les aperçus locaux ne contactent jamais Matomo.
(() => {
  if (location.origin !== "https://herofall.net") return;

  const key = "herofall.audience.v1";
  const labels = {
    fr: ["Mesure d’audience", "Autorisez-vous IXELIA à utiliser Matomo Cloud pour mesurer les pages consultées, les téléchargements et les clics vers d’autres sites, sans cookie de suivi ?", "En savoir plus", "Refuser", "Accepter", "Gérer la mesure d’audience"],
    en: ["Site analytics", "May IXELIA use Matomo Cloud to measure page views, downloads and clicks to other sites without tracking cookies?", "Learn more", "Decline", "Accept", "Manage analytics"],
    es: ["Medición de audiencia", "¿Permites que IXELIA use Matomo Cloud para medir las páginas vistas, las descargas y los clics hacia otros sitios sin cookies de seguimiento?", "Más información", "Rechazar", "Aceptar", "Gestionar la medición de audiencia"],
    de: ["Besucherstatistik", "Darf IXELIA mit Matomo Cloud Seitenaufrufe, Downloads und Klicks auf externe Links ohne Tracking-Cookies messen?", "Mehr erfahren", "Ablehnen", "Zustimmen", "Besucherstatistik verwalten"]
  };

  function readChoice() {
    try {
      const saved = JSON.parse(localStorage.getItem(key));
      if (saved?.until > Date.now() && typeof saved.allowed === "boolean") return saved.allowed;
    } catch { /* Stockage indisponible ou choix illisible. */ }
    return null;
  }

  let choice = readChoice();
  let script;
  function syncTracker() {
    if (choice !== true) {
      // Retirer aussi les écouteurs de clics et les requêtes en attente du traceur.
      if (script) {
        window._paq.push(["requireConsent"]);
        location.reload();
      }
      return;
    }
    if (script) return;
    const queue = window._paq = window._paq || [];
    queue.push(["disableCookies"]);
    queue.push(["setTrackerUrl", "https://ixelia.matomo.cloud/matomo.php"]);
    queue.push(["setSiteId", "20"]);
    script = document.createElement("script");
    script.async = true;
    script.src = "https://cdn.matomo.cloud/ixelia.matomo.cloud/matomo.js";
    script.onload = () => {
      if (choice !== true) return;
      window._paq.push(["trackPageView"]);
      window._paq.push(["enableLinkTracking"]);
    };
    document.head.append(script);
  }

  const panel = document.createElement("aside");
  panel.className = "audience";
  panel.setAttribute("aria-labelledby", "audience-title");
  panel.innerHTML = `<div><strong id="audience-title"></strong>
    <p><span></span> <a></a></p></div>
    <div class="audience-actions"><button type="button" value="no"></button>
    <button type="button" value="yes"></button></div>`;
  const manage = document.createElement("button");
  manage.type = "button";
  manage.className = "audience-manage";
  const footer = document.querySelector(".pied nav");
  footer.append(manage);
  const [reject, accept] = panel.querySelectorAll("button");
  function translate() {
    const lang = document.documentElement.lang;
    const t = labels[lang] || labels.fr;
    panel.querySelector("strong").textContent = t[0];
    panel.querySelector("span").textContent = t[1];
    const info = panel.querySelector("a");
    info.textContent = t[2];
    info.href = "/privacy/?lang=" + lang + "#matomo-" + lang;
    reject.textContent = t[3];
    accept.textContent = t[4];
    manage.textContent = t[5];
  }
  translate();
  document.addEventListener("langue", translate);

  function showChoice() {
    panel.remove();
    if (choice === null) document.querySelector(".haut").after(panel);
    syncTracker();
  }
  function save(allowed) {
    choice = allowed;
    try {
      localStorage.setItem(key, JSON.stringify({allowed, until: Date.now() + 180 * 86400000}));
    } catch { /* Le choix ne vaut que pour la page en cours. */ }
    showChoice();
  }
  reject.onclick = () => save(false);
  accept.onclick = () => save(true);
  manage.onclick = () => {
    footer.before(panel);
    reject.focus({preventScroll: true});
    panel.scrollIntoView({block: "center"});
  };
  function refresh() {
    choice = readChoice();
    showChoice();
  }
  window.addEventListener("storage", event => {
    if (event.key === key || event.key === null) refresh();
  });
  window.addEventListener("pageshow", event => { if (event.persisted) refresh(); });
  showChoice();
})();
