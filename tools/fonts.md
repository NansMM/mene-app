# Polices

`assets/fonts/outfit-*.woff2` sont des sous-ensembles d'**Outfit**, produits une
fois depuis les `.ttf` du dépôt applicatif (`assets/fonts/Outfit-*.ttf`). Ce sont
des artefacts committés : rien ne les régénère à la publication.

Les cinq graisses sont celles que l'application embarque réellement — 200, 400,
500, 700, 800. Il n'y a pas de 300/600/900 dans Outfit statique.

Licence : SIL Open Font License 1.1 (`OFL.txt`, qui doit accompagner les
fichiers). `OFL.txt` porte « Copyright 2021 The Outfit Project Authors » **sans
déclarer de Reserved Font Name** : le sous-ensemble, le changement de format et
la conservation du nom « Outfit » sont donc permis.

Pas de Google Fonts, jamais : ce site affirme ne charger aucun tiers.

Pour régénérer (venv jetable, aucune dépendance ajoutée au projet) :

    python3 -m venv /tmp/venv-woff2
    /tmp/venv-woff2/bin/pip install "fonttools[woff]" brotli
    # puis la boucle pyftsubset de docs/superpowers/plans/2026-07-29-site-vitrine.md, T2
