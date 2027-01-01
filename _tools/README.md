# Édition du site Herofall

Les fichiers HTML à la racine et dans les répertoires localisés sont prêts pour GitHub Pages. Le domaine reste défini dans CNAME. Le français occupe la racine. Les sept autres langues sont accessibles sous /en/, /es/, /de/, /it/, /id/, /tr/ et /pl/.

## Mettre à jour les contenus

Modifier home.tpl et home.json pour la présentation, pages.txt pour les adresses et les métadonnées et guides.txt pour les conseils. Les langues se suivent dans l’ordre FR, EN, ES, DE, IT, ID, TR, PL. Les fiches de héros sont générées à partir des données et traductions du jeu. Les illustrations proviennent des ressources du projet. Les informations juridiques restent éditées dans les quatre pages existantes.

Après une modification des récompenses, des règles de combat ou du calendrier, relire les guides et vérifier les données chiffrées. Le calendrier calcule les périodes avec l’horloge de l’appareil et la rotation de la version utilisée pour générer le site. Il ne consulte pas le serveur. Le changement de période est testé à 23 h UTC.

## Compteurs du wiki

Le générateur lit le catalogue du jeu, ses traductions et les portraits de la version choisie. Il applique la règle du Portail pour les exclusivités, y compris le héros final de l’histoire. Les compteurs de l’accueil, les titres et métadonnées, les filtres du wiki, le guide des invocations et le texte de presse utilisent ces mêmes données. Aucun total de héros à modifier à la main.

Générer depuis la version publiée du jeu. Avant de mettre en ligne, vérifier les huit langues avec check.py. Le contrôle compare les identifiants des fiches, les catégories d’invocation et les chiffres annoncés sur le site.

## Générer et tester

Python 3.10+ avec beautifulsoup4. Les tests de navigateur demandent aussi playwright et Chromium. CHROMIUM peut désigner un exécutable local.

```sh
python _tools/build.py ../GachaRPG
python _tools/check.py
python _tools/check.py offline
python _tools/preview.py ../Herofall-apercu
```

Pour présenter de nouveaux héros avant leur sortie, ajouter `--preview` à la commande de génération. Le bandeau de disponibilité disparaît à la prochaine génération normale. Conserver dans `_tools/version.txt` le tag de la dernière version publiée.

Les huit bandes-annonces sont référencées dans `videos.json`. Pour chaque langue, renseigner l’identifiant YouTube, le libellé du lien et la date de publication. Régénérer le site pour synchroniser l’accueil, la page de presse et les données structurées.

Le dossier de prévisualisation doit être neuf. Son fichier index.html s’ouvre directement dans un navigateur. Seul le contenu du dépôt du site est destiné à la publication. Le dossier de prévisualisation est indépendant.

## Matomo Cloud

Le fichier `audience.js` est commun aux pages générées et aux quatre pages légales. Seule l’origine HTTPS de production active la mesure. Le site 20 utilise Matomo sans bandeau, sans cookie de suivi ni détection des caractéristiques du navigateur. Le navigateur conserve le refus pendant 180 jours. Le bouton du pied de page permet de le modifier.

`python _tools/check_audience.py` teste le droit d’opposition, les traductions, les pages vues et le lien Google Play avec Chromium. Le test charge le vrai script du CDN et intercepte les requêtes vers le collecteur pour ne pas gonfler les statistiques.

## Après la mise en ligne

Contrôler le sitemap à https://herofall.net/sitemap.xml puis l’envoyer dans Search Console si la propriété est vérifiée. Suivre les impressions, clics et requêtes des guides par langue. Comparer les périodes de 28 jours et distinguer les recherches portant sur le nom du jeu des recherches sur ses héros.
