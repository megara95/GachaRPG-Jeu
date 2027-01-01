<header class="haut">
  <a class="marque" href="./"><img src="favicon.png" alt="" width="64" height="64">Herofall: Legends</a>
  <nav class="menu" aria-label="Sections">
    <a href="#jeu" data-t="m_jeu">Le jeu</a>
    <a href="#heros" data-t="m_heros">Héros</a>
    <a href="#images" data-t="m_images">Images</a>
  </nav>
  <div class="langues" role="group" aria-label="Langue / Language / Idioma / Sprache">
    <button type="button" data-lang="fr" aria-pressed="true">FR</button>
    <button type="button" data-lang="en" aria-pressed="false">EN</button>
    <button type="button" data-lang="es" aria-pressed="false">ES</button>
    <button type="button" data-lang="de" aria-pressed="false">DE</button>
  </div>
</header>

<main>
  <section class="scene">
    <div class="braises" aria-hidden="true"><i style="--x:60;--t:5;--d:17;--r:4;--v:-1"></i><i style="--x:90;--t:5;--d:10;--r:0;--v:1"></i><i style="--x:63;--t:5;--d:12;--r:6;--v:5"></i><i style="--x:90;--t:5;--d:17;--r:15;--v:0"></i><i style="--x:49;--t:3;--d:19;--r:4;--v:2"></i><i style="--x:79;--t:2;--d:19;--r:2;--v:-4"></i><i style="--x:35;--t:3;--d:9;--r:8;--v:1"></i><i style="--x:79;--t:4;--d:15;--r:18;--v:1"></i><i style="--x:47;--t:3;--d:10;--r:1;--v:-4"></i><i style="--x:93;--t:3;--d:13;--r:13;--v:6"></i><i style="--x:68;--t:4;--d:17;--r:12;--v:3"></i><i style="--x:74;--t:5;--d:18;--r:13;--v:3"></i><i style="--x:59;--t:3;--d:19;--r:0;--v:-2"></i><i style="--x:50;--t:3;--d:17;--r:18;--v:3"></i><i style="--x:43;--t:3;--d:19;--r:18;--v:-2"></i><i style="--x:66;--t:2;--d:10;--r:15;--v:4"></i></div>
    <div class="scene-texte">
      <h1><img src="img/logo-titre.png" width="820" height="249" alt="Herofall: Legends"></h1>
      <p class="phrase" data-t="phrase">Brisez les Sceaux. Ralliez les héros. Écrivez votre légende.</p>
      <p class="suite" data-t="suite">Le RPG de collection au tour par tour, sur Android.</p>
      <div class="boutons"><a class="bouton" href="https://play.google.com/store/apps/details?id=fr.ixelia.herofall"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M5 3.2v17.6c0 .8.9 1.3 1.6.9l15-8.8c.7-.4.7-1.4 0-1.8l-15-8.8C5.9 1.9 5 2.4 5 3.2z"/></svg><span><small data-t="play_p">Disponible sur</small><b>Google Play</b></span></a></div>
      <ul class="gages">
        <li data-t="g1">Gratuit</li>
        <li data-t="g2">Sans publicité</li>
        <li data-t="g3">Français, anglais, espagnol, allemand</li>
      </ul>
    </div>
  </section>

  <section class="chiffres" aria-label="Herofall: Legends">
    <dl>
      <div><dt data-t="n1">héros</dt><dd data-count="total">{total}</dd></div>
      <div><dt data-t="n2">factions</dt><dd data-count="factions">{factions}</dd></div>
      <div><dt data-t="n3">éléments</dt><dd data-count="elements">{elements}</dd></div>
      <div><dt data-t="n4">langues</dt><dd data-count="languages">{languages}</dd></div>
    </dl>
  </section>

  <section id="jeu" class="large" aria-labelledby="t-atouts">
    <span class="surtitre" data-t="s_jeu">Le jeu</span>
    <h2 id="t-atouts" data-t="h_atouts">Ce qui vous attend</h2>
    <div class="filet" aria-hidden="true"><i></i></div>
    <ul class="atouts">
      <li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 19h18M4.5 16 3 7l5.5 4.5L12 5l3.5 6.5L21 7l-1.5 9z"/></svg><h3 data-t="a1t" data-count="summonable">{summonable} héros à invoquer</h3><p data-t="a1p">Brisez des Sceaux pour recruter des héros de 3 à 5 étoiles. Les taux sont affichés avant chaque invocation.</p></li>
      <li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m4 4 9 9M4 4v3M4 4h3M11 15l2-2 2 2-2 2zM15.5 17.5 19 21M20 4l-9 9M20 4v3M20 4h-3M8.5 17.5 5 21"/></svg><h3 data-t="a2t">Des combats au tour par tour</h3><p data-t="a2p">{elements} éléments qui se répondent, des compétences à enchaîner, une équipe à composer selon l'adversaire.</p></li>
      <li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3 20 6v6c0 4.8-3.3 7.8-8 9-4.7-1.2-8-4.2-8-9V6z"/><path d="m9 12 2 2 4-4"/></svg><h3 data-t="a3t">{factions} factions</h3><p data-t="a3p">Chaque faction a ses héros et sa tour à gravir.</p></li>
      <li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 21V9h3V6h3v3h4V6h3v3h3v12zM10 21v-5a2 2 0 0 1 4 0v5"/></svg><h3 data-t="a4t">Des guildes</h3><p data-t="a4p">Boss de clan, guerre de guildes et marché réservé aux membres.</p></li>
      <li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 4h8v5a4 4 0 0 1-8 0zM8 6H4.5c0 2.6 1.4 4 3.7 4M16 6h3.5c0 2.6-1.4 4-3.7 4M12 13v4M8.5 20h7M10 17h4"/></svg><h3 data-t="a5t">Une arène</h3><p data-t="a5p">Affrontez les équipes des autres joueurs et grimpez de ligue en ligue.</p></li>
      <li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 14a4 4 0 0 0 5.660 0l3-3A4 4 0 0 0 13 5.340l-1 1M14 10a4 4 0 0 0-5.660 0l-3 3A4 4 0 0 0 11 18.660l1-1"/></svg><h3 data-t="a6t">Votre progression vous suit</h3><p data-t="a6p">Liez votre compte Google ou une adresse e-mail pour retrouver votre partie sur un autre appareil.</p></li>
    </ul>
  </section>

  <section id="heros" class="heros" aria-labelledby="t-heros">
    <span class="surtitre" data-t="s_heros">Les héros</span>
    <h2 id="t-heros" data-t="h_heros">Une légende derrière chaque Sceau</h2>
    <div class="filet" aria-hidden="true"><i></i></div>
    <p class="chapo" data-t="p_heros">Chevaliers, mages, bêtes et créatures des abysses : chaque héros a son élément, ses compétences et sa place dans une équipe.</p>
    <div class="defile" aria-hidden="true"><div class="piste"><img src="img/heros/aurion.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/drakhar.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/marea.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/vaelor.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/glacia.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/sethis.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/veilla.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/carmin.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/torrent.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/lumen.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/maelis.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/magmare.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/druse.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/fauve.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/aurion.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/drakhar.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/marea.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/vaelor.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/glacia.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/sethis.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/veilla.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/carmin.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/torrent.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/lumen.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/maelis.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/magmare.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/druse.jpg" width="300" height="300" alt="" loading="lazy"><img src="img/heros/fauve.jpg" width="300" height="300" alt="" loading="lazy"></div></div>
  </section>

  <section id="images" class="large" aria-labelledby="t-captures">
    <span class="surtitre" data-t="s_images">Images</span>
    <h2 id="t-captures" data-t="h_captures">Le jeu en images</h2>
    <div class="filet" aria-hidden="true"><i></i></div>
    <figure class="vitrine">
      <img id="grande" data-cap="summon" src="img/cap/fr/summon.jpg" width="1280" height="720" alt="Invocation de dix héros">
      <figcaption id="legende">Invocation de dix héros</figcaption>
    </figure>
    <div class="vignettes" role="group" aria-labelledby="t-captures">
      <button type="button" data-voir="battle" aria-pressed="false"><img data-cap="battle" data-mini src="img/cap/fr/mini/battle.jpg" width="320" height="180" alt="" loading="lazy"><span class="cache" data-t="c2">Un combat de campagne</span></button>
      <button type="button" data-voir="summon" aria-pressed="true"><img data-cap="summon" data-mini src="img/cap/fr/mini/summon.jpg" width="320" height="180" alt="" loading="lazy"><span class="cache" data-t="c1">Invocation de dix héros</span></button>
      <button type="button" data-voir="portal" aria-pressed="false"><img data-cap="portal" data-mini src="img/cap/fr/mini/portal.jpg" width="320" height="180" alt="" loading="lazy"><span class="cache" data-t="c4">Le Portail et ses trois Sceaux, taux affichés</span></button>
      <button type="button" data-voir="boss_fight" aria-pressed="false"><img data-cap="boss_fight" data-mini src="img/cap/fr/mini/boss_fight.jpg" width="320" height="180" alt="" loading="lazy"><span class="cache" data-t="c3">Le Colosse, boss de clan</span></button>
      <button type="button" data-voir="team" aria-pressed="false"><img data-cap="team" data-mini src="img/cap/fr/mini/team.jpg" width="320" height="180" alt="" loading="lazy"><span class="cache" data-t="c7">Composer son équipe</span></button>
      <button type="button" data-voir="index" aria-pressed="false"><img data-cap="index" data-mini src="img/cap/fr/mini/index.jpg" width="320" height="180" alt="" loading="lazy"><span class="cache" data-t="c5">L'index des factions</span></button>
      <button type="button" data-voir="arena" aria-pressed="false"><img data-cap="arena" data-mini src="img/cap/fr/mini/arena.jpg" width="320" height="180" alt="" loading="lazy"><span class="cache" data-t="c6">L'arène et son classement</span></button>
      <button type="button" data-voir="guild_ranking" aria-pressed="false"><img data-cap="guild_ranking" data-mini src="img/cap/fr/mini/guild_ranking.jpg" width="320" height="180" alt="" loading="lazy"><span class="cache" data-t="c8">Le classement des guildes</span></button>
    </div>
    <p class="note" data-t="note_captures">Captures du jeu sur téléphone.</p>
  </section>

  <section class="achats" aria-labelledby="t-achats">
    <div class="large">
      <span class="surtitre" data-t="s_achats">Nos engagements</span>
      <h2 id="t-achats" data-t="h_achats">Gratuit, avec des achats facultatifs</h2>
      <div class="filet" aria-hidden="true"><i></i></div>
      <p data-t="achats">Herofall: Legends se joue gratuitement. Le jeu propose des achats facultatifs, dont des objets aléatoires (les invocations). Les probabilités d'obtention sont affichées dans le jeu avant chaque invocation, et aucune publicité n'est diffusée.</p>
      <ul class="promesses">
        <li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 5 5 19"/><circle cx="7" cy="7" r="2.5"/><circle cx="17" cy="17" r="2.5"/></svg><span data-t="e1">Taux affichés avant chaque invocation</span></li>
        <li><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="m5.6 5.6 12.8 12.8"/></svg><span data-t="e2">Aucune publicité, aucun traceur publicitaire</span></li>
        <li><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg><span data-t="e3">Compte supprimable depuis le jeu</span></li>
      </ul>
    </div>
  </section>

  <section class="appel" aria-labelledby="t-appel">
    <img src="img/icone.jpg" width="192" height="192" alt="">
    <h2 id="t-appel" data-t="h_appel">Les Sceaux n'attendent que vous</h2>
    <p data-t="p_appel">Herofall: Legends est disponible sur Google Play.</p>
    <div class="boutons"><a class="bouton" href="https://play.google.com/store/apps/details?id=fr.ixelia.herofall"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M5 3.2v17.6c0 .8.9 1.3 1.6.9l15-8.8c.7-.4.7-1.4 0-1.8l-15-8.8C5.9 1.9 5 2.4 5 3.2z"/></svg><span><small data-t="play_p">Disponible sur</small><b>Google Play</b></span></a></div>
  </section>
</main>

<footer class="pied">
  <nav aria-label="Pages légales">
    <a href="privacy/" data-t="f_privacy">Politique de confidentialité</a>
    <a href="terms/" data-t="f_terms">Conditions d'utilisation et de vente</a>
    <a href="delete-account/" data-t="f_delete">Supprimer mon compte</a>
    <a href="legal/" data-t="f_legal">Mentions légales</a>
  </nav>
  <p><span data-t="f_support">Une question, un souci dans le jeu ? Écrivez-nous :</span> <a href="mailto:contact@herofall.net">contact@herofall.net</a></p>
  <p>© 2026 IXELIA</p>
</footer>
