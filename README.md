# axis-renovation.fr

Site d'AXIS Rénovation (rénovation d'intérieur, Lyon, Vienne, Isère).

- `public/` : le site publié par Netlify.
- `_build/source/` : version d'origine du site ; `_build/fix.py https://axis-renovation.fr` applique les corrections SEO dans `public/`.

Chaque envoi sur `main` est publié automatiquement par Netlify.

Ordre de build : python3 _build/fix.py https://axis-renovation.fr && python3 _build/build_villes.py https://axis-renovation.fr && python3 _build/cta.py && python3 _build/visualiser.py && python3 _build/accueil.py
