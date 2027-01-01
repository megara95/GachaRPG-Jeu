// Le choix de langue des pages légales reste sur l’appareil.
(function () {
  const COMMUN = {
    it: {"f_privacy": "Informativa sulla privacy", "f_terms": "Condizioni d’uso e di vendita", "f_delete": "Elimina il mio account", "f_legal": "Note legali", "retour": "Torna alla home"},
    id: {"f_privacy": "Kebijakan privasi", "f_terms": "Ketentuan penggunaan dan penjualan", "f_delete": "Hapus akun saya", "f_legal": "Pemberitahuan hukum", "retour": "Kembali ke beranda"},
    tr: {"f_privacy": "Gizlilik politikası", "f_terms": "Kullanım ve satış koşulları", "f_delete": "Hesabımı sil", "f_legal": "Yasal bildirim", "retour": "Ana sayfaya dön"},
    pl: {"f_privacy": "Polityka prywatności", "f_terms": "Warunki korzystania i sprzedaży", "f_delete": "Usuń moje konto", "f_legal": "Informacje prawne", "retour": "Wróć na stronę główną"},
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
  const connues = ["fr", ...Object.keys(COMMUN)], appareil = (navigator.language || "fr").slice(0, 2);
  const demandee = new URLSearchParams(location.search).get("lang");
  langue(connues.includes(demandee) ? demandee : connues.includes(choix) ? choix : connues.includes(appareil) ? appareil : "en");
})();
