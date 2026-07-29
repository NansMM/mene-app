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
formulaire « Sécurité des données » de la Console. Un point est explicitement non
tranché : la télémétrie de Google Play Services for AR. Cette page la décrit
(voie prudente) ; si la Console déclare finalement « Aucune donnée collectée »,
c'est le paragraphe ARCore **de cette page** qu'il faudra retoucher, pas
l'inverse.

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
- [ ] les `hreflang` sont symétriques dans les deux sens.
