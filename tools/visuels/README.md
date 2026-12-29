# Visuels

Tout ce qui est dans `assets/img/` est committé ; rien n'est régénéré à la
publication. Ce dossier garde la recette.

## Les terrains : des photos générées

Aucune n'est une vraie photo. Chaque terrain se fait en deux temps :

1. `scene.py` rend la scène dans Blender (4.5, Cycles). Chaque `.json` décrit
   une vue : position du cochonnet, distance bord à bord et angle de chaque
   boule, caméra, soleil, ombre des feuilles. Les distances affichées sur le site
   sont donc celles de la scène, calculées avec la formule de l'app
   (`distanceBordABordMm`, boule de 74 mm, cochonnet de 30 mm).
2. Gemini en fait une photo, avec le rendu en image jointe et le texte de
   `prompts.md`. Les boules doivent rester à leur place : poser les cercles du
   `.json` de projection sur la photo pour le vérifier.

| Vue | Sert à |
|---|---|
| `hero.json` | le haut de la page, la démonstration et les images de partage |
| `montrer.json` | le fond de la capture « Montrer les boules » : deux boules de chaque côté de la ligne, vues d'en haut |
| `visee.json` | le fond de la capture de mesure manuelle |
| `photo.json` | le fond de la photo du verdict |

Textures à télécharger sur Poly Haven, en 4K, licence CC0 : `gravelly_sand`
(`diff`, `rough`, `nor_gl`, en JPG) et le ciel `borghese_gardens` (HDR).

```sh
blender -b --factory-startup -P tools/visuels/scene.py -- \
  tools/visuels/hero.json /tmp/rendus/hero.png 1 64 /chemin/des/textures
```

Le script écrit aussi `hero.json` à côté du PNG : la position de chaque objet
dans l'image, en fractions de sa largeur et de sa hauteur. **La
démonstration est calée dessus** dans les deux `index.html` : les tracés de
`.scene--ar`, dans un repère de 2560 × 3840, et les boutons `.boule`, en fractions.
Changer la scène oblige à reporter ces coordonnées.

## Les écrans : de vraies captures

Ce sont les composables de l'app (0.25.2 pour les écrans de partie), rendus par Roborazzi dans le dépôt
applicatif `mene`, en 1233 × 2673, français et anglais. Les écrans de
visée et « Montrer les boules » et la photo du verdict sont posés sur les photos
ci-dessus ; `montrer` et `visee`, en 9:16, sont recadrées au centre à ce
format. La partie racontée est toujours la même : Les Azurs contre Les Ocres,
7 à 4 après trois mènes, puis 13 à 7.

Noms attendus : `visee-fr.png`, `montrer-fr.png`, `fanny-fr.png`,
`suivi-fr-clair.png`, `suivi-fr-sombre.png`, de même pour `detail`, puis tout
en `-en`.

```sh
python3 tools/visuels/images.py /tmp/photos /tmp/captures
```

Les captures sont à refaire quand ces écrans changent dans l'app.
