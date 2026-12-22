"""Accueil : remonte les réalisations sous le haut de page, ajoute une galerie
de chantiers de rénovation et l'encart « votre interlocuteur ».
Idempotent : le bloc entre les marqueurs est recalculé à chaque passage.

Photos : déposer les fichiers dans public/img/realisations/ avec les noms
listés dans REAL ci-dessous. Tant qu'une photo manque, un emplacement
« photo à venir » s'affiche (à ne pas mettre en ligne tel quel).
"""
import os, re

ROOT = os.path.join(os.path.dirname(__file__), "..", "public")
IDX = os.path.join(ROOT, "index.html")
CSS = os.path.join(ROOT, "style.css")

# (fichier, titre, ville)
REAL = [
    ("salle-de-bain.jpg", "Salle de bain refaite à neuf", "[Ville]"),
    ("cuisine.jpg", "Cuisine ouverte sur le séjour", "[Ville]"),
    ("facade.jpg", "Ravalement de façade", "[Ville]"),
    ("../piece-apres.jpg", "Rénovation complète d'une pièce", "[Ville]"),
    ("sejour.jpg", "Séjour rénové", "[Ville]"),
    ("appartement.jpg", "Appartement rénové de A à Z", "[Ville]"),
]
PORTRAIT = "realisations/yannis.jpg"

A, B = "<!-- accueil-real -->", "<!-- /accueil-real -->"

def card(f, t, v):
    path = os.path.join(ROOT, "img", "realisations", f)
    src = "img/realisations/" + f if not f.startswith("../") else "img/" + f[3:]
    if not os.path.exists(os.path.normpath(path)):
        return ""  # pas de case vide en ligne : la carte apparaît avec sa photo
    media = f'<img src="{src}" alt="{t} à {v}" loading="lazy">'
    return (f'<figure class="rz-card rv">{media}'
            f'<figcaption><strong>{t}</strong><span>{v}</span></figcaption></figure>')

def _reinsert(h, orig):
    # replace dans le flux : juste après la section « visualiser »
    m = re.search(r'<section class="sage" id="visualiser">.*?</section>\n?', h, flags=re.S)
    return h[:m.end()] + orig + h[m.end():] if m else h

def main():
    h = open(IDX, encoding="utf-8").read()
    old = re.search(re.escape(A) + r".*?" + re.escape(B) + r"\n?", h, flags=re.S)
    if old:
        # on remet la section avant/après à sa place d'origine (avant la FAQ)
        sec = re.search(r'<section class="cream rz-ba">.*?</section>\n?', old.group(0), flags=re.S)
        h = h.replace(old.group(0), "")
        if sec:
            orig = sec.group(0).replace('<section class="cream rz-ba">', '<section class="cream">').replace("<h2>Avant, après : jugez par vous-même</h2>", "<h2>Voir avant de décider</h2>")

            h = _reinsert(h, orig)

    # section avant/après + vidéo existante : on la retire de sa place
    m = re.search(r'<section class="cream"><div class="wrap"><div class="sec-head rv"><span class="eyebrow">Réalisations</span>.*?</section>\n?', h, flags=re.S)
    ba = ""
    if m:
        ba = m.group(0)
        h = h.replace(ba, "")
        ba = ba.replace("<h2>Voir avant de décider</h2>", "<h2>Avant, après : jugez par vous-même</h2>")
        ba = ba.replace('<section class="cream">', '<section class="cream rz-ba">')

    p_path = os.path.join(ROOT, "img", PORTRAIT)
    if os.path.exists(p_path):
        portrait = f'<img src="img/{PORTRAIT}" alt="Yannis, dirigeant d\'Axis Rénovation, sur un chantier">'
    else:
        portrait = ""

    galerie = ('<section class="rz"><div class="wrap"><div class="sec-head rv">'
               '<span class="eyebrow">Nos réalisations</span>'
               '<h2>Des rénovations complètes, menées de A à Z</h2>'
               '<p class="lead">Salles de bain, cuisines, façades, appartements entiers : quelques chantiers récents près de chez vous.</p></div>'
               '<div class="rz-grid">' + "".join(card(*r) for r in REAL) + '</div>'
               '<p class="note">Photos de nos chantiers réels.</p></div></section>\n')

    pdiv = f'<div class="rz-portrait">{portrait}</div>' if portrait else ''
    moi = ('<section class="rz-moi"><div class="wrap rz-moi-in rv">' + pdiv +
           '<div><span class="eyebrow">Votre interlocuteur</span>'
           '<h2>Un seul interlocuteur, du premier appel à la remise des clés</h2>'
           '<p class="lead">Vous n\'avez pas besoin de vous y connaître en travaux. Un interlocuteur unique vous conseille, organise chaque étape et coordonne tous les corps de métier. '
           'Il vous tient informé tout au long du chantier et reste joignable jusqu\'à la remise des clés, et même après.</p>'
           '<p class="rz-sign">Yannis Guessoum, dirigeant d\'Axis Rénovation</p>'
           '<div class="actions"><a class="btn oak" href="tel:+33651963788">06 51 96 37 88</a>'
           '<a class="btn ghost-d" href="#projet">Décrire mon projet</a></div></div></div></section>\n')

    cards = [r for r in REAL if card(*r)]
    if len(cards) < 3:
        galerie = ""  # galerie affichée dès 3 vraies photos
    if not portrait:
        moi = moi.replace('class="wrap rz-moi-in rv"', 'class="wrap rz-moi-in rz-solo rv"')
    block = A + "\n" + galerie + ba + moi + B + "\n"
    # après le haut de page et son bandeau de confiance, avant les avis
    pos = h.index('<section class="reviews sage">')
    h = h[:pos] + block + h[pos:]
    with open(IDX, "w", encoding="utf-8") as f:
        f.write(h)

    css = open(CSS, encoding="utf-8").read()
    css = re.sub(r"/\* accueil-real \*/.*?/\* /accueil-real \*/\n?", "", css, flags=re.S)
    css += """/* accueil-real */
.rz-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;margin-top:28px}
.rz-card{margin:0;background:#fff;border:1px solid var(--line);border-radius:18px;overflow:hidden}
.rz-card img,.rz-ph{display:block;width:100%;aspect-ratio:4/3;object-fit:cover}
.rz-ph{display:grid;place-items:center;text-align:center;background:var(--sage);color:var(--muted);font-weight:600;font-size:.95rem;line-height:1.5}
.rz-card figcaption{display:flex;justify-content:space-between;gap:10px;padding:14px 16px;font-size:1rem}
.rz-card figcaption span{color:var(--muted);white-space:nowrap}
.rz-moi-in{display:grid;grid-template-columns:260px 1fr;gap:40px;align-items:center}
.rz-portrait img,.rz-ph-round{width:260px;height:260px;border-radius:50%;object-fit:cover;aspect-ratio:1}
.rz-ph-round{background:#fff;border:2px dashed var(--line)}
.rz-solo{grid-template-columns:1fr;max-width:820px}
.rz-sign{font-weight:700;margin:6px 0 18px}
.btn.ghost-d{border:2px solid var(--green);color:var(--green);background:transparent}
@media (max-width:860px){.rz-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.rz-moi-in{grid-template-columns:1fr;justify-items:center;text-align:center}.rz-moi-in .actions{justify-content:center}.rz-portrait img,.rz-ph-round{width:180px;height:180px}}
@media (max-width:520px){.rz-grid{grid-template-columns:1fr}}
/* /accueil-real */
"""
    with open(CSS, "w", encoding="utf-8") as f:
        f.write(css)
    print("accueil ok")

if __name__ == "__main__":
    main()
