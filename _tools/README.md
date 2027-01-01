# Édition du site Herofall

Les fichiers HTML à la racine et dans les répertoires localisés sont prêts pour GitHub Pages. Le domaine reste défini dans CNAME. La racine correspond au français et les versions anglaise, espagnole et allemande sont sous /en/, /es/ et /de/.

## Mettre à jour les contenus

Modifier home.tpl et home.json pour la présentation, pages.txt pour les adresses et les métadonnées et guides.txt pour les conseils. Les langues se suivent dans l’ordre FR, EN, ES, DE. Les fiches de héros sont générées à partir des données et traductions du jeu. Les illustrations proviennent des ressources du projet. Les informations juridiques restent éditées dans les quatre pages existantes.

Après une modification des récompenses, des règles de combat ou du calendrier, relire les guides et vérifier les données chiffrées. Le calendrier calcule les périodes avec l’horloge de l’appareil et la rotation de la version utilisée pour générer le site. Il ne consulte pas le serveur. Le changement de période est testé à 23 h UTC.

## Générer et tester

Python 3.10+ avec beautifulsoup4. Les tests de navigateur demandent aussi playwright et Chromium. CHROMIUM peut désigner un exécutable local.

```sh
python _tools/build.py ../GachaRPG
python _tools/check.py
python _tools/check.py offline
python _tools/preview.py ../Herofall-apercu
```

Le dossier de prévisualisation doit être neuf. Son fichier index.html s’ouvre directement dans un navigateur. Seul le contenu du dépôt du site est destiné à la publication. Le dossier de prévisualisation est indépendant.

## Après la mise en ligne

Contrôler le sitemap à https://herofall.net/sitemap.xml puis l’envoyer dans Search Console si la propriété est vérifiée. Suivre les impressions, clics et requêtes des guides par langue. Comparer les périodes de 28 jours et distinguer les recherches portant sur le nom du jeu des recherches sur ses héros.
