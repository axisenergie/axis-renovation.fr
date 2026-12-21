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
GEO = {"lyon": (4.835, 45.764), "villeurbanne": (4.880, 45.771), "venissieux": (4.886, 45.697), "saint-fons": (4.857, 45.708),
       "saint-priest": (4.940, 45.696), "oullins": (4.807, 45.714), "saint-genis-laval": (4.793, 45.695), "brignais": (4.754, 45.674),
       "grigny": (4.790, 45.609), "givors": (4.769, 45.590), "chasse-sur-rhone": (4.800, 45.579), "vienne": (4.874, 45.525),
       "bourgoin-jallieu": (5.274, 45.586), "villefontaine": (5.150, 45.613)}
LBL = {"lyon": (-10, -12, "end"), "villeurbanne": (10, -10, "start"), "venissieux": (0, 19, "middle"), "saint-priest": (10, 5, "start"),
       "oullins": (-10, 2, "end"), "brignais": (-10, 4, "end"), "givors": (-10, 4, "end"), "vienne": (10, 5, "start"),
       "villefontaine": (0, -12, "middle"), "bourgoin-jallieu": (6, -12, "end")}
X = lambda lon: round(40 + (lon - 4.70) * 780, 1)
Y = lambda lat: round(30 + (45.80 - lat) * 1250, 1)
river = [(4.832, 45.80), (4.835, 45.76), (4.842, 45.73), (4.822, 45.70), (4.800, 45.655), (4.785, 45.615), (4.775, 45.590), (4.800, 45.570), (4.850, 45.545), (4.872, 45.520), (4.860, 45.50)]
rp = "M" + " L".join(f"{X(a)} {Y(b)}" for a, b in river)
dots = ""
for k, (lo, la) in GEO.items():
    x, y = X(lo), Y(la)
    if k == "chasse-sur-rhone":
        dots += (f'<a href="renovation-{k}.html"><circle cx="{x}" cy="{y}" r="17" fill="#B88A4A" opacity=".18"/><circle cx="{x}" cy="{y}" r="7.5" fill="#1E3228" stroke="#B88A4A" stroke-width="3"/>'
                 f'<text x="{x+16}" y="{y+18}" class="zl zh">Chasse-sur-Rhône</text><text x="{x+16}" y="{y+33}" class="zs">Notre siège</text></a>')
        continue
    dots += f'<a href="renovation-{k}.html"><circle cx="{x}" cy="{y}" r="5" fill="#fff" stroke="#1E3228" stroke-width="2.2"/>'
    if k in LBL:
        dx, dy, an = LBL[k]; dots += f'<text x="{x+dx}" y="{y+dy}" text-anchor="{an}" class="zl">{BY[k][1]}</text>'
    dots += "</a>"
MAP = (f'<svg viewBox="0 0 520 400" role="img" aria-label="Carte de notre zone d\'intervention entre Lyon, Vienne et le Nord-Isère" class="zmap">'
       f'<rect width="520" height="400" rx="22" fill="#E9EEE6"/>'
       f'<path d="{rp}" fill="none" stroke="#9DB7C4" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" opacity=".7"/>'
       f'<text x="{X(4.856)}" y="{Y(45.735)}" class="zr" transform="rotate(80 {X(4.856)} {Y(45.735)})">Rhône</text>'
       f'<text x="36" y="372" class="zd">RHÔNE (69)</text><text x="484" y="372" text-anchor="end" class="zd">ISÈRE (38)</text>{dots}</svg>')
groups = [("Lyon et sa métropole", "Appartements anciens, copropriétés, maisons de ville.", ["lyon", "villeurbanne", "venissieux", "saint-fons", "saint-priest", "oullins", "saint-genis-laval"]),
          ("Sud et Ouest lyonnais", "Maisons individuelles, agrandissements, isolation.", ["brignais", "grigny", "givors"]),
          ("Isère", "Notre base, de la vallée du Rhône au Nord-Isère.", ["chasse-sur-rhone", "vienne", "bourgoin-jallieu", "villefontaine"])]
DEPN = {"Rhône": "69", "Isère": "38"}
cards = ""
for g, txt, vs in groups:
    tiles = "".join(f'<a class="ztile" href="renovation-{v}.html"><span>{BY[v][1]}</span><small>{DEPN[BY[v][3]]}</small><i aria-hidden="true">→</i></a>' for v in vs)
    cards += f'<div class="zcard rv"><div class="zhead"><h3>{g}</h3><p>{txt}</p><span class="zn">{len(vs)} communes</span></div><div class="ztiles">{tiles}</div></div>'
CSS = ("<style>.zintro{display:grid;grid-template-columns:1.05fr .95fr;gap:clamp(28px,5vw,64px);align-items:center}"
       ".zmap{width:100%;height:auto;display:block}.zmap a{cursor:pointer}.zmap a:hover circle{fill:#B88A4A}"
       ".zl{font:600 13px Figtree,Arial,sans-serif;fill:#1B2620}.zh{font-size:14px;font-weight:700}.zs{font:12px Figtree,Arial,sans-serif;fill:#8A5A2B}"
       ".zr{font:italic 12px Figtree,Arial,sans-serif;fill:#6E8E9C;letter-spacing:.1em}.zd{font:700 11px Figtree,Arial,sans-serif;fill:#55645A;letter-spacing:.14em}"
       ".zpts{list-style:none;padding:0;margin:26px 0 0;display:grid;gap:16px}.zpts li{display:flex;gap:14px;align-items:flex-start}"
       ".zpts b{flex:none;width:34px;height:34px;border-radius:50%;background:var(--green);color:#fff;display:grid;place-items:center;font-size:.85rem}"
       ".zgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:22px;align-items:start}"
       ".zcard{background:#fff;border:1px solid var(--line);border-radius:22px;overflow:hidden;box-shadow:0 18px 40px -30px rgba(30,50,40,.45)}"
       ".zhead{background:var(--green);color:#fff;padding:26px 26px 22px;position:relative}.zhead h3{font-size:1.35rem}.zhead p{color:#C9D3CB;margin-top:6px;font-size:.95rem}"
       ".zn{display:inline-block;margin-top:14px;font-size:.75rem;letter-spacing:.12em;text-transform:uppercase;font-weight:700;color:var(--oak)}"
       ".ztiles{padding:14px;display:grid;gap:8px}"
       ".ztile{display:flex;align-items:center;gap:10px;padding:13px 16px;border:1px solid var(--line);border-radius:14px;text-decoration:none;font-weight:600;transition:border-color .2s,background .2s,transform .2s}"
       ".ztile span{flex:1}.ztile small{font-size:.75rem;color:var(--muted);border:1px solid var(--line);border-radius:999px;padding:1px 8px;font-weight:700}"
       ".ztile i{font-style:normal;color:var(--oak-d);transition:transform .2s}.ztile:hover{border-color:var(--oak);background:var(--cream)}.ztile:hover i{transform:translateX(4px)}"
       ".zcta{margin-top:40px;background:var(--cream);border-radius:22px;padding:clamp(22px,3vw,34px);display:flex;gap:20px;align-items:center;justify-content:space-between;flex-wrap:wrap}"
       ".zcta .btn{margin:0}"
       "@media(max-width:900px){.zintro,.zgrid{grid-template-columns:1fr}}</style>")
s = head(TPL, "Zone d'intervention : Lyon, Rhône et Isère | AXIS Rénovation",
         "AXIS Rénovation intervient à Lyon, dans le Rhône et en Isère : Vienne, Givors, Villeurbanne, Bourgoin-Jallieu et alentours. Devis gratuit et sans engagement.", "zone-intervention")
s = s.replace("</head>", CSS + "</head>", 1)
body = ('<main><section class="phead"><div class="wrap"><p class="crumbs"><a href="index.html">Accueil</a> / Zone d\'intervention</p>'
        '<h1 style="font-size:clamp(2.1rem,5vw,3.6rem)">Notre zone d\'intervention</h1>'
        '<p class="lead">De Lyon au Nord-Isère, en passant par la vallée du Rhône : nous venons chez vous, visitons le logement et vous remettons un devis détaillé, gratuitement.</p></div></section>\n'
        f'<section><div class="wrap zintro"><div class="rv">{MAP}</div><div class="rv"><span class="eyebrow">Installés à Chasse-sur-Rhône</span>'
        '<h2 style="margin:14px 0 10px;font-size:clamp(2rem,3.6vw,2.8rem)">Entre Lyon et Vienne, au cœur de la vallée du Rhône</h2>'
        '<p class="lead" style="font-size:1.08rem">Notre siège est idéalement placé pour intervenir rapidement dans le Rhône comme en Isère.</p>'
        '<ul class="zpts"><li><b>1</b><span><strong>Visite gratuite</strong> dans toute la zone, avant tout devis.</span></li>'
        '<li><b>2</b><span><strong>Un seul interlocuteur</strong> du premier rendez-vous à la remise des clés.</span></li>'
        '<li><b>3</b><span><strong>Joignables 7 jours sur 7</strong>, même après la fin du chantier.</span></li></ul></div></div></section>\n'
        f'<section class="sage"><div class="wrap"><div class="sec-head rv"><span class="eyebrow">Les communes</span><h2>Choisissez votre commune</h2></div>'
        f'<div class="zgrid">{cards}</div>'
        '<div class="zcta rv"><div><h3>Votre commune n\'est pas dans la liste ?</h3><p style="color:var(--muted);margin-top:6px">Nous intervenons aussi dans les communes voisines. Décrivez votre projet, nous vous répondons.</p></div>'
        '<a class="btn" href="#projet">Décrire mon projet</a></div></div></section>\n'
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

# « Garantis au-delà de la décennale » -> suivi et SAV (promesse non tenable légalement)
REPL2 = {
 "</svg> Garantis au-delà de la décennale</li>": "</svg> Suivi et SAV après la remise des clés</li>",
 "<b>Garantis au-delà de la décennale.</b> Nos chantiers sont garantis au-delà de ce que la loi impose.":
 "<b>Suivi et SAV après le chantier.</b> Une question ou un réglage après les travaux : nous revenons vers vous.",
 "<h3>Garantis au-delà de la décennale</h3><p>Nos chantiers restent garantis au-delà de la garantie légale. <span class=\"tag\">Durée et conditions précisées dans le devis</span>":
 "<h3>Suivi et SAV même après la remise des clés</h3><p>Nous ne disparaissons pas une fois le chantier terminé : un souci, un réglage, une question, nous revenons vers vous.",
 "<h3>Garantis, et joignables 7 jours sur 7</h3>": "<h3>Suivi, et joignables 7 jours sur 7</h3>",
 "Garantis au-delà de la décennale, et joignables 7 jours sur 7, même après la remise des clés.":
 "Suivi et SAV même après la remise des clés, et joignables 7 jours sur 7.",
}
for f in glob.glob("*.html"):
    t = open(f, encoding="utf-8").read(); t2 = t
    for a, b in REPL2.items(): t2 = t2.replace(a, b)
    if t2 != t: open(f, "w", encoding="utf-8").write(t2)

# Plan du site
pages = sorted(glob.glob("*.html"))
urls = [DOM] + [DOM + p[:-5] for p in pages if p != "index.html"]
open("sitemap.xml", "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
print("ok", len(V), "villes,", len(pages), "pages")
