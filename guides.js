// Les langues et les fiches sont accessibles sans JavaScript.
const locale = document.documentElement.lang;
try { localStorage.setItem("langue", locale); } catch {}
const viewer = document.querySelector("#grande");
const choices = document.querySelectorAll("[data-voir]");
for (const button of choices) {
  button.addEventListener("click", () => {
    for (const other of choices) other.setAttribute("aria-pressed", String(other === button));
    viewer.src = button.querySelector("img").src.replace("/mini/", "/");
    viewer.alt = document.querySelector("#legende").textContent = button.querySelector("span").textContent;
  });
}

const form = document.querySelector("#filters");
if (form) {
  const roster = document.querySelector("#roster");
  const normalize = s => s.normalize("NFD").replace(/\p{M}/gu, "").toLowerCase().trim();
  const heroes = Array.from(roster.children, card => ({
    card, text: normalize(card.querySelector("strong").textContent + " " +
      Array.from(card.querySelectorAll(".sheet p"), p => p.textContent).join(" "))
  }));
  let order = "";
  function apply() {
    const {query, sort, ...criteria} = Object.fromEntries(new FormData(form));
    const q = normalize(query);
    let count = 0;
    for (const {card, text} of heroes) {
      card.hidden = !text.includes(q) ||
        Object.entries(criteria).some(([key, value]) => value && value !== card.dataset[key]);
      if (!card.hidden) count++;
    }
    form.querySelector("output").textContent = count + " / " + heroes.length;
    if (sort !== order) {
      const results = [...heroes];
      if (sort) results.sort((a,b) => b.card.dataset[sort] - a.card.dataset[sort]);
      roster.append(...results.map(row => row.card));
      order = sort;
    }
  }
  function reveal() {
    const card = document.getElementById(location.hash.slice(1));
    if (card?.parentElement !== roster) return;
    if (card.hidden) { form.reset(); apply(); }
    card.open = true;
    card.scrollIntoView({block:"start",behavior:"instant"});
  }
  form.hidden = false;
  form.addEventListener("submit", event => event.preventDefault());
  form.addEventListener("input", apply);
  form.addEventListener("reset", () => queueMicrotask(apply));
  window.addEventListener("hashchange", reveal);
  for (const a of document.querySelectorAll(".langues a")) {
    a.addEventListener("click", () => {
      if (document.getElementById(location.hash.slice(1))?.parentElement === roster) a.hash = location.hash;
    });
  }
  apply();
  reveal();
}

// Les dates sont calculées sur l’appareil, sans requête vers le serveur du jeu.
const events = document.querySelector("#events");
if (events) {
  const names = Array.from(events.querySelectorAll("li"), li => li.textContent);
  const start = Number(events.dataset.start);
  const duration = Number(events.dataset.period);
  const fmt = new Intl.DateTimeFormat(locale, {day:"numeric",month:"short",hour:"2-digit",minute:"2-digit"});
  function renderSchedule() {
    const current = Math.floor((Date.now() / 1000 - start) / duration);
    const rows = [];
    for (let i=0; i<5; i++) {
      const n = current+i;
      const row=document.createElement("section");
      const time=document.createElement("strong");
      const begin=(start+n*duration)*1000;
      time.textContent = (i ? "" : events.dataset.now + " · ") +
        fmt.format(begin) + " → " + fmt.format(begin + duration*1000);
      row.append(time);
      for (const slot of [0,1]) {
        const name = document.createElement("span");
        const index = ((2*n+slot)%names.length + names.length)%names.length;
        name.textContent = names[index];
        row.append(name);
      }
      rows.push(row);
    }
    events.replaceChildren(...rows);
  }
  renderSchedule();
  document.addEventListener("visibilitychange", () => { if (!document.hidden) renderSchedule(); });
  setInterval(renderSchedule, 60000);
}
