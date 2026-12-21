# Pages villes (SEO local) pour axis-renovation.fr — idempotent
# Usage : python3 _build/fix.py https://axis-renovation.fr && python3 _build/build_villes.py https://axis-renovation.fr
import os, re, sys, json, html, glob
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public"))
DOM = sys.argv[1].rstrip("/") + "/" if len(sys.argv) > 1 else "https://axis-renovation.fr/"

# slug, nom, "à X", département, voisines (slugs), texte logements, texte spécifique
V = [
 ("lyon", "Lyon", "à Lyon", "Rhône", ["villeurbanne", "venissieux", "oullins", "saint-fons"],
  "Appartements haussmanniens de la Presqu'île et du 6e, immeubles canuts de la Croix-Rousse aux grands volumes, résidences des années 60-70 : à Lyon, chaque logement demande une approche différente.",
  "En copropriété, nous organisons le chantier avec le syndic : accès, horaires, protection des parties communes et évacuation des gravats. Nous intervenons dans tous les arrondissements, du 1er au 9e."),
 ("villeurbanne", "Villeurbanne", "à Villeurbanne", "Rhône", ["lyon", "saint-priest", "venissieux"],
  "Appartements des Gratte-Ciel, maisons de ville des quartiers résidentiels, immeubles plus récents : Villeurbanne mêle tous les types de logements.",
  "Nous adaptons le chantier à l'immeuble comme à la maison, avec un devis poste par poste et un planning écrit avant le début des travaux."),
 ("venissieux", "Vénissieux", "à Vénissieux", "Rhône", ["lyon", "saint-fons", "saint-priest"],
  "Pavillons, maisons de ville et appartements des grandes résidences : beaucoup de logements à Vénissieux gagnent à être remis aux normes et mieux isolés.",
  "Électricité, plomberie, salle de bain ou rénovation complète : un seul interlocuteur suit votre chantier du début à la fin."),
 ("saint-fons", "Saint-Fons", "à Saint-Fons", "Rhône", ["venissieux", "lyon", "givors"],
  "Maisons individuelles et appartements : à Saint-Fons, nous rénovons aussi bien une pièce qu'un logement complet.",
  "Nous sommes installés à Chasse-sur-Rhône, tout proche par la vallée du Rhône : nous venons voir votre logement avant tout devis."),
 ("saint-priest", "Saint-Priest", "à Saint-Priest", "Rhône", ["venissieux", "villeurbanne", "lyon"],
  "Pavillons des quartiers résidentiels, maisons plus anciennes du centre et appartements : Saint-Priest offre des projets très variés.",
  "Agrandissement, isolation, cuisine ou salle de bain : nous étudions votre projet et vous remettons un devis détaillé, gratuit et signé."),
 ("oullins", "Oullins", "à Oullins", "Rhône", ["lyon", "saint-genis-laval", "brignais"],
  "Maisons de ville, appartements anciens et résidences : à Oullins, la rénovation passe souvent par une remise aux normes complète.",
  "Nous intervenons aussi dans les communes voisines de l'Ouest lyonnais, avec le même suivi et les mêmes engagements."),
 ("saint-genis-laval", "Saint-Genis-Laval", "à Saint-Genis-Laval", "Rhône", ["oullins", "brignais", "grigny"],
  "Maisons individuelles avec jardin, villas des années 70 à 90, appartements : à Saint-Genis-Laval, beaucoup de projets portent sur l'agrandissement et l'isolation.",
  "Extension, isolation des combles, pompe à chaleur ou rénovation intérieure : nous vous disons ce qui est possible, combien et en combien de temps."),
 ("brignais", "Brignais", "à Brignais", "Rhône", ["saint-genis-laval", "oullins", "grigny"],
  "Maisons individuelles et lotissements : à Brignais, nous rénovons, agrandissons et isolons des maisons de toutes les époques.",
  "Nous travaillons régulièrement dans le secteur et connaissons bien la région, ce qui facilite l'organisation du chantier."),
 ("grigny", "Grigny", "à Grigny", "Rhône", ["givors", "brignais", "saint-genis-laval"],
  "Maisons de ville, pavillons et appartements : à Grigny, nous intervenons pour des rénovations complètes comme pour des travaux ciblés.",
  "Grigny est à quelques minutes de notre siège de Chasse-sur-Rhône : un passage sur place est simple à organiser."),
 ("givors", "Givors", "à Givors", "Rhône", ["chasse-sur-rhone", "grigny", "vienne"],
  "Maisons de ville du centre, pavillons sur les hauteurs, appartements : à Givors, de nombreux logements anciens méritent une rénovation sérieuse.",
  "Givors est juste en face de notre siège de Chasse-sur-Rhône. Nous pouvons venir voir votre logement rapidement, sans frais."),
 ("chasse-sur-rhone", "Chasse-sur-Rhône", "à Chasse-sur-Rhône", "Isère", ["givors", "vienne", "grigny"],
  "Maisons individuelles, maisons de village et appartements : Chasse-sur-Rhône, c'est chez nous.",
  "Notre entreprise est installée à Chasse-sur-Rhône. Vous avez un artisan de la commune, joignable 7 jours sur 7, même après la remise des clés."),
 ("vienne", "Vienne", "à Vienne", "Isère", ["chasse-sur-rhone", "givors", "bourgoin-jallieu"],
  "Immeubles anciens du centre historique, maisons sur les coteaux, pavillons plus récents : à Vienne, la rénovation doit souvent respecter le caractère du bâti.",
  "Dans les secteurs protégés du centre, l'avis de l'Architecte des Bâtiments de France peut être nécessaire pour certains travaux : nous vous aidons à préparer les démarches avant de commencer."),
 ("bourgoin-jallieu", "Bourgoin-Jallieu", "à Bourgoin-Jallieu", "Isère", ["villefontaine", "vienne", "saint-priest"],
  "Maisons de ville, pavillons et appartements : à Bourgoin-Jallieu et dans le Nord-Isère, nous menons des rénovations complètes et des travaux d'isolation.",
  "Isolation, pompe à chaleur, extension ou rénovation intérieure : un seul interlocuteur et un devis détaillé, gratuit et signé."),
 ("villefontaine", "Villefontaine", "à Villefontaine", "Isère", ["bourgoin-jallieu", "saint-priest", "vienne"],
  "Pavillons et maisons de la ville nouvelle, souvent construits dans les années 70 à 90 : à Villefontaine, isolation et rénovation énergétique sont des projets fréquents.",
  "Isolation des combles, ITE, pompe à chaleur avec prime CEE : nous vérifions les aides possibles avant tout devis."),
]
BY = {v[0]: v for v in V}
TPL = open("renovation-complete.html", encoding="utf-8").read()
e = lambda t: html.escape(t, quote=True)

SERV = [("renovation-complete", "Rénovation complète"), ("cuisine", "Cuisine"), ("salle-de-bain", "Salle de bain"),
        ("sols", "Rénovation des sols"), ("electricite", "Électricité"), ("plomberie-chauffage", "Plomberie et chauffage"),
        ("extension", "Extension et agrandissement"), ("ite-isolation-exterieure", "ITE, isolation extérieure"),
        ("isolation-combles", "Isolation des combles"), ("pompe-a-chaleur", "Pompe à chaleur avec prime CEE"),
        ("photovoltaique", "Panneaux photovoltaïques")]

def head(s, title, desc, path):
    s = re.sub(r"<title>.*?</title>", f"<title>{e(title)}</title>", s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(desc)}">', s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{DOM}{path}">', s, count=1)
    s = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{DOM}{path}">', s, count=1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(title)}">', s, count=1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(desc)}">', s, count=1)
    s = s.replace(' aria-current="page"', "")
    return s

def jsonld(objs):
    return "".join(f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>' for o in objs)

main_tail = TPL[TPL.find('<section class="dark">'):TPL.find("</main>")]

for slug, nom, a, dep, vois, logt, spec in V:
    path = f"renovation-{slug}"
    title = f"Rénovation d'intérieur {a} : devis gratuit | AXIS Rénovation"
    desc = f"Artisan rénovation {a} ({dep}) : rénovation complète, cuisine, salle de bain, isolation, pompe à chaleur. Devis détaillé gratuit et signé, un seul interlocuteur."
    s = head(TPL, title, desc, path)
    serv = "".join(f'<li><a href="{p}.html">{n}</a></li>' for p, n in SERV)
    vl = "".join(f'<li><a href="renovation-{v}.html">Rénovation {BY[v][2]}</a></li>' for v in vois)
    body = (f'<main><section class="phead"><div class="wrap"><p class="crumbs"><a href="index.html">Accueil</a> / <a href="zone-intervention.html">Zone d\'intervention</a> / {nom}</p>'
            f'<h1 style="font-size:clamp(2.1rem,5vw,3.6rem)">Rénovation d\'intérieur {a}</h1>'
            f'<p class="lead">Vous avez un projet de travaux {a} ? Nous concevons et réalisons votre rénovation, de la première visite à la remise des clés, avec un seul interlocuteur.</p></div></section>\n'
            f'<section><div class="wrap grid2"><div class="rv"><span class="eyebrow">Nos travaux {a}</span><h2 style="margin:14px 0 8px">Ce que nous réalisons {a}</h2><ul class="check">{serv}</ul></div>'
            f'<div class="box rv"><h3>Les logements {a}</h3><p style="margin-top:14px">{logt}</p><p style="margin-top:12px">{spec}</p>'
            f'<h3 style="margin-top:22px">Nous intervenons aussi</h3><ul class="check" style="margin-top:10px">{vl}<li><a href="zone-intervention.html">Toute notre zone d\'intervention</a></li></ul></div></div></section>\n'
            + main_tail.replace("Décrivez votre projet : rénovation complète", f"Décrivez votre projet {a}") + "</main>")
    s = s[:s.find("<main>")] + body + s[s.find("</main>") + 7:]
    ld = [{"@context": "https://schema.org", "@type": "HomeAndConstructionBusiness", "name": "AXIS Rénovation", "url": DOM,
           "telephone": "+33651963788", "areaServed": {"@type": "City", "name": nom},
           "address": {"@type": "PostalAddress", "streetAddress": "3 Rue Manouk Kouzoubachian", "postalCode": "38670", "addressLocality": "Chasse-sur-Rhône", "addressCountry": "FR"}},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Accueil", "item": DOM},
              {"@type": "ListItem", "position": 2, "name": "Zone d'intervention", "item": DOM + "zone-intervention"},
              {"@type": "ListItem", "position": 3, "name": nom, "item": DOM + path}]}]
    s = s.replace("</head>", jsonld(ld) + "</head>", 1)
    open(path + ".html", "w", encoding="utf-8").write(s)

# Page hub « Zone d'intervention »
groups = [("Lyon et Métropole de Lyon", ["lyon", "villeurbanne", "venissieux", "saint-fons", "saint-priest", "oullins", "saint-genis-laval"]),
          ("Sud et Ouest lyonnais", ["brignais", "grigny", "givors"]),
          ("Isère", ["chasse-sur-rhone", "vienne", "bourgoin-jallieu", "villefontaine"])]
cols = "".join(f'<div class="box rv"><h3>{g}</h3><ul class="check" style="margin-top:12px">' + "".join(f'<li><a href="renovation-{v}.html">Rénovation {BY[v][2]}</a></li>' for v in vs) + "</ul></div>" for g, vs in groups)
s = head(TPL, "Zone d'intervention : Lyon, Rhône et Isère | AXIS Rénovation",
         "AXIS Rénovation intervient à Lyon, dans le Rhône et en Isère : Vienne, Givors, Villeurbanne, Bourgoin-Jallieu et alentours. Devis gratuit et sans engagement.", "zone-intervention")
body = ('<main><section class="phead"><div class="wrap"><p class="crumbs"><a href="index.html">Accueil</a> / Zone d\'intervention</p>'
        '<h1 style="font-size:clamp(2.1rem,5vw,3.6rem)">Notre zone d\'intervention</h1>'
        '<p class="lead">Installés à Chasse-sur-Rhône, nous intervenons à Lyon, dans le Rhône et en Isère. Votre commune n\'est pas dans la liste ? Décrivez votre projet, nous vous répondons.</p></div></section>\n'
        f'<section><div class="wrap"><div class="commit">{cols}</div></div></section>\n'
        + main_tail.replace("Décrivez votre projet : rénovation complète", "Décrivez votre projet") + "</main>")
s = s[:s.find("<main>")] + body + s[s.find("</main>") + 7:]
open("zone-intervention.html", "w", encoding="utf-8").write(s)

# Lien « Zone d'intervention » dans le pied de page de toutes les pages
LNK = '<li><a href="zone-intervention.html">Zone d\'intervention</a></li>'
for f in glob.glob("*.html"):
    t = open(f, encoding="utf-8").read()
    if LNK not in t:
        t = t.replace('<li><a href="contact.html">Contact et devis</a></li>', LNK + '<li><a href="contact.html">Contact et devis</a></li>', 1)
        open(f, "w", encoding="utf-8").write(t)


# Décennale : mention « à jour », sans numéro de contrat (détails sur devis et factures)
REPL = {
 "Nos travaux sont couverts conformément à la loi. L'attestation vous est remise avec le devis. ":
 "Assurance décennale à jour. Chaque corps de métier est réalisé par un professionnel assuré pour son activité, et les attestations vous sont remises avec le devis. ",
 "<h3>Assurance décennale</h3><p style=\"margin:10px 0 24px;color:var(--muted)\">L'assureur,":
 "<h3>Assurance décennale</h3><p style=\"margin:10px 0 24px;color:var(--muted)\">Assurance décennale à jour. L'assureur,",
}
for f in glob.glob("*.html"):
    t = open(f, encoding="utf-8").read(); t2 = t
    for a, b in REPL.items(): t2 = t2.replace(a, b)
    if t2 != t: open(f, "w", encoding="utf-8").write(t2)

# Plan du site
pages = sorted(glob.glob("*.html"))
urls = [DOM] + [DOM + p[:-5] for p in pages if p != "index.html"]
open("sitemap.xml", "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
print("ok", len(V), "villes,", len(pages), "pages")
