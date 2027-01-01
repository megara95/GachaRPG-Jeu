// Langue du site : boutons FR / EN / ES / DE, choix gardé sur l'appareil (aucun envoi).
// Textes courts : le français est dans la page (data-t), l'anglais, l'espagnol et l'allemand viennent de COMMUN et du T de la page.
// Textes longs (pages légales) : un bloc par langue (data-l) ; sans JavaScript, les quatre blocs se suivent.
(function () {
  const COMMUN = {
    en: {
      f_privacy: "Privacy policy", f_terms: "Terms of use and sale",
      f_delete: "Delete my account", f_legal: "Legal notice", retour: "Back to the home page"
    },
    es: {
      f_privacy: "Política de privacidad", f_terms: "Condiciones de uso y venta",
      f_delete: "Eliminar mi cuenta", f_legal: "Aviso legal", retour: "Volver a la página de inicio"
    },
    de: {
      f_privacy: "Datenschutzerklärung", f_terms: "Nutzungs- und Verkaufsbedingungen",
      f_delete: "Mein Konto löschen", f_legal: "Impressum", retour: "Zurück zur Startseite"
    }
  };
  const page = typeof T === "undefined" ? {} : T;
  const textes = document.querySelectorAll("[data-t]");
  const fr = {};
  textes.forEach(e => { fr[e.dataset.t] = e.textContent; });
  const desc = document.querySelector('meta[name="description"]');
  const titreFr = document.title, descFr = desc && desc.content;

  const liens = document.querySelectorAll('a[href^="../"]');
  function langue(l) {
    const dico = Object.assign({}, COMMUN[l], page[l]);
    textes.forEach(e => { e.textContent = dico[e.dataset.t] || fr[e.dataset.t]; });
    document.querySelectorAll("[data-l]").forEach(e => { e.hidden = e.dataset.l !== l; });
    document.documentElement.lang = l;
    liens.forEach(a => {
      const url = new URL(a.href);
      if (a.matches('.marque, [data-t="retour"]')) {
        a.href = l === "fr" ? "/" : "/" + l + "/";
      } else {
        url.searchParams.set("lang", l);
        a.href = url.href;
      }
    });
    // captures dans la langue choisie, puis la page ajuste sa vitrine
    document.querySelectorAll("img[data-cap]").forEach(i => { i.src = "img/cap/" + l + "/" + ("mini" in i.dataset ? "mini/" : "") + i.dataset.cap + ".jpg"; });
    document.dispatchEvent(new Event("langue"));
    const h1 = document.querySelector("[data-l]:not([hidden]) h1");
    document.title = h1 ? h1.textContent + " — Herofall: Legends" : dico.titre || titreFr;
    if (desc) desc.content = dico.desc || descFr;
    document.querySelectorAll("[data-lang]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.lang === l)));
    try { localStorage.setItem("langue", l); } catch (e) {}
  }
  document.querySelectorAll("[data-lang]").forEach(b => b.addEventListener("click", () => langue(b.dataset.lang)));

  let choix = null;
  try { choix = localStorage.getItem("langue"); } catch (e) {}
  const connues = ["fr", "en", "es", "de"], appareil = (navigator.language || "fr").slice(0, 2);
  const demandee = new URLSearchParams(location.search).get("lang");
  langue(connues.includes(demandee) ? demandee : connues.includes(choix) ? choix : connues.includes(appareil) ? appareil : "en");
})();
