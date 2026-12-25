#!/usr/bin/env bash
# Invariants mécaniques du site vitrine de Mène.
# Aucune dépendance : bash, grep, sed. Usage : tools/verifier.sh
set -uo pipefail
cd "$(dirname "$0")/.."

PANNES=$(mktemp); trap 'rm -f "$PANNES"' EXIT
ko(){ printf 'KO  %s\n' "$*"; printf 'x\n' >> "$PANNES"; }
ok(){ printf 'ok  %s\n' "$*"; }

PAGES="index.html en/index.html confidentialite/index.html en/privacy/index.html 404.html"
ATTENDUS=".nojekyll sitemap.xml assets/mene.css assets/fonts/OFL.txt assets/partage-fr.jpg assets/partage-en.jpg"

echo "— présence"
for f in $PAGES $ATTENDUS; do
  if [ -f "$f" ]; then ok "$f"; else ko "manquant : $f"; fi
done

echo "— aucun JavaScript"
for f in $PAGES; do
  [ -f "$f" ] || continue
  if grep -qi '<script' "$f"; then ko "$f contient <script"; else ok "$f"; fi
done

echo "— aucune sous-ressource externe"
for f in $PAGES; do
  [ -f "$f" ] || continue
  if grep -Eoi '(src|srcset|rel="stylesheet"[^>]*href)="[^"]*"' "$f" \
     | grep -Eq '["[:space:],](https?:)?//'; then
    ko "$f charge une sous-ressource externe"
  else ok "$f"; fi
done
if [ -f assets/mene.css ]; then
  if grep -Eq 'url\([[:space:]]*["'"'"']?(https?:)?//' assets/mene.css; then
    ko "assets/mene.css charge une ressource externe"
  else ok "assets/mene.css"; fi
fi

echo "— les cibles locales existent"
for f in $PAGES; do
  [ -f "$f" ] || continue
  d=$(dirname "$f")
  # srcset : plusieurs candidats « url largeur » séparés par des virgules.
  for r in $({ grep -Eoi '(src|href)="[^"#]+"' "$f" | sed -E 's/^[^"]*"//; s/"$//'
               grep -Eoi 'srcset="[^"]+"' "$f" | sed -E 's/^[^"]*"//; s/"$//' \
                 | tr ',' '\n' | awk 'NF{print $1}'; } \
             | grep -Ev '^(https?:|mailto:|#)' | sort -u); do
    case "$r" in
      /mene-app/*)
        # site de projet GitHub Pages : /mene-app/... se résout depuis la racine du dépôt.
        cible="${r#/mene-app/}"
        # "/mene-app/" seul se dépouille en chaîne vide : c'est la racine du
        # dépôt elle-même (celle où le script s'est déjà placé), pas une
        # cible manquante — [ -e "" ] serait toujours faux sinon.
        if [ -z "$cible" ] || [ -e "$cible" ]; then ok "$f → $r"; else ko "$f → cible morte : $r"; fi
        ;;
      /*)
        ko "$f → chemin absolu hors /mene-app/ (pointerait hors du dépôt) : $r"
        ;;
      *)
        if [ -e "$d/$r" ]; then ok "$f → $r"; else ko "$f → cible morte : $r"; fi
        ;;
    esac
  done
done
if [ -f assets/mene.css ]; then
  for r in $(grep -Eo 'url\([^)]+\)' assets/mene.css \
             | sed -E 's/url\([[:space:]]*["'"'"']?//; s/["'"'"']?[[:space:]]*\)$//'); do
    if [ -e "assets/$r" ]; then ok "mene.css → $r"; else ko "mene.css → cible morte : $r"; fi
  done
fi

echo "— en-têtes obligatoires"
for f in $PAGES; do
  [ -f "$f" ] || continue
  grep -q '<html lang="' "$f" || ko "$f sans lang"
  grep -q '<title>' "$f" || ko "$f sans title"
  grep -q 'name="viewport"' "$f" || ko "$f sans viewport"
  grep -q 'name="theme-color"' "$f" || ko "$f sans theme-color"
  ok "$f en-têtes"
done

echo
n=$(wc -l < "$PANNES" | tr -d ' ')
if [ "$n" -gt 0 ]; then echo "$n panne(s)"; exit 1; fi
echo "tout est vert"; exit 0
