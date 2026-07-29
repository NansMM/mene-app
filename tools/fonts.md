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

Les `.ttf` sources (`Outfit-ExtraLight.ttf`, `Outfit-Regular.ttf`,
`Outfit-Medium.ttf`, `Outfit-Bold.ttf`, `Outfit-ExtraBold.ttf`) ne sont **pas**
dans ce dépôt : ils vivent dans le dépôt applicatif privé `mene` (Flutter), sous
`assets/fonts/`. C'est là la source de vérité des graisses — ce dépôt (le site)
n'embarque que le résultat du sous-ensemble, en woff2.

Pour régénérer (venv jetable sous `/tmp`, aucune dépendance ajoutée à ce
projet ni au projet applicatif — `fonttools` et `brotli` ne sont installés que
dans ce venv) :

```bash
cd /tmp && python3 -m venv venv-woff2 && ./venv-woff2/bin/pip -q install "fonttools[woff]" brotli
mkdir -p ~/projects/mene-app/assets/fonts
cd ~/projects/mene/assets/fonts   # dépôt applicatif privé, où vivent les .ttf sources
for p in 200:ExtraLight 400:Regular 500:Medium 700:Bold 800:ExtraBold; do
  poids=${p%%:*}; nom=${p##*:}
  /tmp/venv-woff2/bin/pyftsubset "Outfit-$nom.ttf" \
    --output-file="$HOME/projects/mene-app/assets/fonts/outfit-$poids.woff2" \
    --flavor=woff2 --layout-features='kern,liga,tnum' \
    --unicodes="U+0020-007E,U+00A0,U+00A9,U+00AB,U+00BB,U+00C0-00FF,U+0152-0153,U+0178,U+2013,U+2014,U+2018-201A,U+201C-201E,U+2026,U+202F,U+20AC"
done
cp ~/projects/mene/assets/fonts/OFL.txt ~/projects/mene-app/assets/fonts/OFL.txt
```

Le sous-ensemble Unicode couvre le latin de base, les accents français, les
guillemets français, l'espace insécable fine (`U+202F`, indispensable devant
`?` et `!`), le tiret cadratin et l'euro. `--layout-features` conserve `tnum` :
les chiffres tabulaires (`.chiffre` dans `assets/mene.css`) en dépendent.

Attendu : cinq fichiers, chacun entre 5 et 20 Ko (contre ~47 Ko en TTF).
Vérifier ensuite qu'aucun caractère essentiel n'a été perdu — ouvrir chaque
woff2 avec `fontTools.ttLib.TTFont`, prendre `getBestCmap()`, et contrôler que
les caractères de `mène. Qui tient le point ? Ni mètre ruban, ni discussion —
12,4 cm « fanny ! » ÀÂÇÉÈÊËÎÏÔÙÛÜŸŒæ` y figurent tous. Si un caractère manque,
l'ajouter à `--unicodes` et refaire la boucle ci-dessus.
