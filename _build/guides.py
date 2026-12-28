# Guides locaux (contenu unique) + liens internes. Idempotent. À lancer juste après build_villes.py (avant cta.py).
import os, re, json, html, glob
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public"))
DOM = "https://axis-renovation.fr/"
TPL = open("renovation-complete.html", encoding="utf-8").read()
e = lambda t: html.escape(t, quote=True)

def head(s, title, desc, path):
    s = re.sub(r"<title>.*?</title>", f"<title>{e(title)}</title>", s, count=1, flags=re.S)
    for a, b in [(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(desc)}">'),
                 (r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{DOM}{path}">'),
                 (r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{DOM}{path}">'),
                 (r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(title)}">'),
                 (r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(desc)}">')]:
        s = re.sub(a, lambda m: b, s, count=1)
    s = s.replace('<meta property="og:type" content="website">', '<meta property="og:type" content="article">', 1)
    return s.replace(' aria-current="page"', "")

CSS = """<style>
.gd{max-width:820px}
.gd h2{font-size:clamp(1.6rem,3vw,2.2rem);margin:38px 0 12px}
.gd p,.gd li{font-size:1.08rem;line-height:1.7}
.gd p{margin:0 0 14px}
.gd ul{padding-left:22px;margin:0 0 16px}.gd li{margin:6px 0}
.gd table{width:100%;border-collapse:collapse;margin:8px 0 10px;font-size:1rem;background:#fff}
.gd th,.gd td{border:1px solid var(--line);padding:10px 12px;text-align:left;vertical-align:top}
.gd th{background:var(--cream)}
.gd .tsrc{font-size:.92rem;color:var(--muted)}
.gd .src{border-top:1px solid var(--line);margin-top:34px;padding-top:14px;font-size:.95rem;color:var(--muted)}
.gd details{border-bottom:1px solid var(--line);padding:4px 0}
.gd summary{cursor:pointer;font-weight:700;padding:14px 0;font-size:1.08rem}
.gd details p{color:var(--muted)}
.gd-tw{overflow-x:auto}
</style>"""

SLUG = "prix-renovation-salle-de-bain-lyon"
TITLE = "Prix d'une rénovation de salle de bain à Lyon : budget et devis | AXIS Rénovation"
DESC = "Combien coûte la rénovation d'une salle de bain à Lyon ? Prix au m² et par équipement, ce qui fait varier le budget dans les immeubles lyonnais, TVA et conseils pour comparer les devis."
H1 = "Prix d'une rénovation de salle de bain à Lyon"
LEAD = "Fourchettes de prix, postes qui pèsent dans le budget, particularités des appartements lyonnais : de quoi préparer votre projet avant de demander des devis."

FAQ = [
    ["Combien coûte la rénovation complète d'une salle de bain ?", "Les moyennes nationales publiées par La Maison Saint-Gobain (mise à jour de décembre 2026) situent une rénovation complète entre 1 000 et 3 000 € le m², fourniture et pose comprises, pour une moyenne d'environ 2 000 € le m². Le prix réel dépend de l'état de l'existant, des réseaux à reprendre et des équipements choisis : seul un devis après visite le fixe."],
    ["Pourquoi une petite salle de bain coûte-t-elle plus cher au m² ?", "Les postes fixes (dépose, plomberie, évacuations, WC, vasque, douche) sont presque les mêmes pour 3 m² que pour 8 m². Rapportés à une petite surface, ils font monter le prix au m². Les moyennes publiées vont ainsi de 2 000 à 3 000 € le m² pour moins de 4 m², contre 1 000 à 2 000 € le m² au-delà de 8 m²."],
    ["Peut-on faire une douche à l'italienne dans un appartement ancien à Lyon ?", "Souvent oui, mais cela dépend de la hauteur disponible sous le receveur pour la pente d'évacuation et de l'état du plancher, fréquemment en bois dans les immeubles anciens de la Presqu'île ou de la Croix-Rousse. Lors de la visite, nous vérifions ces points et proposons si besoin un receveur extra-plat."],
    ["Faut-il l'accord de la copropriété pour refaire sa salle de bain ?", "Pas pour des travaux limités à votre lot. En revanche, toute intervention sur les parties communes, comme une colonne d'évacuation, ou qui modifie l'aspect extérieur demande l'accord de la copropriété. Prévenez aussi le syndic du chantier : accès, horaires et protection des parties communes."],
    ["Quel taux de TVA pour la rénovation d'une salle de bain ?", "Les entreprises soumises à la TVA appliquent en général 10 % pour des travaux dans un logement achevé depuis plus de deux ans, avec une mention à porter sur le devis ou la facture depuis le 1er mars 2025. Les équipements que vous achetez vous-même restent à 20 %. AXIS Rénovation relève de la franchise en base : ses devis sont sans TVA (article 293 B du CGI)."],
]

BODY = f"""
<h2>Les prix moyens d'une rénovation de salle de bain</h2>
<p>Il n'existe pas de barème officiel propre à Lyon. Les repères les plus utiles restent les moyennes nationales publiées par les enseignes et sites spécialisés. Voici celles de La Maison Saint-Gobain, mises à jour en décembre 2026, fourniture et pose comprises, TTC :</p>
<div class="gd-tw"><table>
<tr><th>Type de travaux</th><th>Prix au m²</th></tr>
<tr><td>Rafraîchissement (peinture, joints, robinetterie, petits équipements)</td><td>400 à 800 €</td></tr>
<tr><td>Rénovation complète (dépose, réseaux, étanchéité, revêtements, équipements)</td><td>1 000 à 3 000 €, environ 2 000 € en moyenne</td></tr>
<tr><td>Création d'une salle de bain</td><td>1 100 à 3 300 €</td></tr>
</table></div>
<p>La surface joue à l'envers de ce que l'on imagine : plus la pièce est petite, plus le prix au m² est élevé, car les postes fixes sont les mêmes. Toujours selon la même source, comptez de 2 000 à 3 000 € le m² pour moins de 4 m², de 1 500 à 2 500 € de 4 à 8 m², et de 1 000 à 2 000 € au-delà de 8 m². À titre d'ordre de grandeur, une rénovation complète de 5 m² ressort donc entre 7 500 et 12 500 € avec ces moyennes.</p>
<div class="gd-tw"><table>
<tr><th>Équipement (fourni et posé)</th><th>Fourchette moyenne</th></tr>
<tr><td>Douche standard</td><td>3 000 à 5 000 €</td></tr>
<tr><td>Douche à l'italienne</td><td>4 500 à 7 000 €</td></tr>
<tr><td>Baignoire standard</td><td>1 000 à 1 700 €</td></tr>
<tr><td>Meuble vasque simple / double</td><td>800 à 1 500 € / 1 300 à 2 000 €</td></tr>
<tr><td>WC standard / suspendu</td><td>600 à 900 € / 1 400 à 2 000 €</td></tr>
</table></div>
<p class="tsrc">Source : La Maison Saint-Gobain, moyennes nationales, mise à jour du 18/12/2026. Ce ne sont pas nos tarifs : chaque projet est chiffré après visite.</p>

<h2>Ce qui fait varier le budget dans un appartement lyonnais</h2>
<p><b>Le type d'immeuble.</b> Dans les immeubles anciens de la Presqu'île, du 6e ou des pentes de la Croix-Rousse, les planchers sont souvent en bois et les réseaux anciens. Avant de poser une douche de plain-pied ou du carrelage grand format, il faut vérifier la planéité et la tenue du plancher, et soigner l'étanchéité sous carrelage. Dans les résidences des années 1960-1970, fréquentes à Vénissieux ou Villeurbanne, les contraintes viennent plutôt des colonnes communes et des cloisons à conserver.</p>
<p><b>Les évacuations.</b> Une douche à l'italienne demande une pente vers l'évacuation. Si la hauteur disponible est faible ou si la colonne est loin, il faut adapter le projet : receveur extra-plat, déplacement limité des équipements, voire relevage. C'est le premier point que nous vérifions sur place.</p>
<p><b>La copropriété.</b> Les travaux limités à votre logement ne demandent pas de vote, mais toucher une colonne d'évacuation commune ou modifier l'aspect extérieur passe par la copropriété. Le règlement fixe souvent des horaires de chantier : à intégrer au planning.</p>
<p><b>L'accès au chantier.</b> Étage sans ascenseur, rue étroite, stationnement difficile en centre-ville : la manutention et l'évacuation des gravats prennent plus de temps. Un devis sérieux les prévoit et les chiffre.</p>
<p><b>Vos choix de finition.</b> Carrelage grand format ou mosaïque, robinetterie thermostatique, meuble sur mesure, WC suspendu : c'est souvent là que se joue l'écart entre deux budgets pour une même pièce.</p>

<h2>La TVA sur les travaux de salle de bain</h2>
<p>Pour des travaux dans un logement achevé depuis plus de deux ans, les entreprises soumises à la TVA appliquent en général le taux de 10 %. Depuis le 1er mars 2025, il suffit de porter une mention sur le devis ou la facture : l'attestation n'est plus exigée. Les équipements que vous achetez vous-même restent au taux de 20 %. Le taux réduit ne s'applique pas si les travaux remettent à neuf plus des deux tiers de certains éléments, dont les installations sanitaires et de plomberie, ce qui peut concerner une rénovation lourde de tout un logement.</p>
<p>AXIS Rénovation relève du régime de la franchise en base de TVA : nos devis sont établis sans TVA (TVA non applicable, article 293 B du CGI). Pour comparer des devis, comparez toujours les montants TTC.</p>

<h2>Bien comparer les devis</h2>
<ul>
<li>La <b>dépose</b> de l'existant et l'évacuation des gravats sont-elles chiffrées ?</li>
<li>L'<b>étanchéité</b> sous carrelage et dans la zone de douche est-elle décrite ?</li>
<li>Les <b>réseaux</b> sont-ils repris (alimentation, évacuations, électricité aux normes, ventilation) ?</li>
<li>Les <b>équipements</b> sont-ils précisés (marque, modèle ou gamme) ou seulement « fournis » ?</li>
<li>Les <b>finitions</b> sont-elles incluses : joints, silicone, peinture, plinthes, accessoires ?</li>
</ul>
<p>Un écart important entre deux devis vient souvent d'un poste oublié dans le moins cher. Chez AXIS Rénovation, chaque poste est décrit et chiffré, et aucun supplément n'est facturé sans votre accord écrit. Découvrez <a href="salle-de-bain.html">notre prestation salle de bain</a>, nos <a href="renovation-lyon.html">travaux de rénovation à Lyon</a> ou <a href="visualisez-votre-projet.html">visualisez votre future salle de bain</a> avant les travaux.</p>
"""

FAQH = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in FAQ)
SRC = ('<div class="src">Guide mis à jour le 28 décembre 2026. Sources : '
       '<a href="https://www.lamaisonsaintgobain.fr/salles-de-bain/conseils/renovation-de-la-salle-de-bain/prix-d-une-salle-de-bain" rel="noopener">La Maison Saint-Gobain, prix d\'une salle de bain</a> ; '
       '<a href="https://www.impots.gouv.fr/professionnel/questions/quel-taux-de-tva-appliquer-pour-les-travaux-realises-dans-les-logements" rel="noopener">impots.gouv.fr, taux de TVA des travaux dans les logements</a>.</div>')

s = head(TPL, TITLE, DESC, SLUG)
s = s.replace("</head>", CSS + "</head>", 1)
main_tail = TPL[TPL.find('<section class="dark">'):TPL.find("</main>")]
body = ('<main><section class="phead"><div class="wrap"><p class="crumbs"><a href="index.html">Accueil</a> / <a href="salle-de-bain.html">Salle de bain</a> / Prix à Lyon</p>'
        f'<h1 style="font-size:clamp(2.1rem,5vw,3.6rem)">{e(H1)}</h1><p class="lead">{e(LEAD)}</p></div></section>\n'
        f'<section><div class="wrap gd">{BODY}</div></section>\n'
        '<section><div class="wrap grid2"><div class="rv"><span class="eyebrow">Votre salle de bain à Lyon</span><h2 style="margin:14px 0 8px">Un devis détaillé après visite</h2>'
        '<ul class="check"><li>Visite et mesures sur place</li><li>Vérification du plancher, des évacuations et de la ventilation</li><li>Devis poste par poste, signé</li><li>Un seul interlocuteur jusqu\'à la réception</li></ul></div>'
        '<div class="box rv"><h3>Nous intervenons aussi</h3><ul class="check" style="margin-top:14px"><li><a href="renovation-villeurbanne.html">Rénovation à Villeurbanne</a></li><li><a href="renovation-venissieux.html">Rénovation à Vénissieux</a></li><li><a href="renovation-oullins.html">Rénovation à Oullins</a></li><li><a href="zone-intervention.html">Toute notre zone d\'intervention</a></li></ul></div></div></section>\n'
        f'<section><div class="wrap gd"><h2 style="margin-top:0">Questions fréquentes</h2>{FAQH}{SRC}</div></section>\n'
        + main_tail.replace("Décrivez votre projet : rénovation complète", "Décrivez votre projet de salle de bain") + "</main>")
s = s[:s.find("<main>")] + body + s[s.find("</main>") + 7:]
ld = [{"@context": "https://schema.org", "@type": "Article", "headline": H1, "description": DESC, "inLanguage": "fr-FR",
       "datePublished": "2026-12-28", "dateModified": "2026-12-28", "mainEntityOfPage": DOM + SLUG, "image": DOM + "img/partage.jpg",
       "author": {"@type": "Organization", "name": "AXIS Rénovation", "url": DOM},
       "publisher": {"@type": "Organization", "name": "AXIS Rénovation", "url": DOM}},
      {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
          {"@type": "ListItem", "position": 1, "name": "Accueil", "item": DOM},
          {"@type": "ListItem", "position": 2, "name": "Salle de bain", "item": DOM + "salle-de-bain"},
          {"@type": "ListItem", "position": 3, "name": "Prix à Lyon", "item": DOM + SLUG}]},
      {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
          {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}]
s = s.replace("</head>", "".join(f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>' for o in ld) + "</head>", 1)
open(SLUG + ".html", "w", encoding="utf-8").write(s)

# Liens internes : page Salle de bain, page Lyon, pied de page de toutes les pages
LNK_SDB = '<p class="note gd-l"><a href="prix-renovation-salle-de-bain-lyon.html">Quel budget prévoir ? Notre guide des prix de rénovation de salle de bain à Lyon</a></p>'
LNK_FOOT = '<li><a href="prix-renovation-salle-de-bain-lyon.html">Prix salle de bain à Lyon</a></li>'
for f in glob.glob("*.html"):
    t = open(f, encoding="utf-8").read(); t2 = t
    t2 = t2.replace(LNK_SDB, "").replace(LNK_FOOT, "")
    if f in ("salle-de-bain.html", "renovation-lyon.html"):
        i = t2.find('<section><div class="wrap grid2"><div class="rv">')
        if i >= 0:
            j = t2.find("</ul></div>", i)
            if j >= 0: t2 = t2[:j + 5] + LNK_SDB + t2[j + 5:]
    t2 = t2.replace('<li><a href="visualisez-votre-projet.html">Visualisez votre projet</a></li>',
                    '<li><a href="visualisez-votre-projet.html">Visualisez votre projet</a></li>' + LNK_FOOT, 1)
    if t2 != t: open(f, "w", encoding="utf-8").write(t2)
print("ok guide", SLUG)
