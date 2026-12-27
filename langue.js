// Langue du site : boutons FR / EN / ES, choix gardé sur l'appareil (aucun envoi).
// Textes courts : le français est dans la page (data-t), l'anglais et l'espagnol viennent de COMMUN et du T de la page.
// Textes longs (pages légales) : un bloc par langue (data-l) ; sans JavaScript, les trois blocs se suivent.
(function () {
  const COMMUN = {
    en: {
      f_privacy: "Privacy policy", f_terms: "Terms of use and sale",
      f_delete: "Delete my account", f_legal: "Legal notice", retour: "Back to the home page"
    },
    es: {
      f_privacy: "Política de privacidad", f_terms: "Condiciones de uso y venta",
      f_delete: "Eliminar mi cuenta", f_legal: "Aviso legal", retour: "Volver a la página de inicio"
    }
  };
  const page = typeof T === "undefined" ? {} : T;
  const textes = document.querySelectorAll("[data-t]");
  const fr = {};
  textes.forEach(e => { fr[e.dataset.t] = e.textContent; });
  const desc = document.querySelector('meta[name="description"]');
  const titreFr = document.title, descFr = desc && desc.content;

  function langue(l) {
    const dico = Object.assign({}, COMMUN[l], page[l]);
    textes.forEach(e => { e.textContent = dico[e.dataset.t] || fr[e.dataset.t]; });
    document.querySelectorAll("[data-l]").forEach(e => { e.hidden = e.dataset.l !== l; });
    document.querySelectorAll("figure img").forEach(i => { i.alt = i.closest("figure").querySelector("figcaption").textContent; });
    document.documentElement.lang = l;
    const h1 = document.querySelector("[data-l]:not([hidden]) h1");
    document.title = h1 ? h1.textContent + " — Herofall: Legends" : dico.titre || titreFr;
    if (desc) desc.content = dico.desc || descFr;
    document.querySelectorAll("[data-lang]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.lang === l)));
    try { localStorage.setItem("langue", l); } catch (e) {}
  }
  document.querySelectorAll("[data-lang]").forEach(b => b.addEventListener("click", () => langue(b.dataset.lang)));

  let choix = null;
  try { choix = localStorage.getItem("langue"); } catch (e) {}
  const appareil = (navigator.language || "fr").slice(0, 2);
  langue(choix || (["fr", "en", "es"].includes(appareil) ? appareil : "en"));
})();
