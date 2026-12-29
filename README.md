# mene-app — pages publiques de Mène

Site vitrine et politique de confidentialité de l'application
[Mène](https://nansmm.github.io/mene-app/) (mesure des boules de pétanque en
réalité augmentée). Le code de l'application vit dans un dépôt privé ; ce
dépôt-ci ne contient que ce qui doit être public.

Publié par GitHub Pages depuis la branche `main`, à la racine. Toute
modification poussée sur `main` est en ligne en une minute. **Seule `main` est
servie** : une branche de travail peut être poussée sans risque.

| Adresse | Page |
|---|---|
| `/` | vitrine (français) |
| `/en/` | vitrine (anglais) |
| `/confidentialite/` | politique de confidentialité (français) |
| `/en/privacy/` | politique de confidentialité (anglais) |

## Règles à ne pas perdre

**L'URL de la politique est déclarée ailleurs.**
`https://nansmm.github.io/mene-app/confidentialite/` est déclarée à la Google
Play Console *et* figée dans le code de l'application, où un test la vérifie au
caractère. Elle ne se change pas sans changer les deux autres endroits — et
toujours dans cet ordre : publier ici d'abord, modifier l'application ensuite.

**Le contenu de la politique doit rester aligné** sur ce qui est déclaré dans le
formulaire « Sécurité des données » de la Console. Depuis la 0.23.0,
il déclare les statistiques d'utilisation (« Interactions avec l'appli »,
facultatives, à des fins d'analyse). Une différence est assumée : la politique
décrit aussi la télémétrie de Google Play Services for AR, que le formulaire ne
déclare pas.

**La vitrine suit l'app, version par version.** Elle décrit la 0.25.2. Elle
tutoie, comme l'app ; la politique, elle, vouvoie. À relire à chaque version :
ce qui est gratuit et ce qui s'achète, les langues, le statut sur Google Play.
Ne pas annoncer de chiffre de précision ni de prix qui ne soit pas vérifié.

**`index.html` et `en/index.html` sont jumeaux**, écrits à la main : toute
modification se reporte dans l'autre langue. La démonstration du haut de page
rejoue le mode auto sans JavaScript : quatre boutons radio par boule (équipe
devinée, équipe 1, équipe 2, sans équipe), et le CSS qui en déduit couleurs et
score. Elle suit l'app : le cycle d'un toucher est celui d'`Attribution.kt`, le
comptage celui de `Score.kt`, la question « Boule N : à quelle équipe ? » celle
d'`AttributionGuidee.kt`. Les coordonnées viennent de `tools/visuels/`.

**Aucune sous-ressource externe.** Pas de CDN, pas de Google Fonts, pas de
mesure d'audience, pas de JavaScript. Un site qui affirme « aucun tiers » ne peut
pas en charger un. `tools/verifier.sh` le contrôle.

## Vérifier

```sh
tools/verifier.sh          # invariants mécaniques
python3 -m http.server -d . 8080   # prévisualiser sur http://localhost:8080/
```

Liste de contrôle avant de pousser sur `main` :

- [ ] `tools/verifier.sh` est vert ;
- [ ] les pages s'affichent correctement en thème clair **et** sombre ;
- [ ] mobile étroit (360 px) et large : aucun débordement horizontal ;
- [ ] onglet réseau du navigateur : aucune requête vers un autre hôte ;
- [ ] navigation au clavier : ordre logique, focus visible partout ;
- [ ] la démonstration se joue jusqu'au bout, à la souris et au clavier ;
- [ ] les `hreflang` sont symétriques dans les deux sens.
