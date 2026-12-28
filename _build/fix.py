# Corrections SEO et conformité du site AXIS Rénovation (idempotent)
import re, glob, os, json, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public"))
DOM = sys.argv[1].rstrip("/") + "/" if len(sys.argv) > 1 else "https://__DOMAIN__/"

TITLES = {
 "index.html": "Entreprise de rénovation et travaux à Lyon et en Isère | AXIS",
 "renovation-complete.html": "Rénovation complète de maison et d'appartement à Lyon et Vienne | AXIS Rénovation",
 "cuisine.html": "Rénovation de cuisine à Lyon, Vienne et en Isère | AXIS Rénovation",
 "salle-de-bain.html": "Rénovation de salle de bain à Lyon, Vienne et en Isère | AXIS Rénovation",
 "sols.html": "Rénovation des sols : carrelage, parquet à Lyon et Vienne | AXIS Rénovation",
 "electricite.html": "Électricien rénovation et mise aux normes à Lyon et Vienne | AXIS Rénovation",
 "plomberie-chauffage.html": "Plomberie et chauffage en rénovation à Lyon et Vienne | AXIS Rénovation",
 "extension.html": "Extension et agrandissement de maison à Lyon et en Isère | AXIS Rénovation",
 "ite-isolation-exterieure.html": "Isolation thermique par l'extérieur (ITE) à Lyon et en Isère | AXIS Rénovation",
 "isolation-combles.html": "Isolation des combles à Lyon, Vienne et en Isère | AXIS Rénovation",
 "pompe-a-chaleur.html": "Pompe à chaleur avec prime CEE à Lyon et en Isère | AXIS Rénovation",
 "photovoltaique.html": "Panneaux photovoltaïques à Lyon, Vienne et en Isère | AXIS Rénovation",
 "metiers.html": "Nos métiers : rénovation, extension, isolation, énergies | AXIS Rénovation",
 "realisations.html": "Réalisations : chantiers de rénovation avant/après | AXIS Rénovation",
 "aides-cee.html": "Aides à la rénovation et prime CEE | AXIS Rénovation",
 "a-propos.html": "À propos : votre entreprise de rénovation près de Lyon | AXIS Rénovation",
 "contact.html": "Devis gratuit de rénovation à Lyon, Vienne et en Isère | AXIS Rénovation",
 "mentions-legales.html": "Mentions légales | AXIS Rénovation",
}

def fix(s, f):
    # 1. Pompe à chaleur « à 1 € » -> prime CEE
    s = s.replace("Pompe à chaleur à 1 €", "Pompe à chaleur avec prime CEE")
    s = s.replace("pompe à chaleur à 1 €", "pompe à chaleur avec prime CEE")
    s = s.replace("L'offre à 1 € est possible selon votre éligibilité aux aides en vigueur : nous vérifions votre situation avant tout devis.",
                  "Le montant de la prime CEE dépend de vos revenus et de votre logement : nous vérifions votre éligibilité avant tout devis, et le montant figure sur celui-ci.")
    s = re.sub(r"Offre à 1 € selon[^\"<.]*\.?", "Prime CEE selon vos revenus, vérifiée avant tout devis.", s)
    s = re.sub(r"(?:l'|L')?offre à 1 €", "la prime CEE", s)
    # 2. Titres de page
    if f in TITLES:
        s = re.sub(r"<title>.*?</title>", "<title>" + TITLES[f].replace("'", "&#39;") + "</title>", s, count=1)
    # 3. Mentions provisoires visibles
    s = s.replace('<span class="tag">N° de contrat et assureur à renseigner avant mise en ligne</span>', "")
    s = re.sub(r"<[^<>]*>\s*(?:<b>)?\s*Durée du chantier\s*:?\s*(?:</b>)?\s*à renseigner\s*</[a-z]+>", "", s)
    s = re.sub(r"<[^<>]*>\s*(?:<b>)?\s*(?:Puissance et équipements|Avis du client)\s*:?\s*(?:</b>)?\s*à (?:renseigner|ajouter)\s*</[a-z]+>", "", s)
    s = re.sub(r"<[^<>]*>\s*(?:<b>)?\s*Travaux réalisés\s*:?\s*(?:</b>)?\s*(?:à renseigner|voir le descriptif ci-dessus)\s*</[a-z]+>", "", s)
    s = s.replace("Photos et vidéos à ajouter après les premiers chantiers. Toute image générée par ordinateur sera clairement indiquée « simulation ».", "Photos et vidéo issues de nos chantiers réels. Toute image générée par ordinateur sera clairement indiquée « simulation ».")
    s = s.replace("Assureur : [à renseigner]. Contrat n° : [à renseigner]. Couverture géographique : [à renseigner].",
                  "L'assureur, le numéro de contrat et la couverture géographique figurent sur chaque devis et chaque facture.")
    s = s.replace("Médiateur : [à renseigner].", "Médiateur : en cours de désignation, ses coordonnées seront indiquées ici.")
    s = s.replace("[à renseigner à la mise en ligne]", "Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, États-Unis (cloudflare.com).")
    s = s.replace("Netlify, Inc., 512 2nd Street, Suite 200, San Francisco, CA 94107, États-Unis (netlify.com).", "Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, États-Unis (cloudflare.com).")
    # 4. Intro plus courte : le contenu apparaît presque tout de suite
    def d(m):
        v = float(m.group(1))
        return f"--d:{max(0.05, round(v - 1.9, 2)) if v >= 1.9 else v}s"
    s = re.sub(r"--d:([0-9.]+)s", d, s)
    # 5. Balises SEO : canonical, Open Graph, données structurées
    url = DOM + ("" if f == "index.html" else f.replace(".html", ""))
    s = re.sub(r'\n?<link rel="canonical"[^>]*>|\n?<meta property="og:[^>]*>|\n?<meta name="twitter:card"[^>]*>|\n?<script type="application/ld\+json" data-seo>.*?</script>', "", s, flags=re.S)
    title = re.search(r"<title>(.*?)</title>", s).group(1)
    desc_m = re.search(r'<meta name="description" content="([^"]*)"[^>]*>', s)
    desc = desc_m.group(1) if desc_m else ""
    head = (f'\n<link rel="canonical" href="{url}">'
            f'\n<meta property="og:type" content="website"><meta property="og:locale" content="fr_FR">'
            f'\n<meta property="og:site_name" content="AXIS Rénovation"><meta property="og:url" content="{url}">'
            f'\n<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">'
            f'\n<meta property="og:image" content="{DOM}img/partage.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
            f'\n<meta name="twitter:card" content="summary_large_image">')
    if f == "index.html":
        ld = {"@context": "https://schema.org", "@type": "HomeAndConstructionBusiness", "@id": DOM + "#entreprise",
              "name": "AXIS Rénovation", "url": DOM, "image": DOM + "img/partage.jpg",
              "telephone": "+33651963788", "email": "axis.energie.contact@gmail.com",
              "address": {"@type": "PostalAddress", "streetAddress": "3 Rue Manouk Kouzoubachian", "postalCode": "38670", "addressLocality": "Chasse-sur-Rhône", "addressCountry": "FR"},
              "areaServed": ["Lyon", "Vienne", "Chasse-sur-Rhône", "Givors", "Isère", "Rhône"],
              "openingHoursSpecification": [{"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], "opens": "08:00", "closes": "18:00"}],
              "priceRange": "Devis gratuit"}
        head += '\n<script type="application/ld+json" data-seo>' + json.dumps(ld, ensure_ascii=False) + "</script>"
    if desc_m:
        s = s.replace(desc_m.group(0), desc_m.group(0) + head, 1)
    else:
        s = s.replace("</title>", "</title>" + head, 1)
    # 6. Titre principal de l'accueil avec mots-clés et villes
    if f == "index.html":
        s = s.replace("Votre projet, <em>entre de bonnes mains.</em>", "Votre rénovation d'intérieur <em>à Lyon et en Isère.</em>")
    # 7. Balises d'en-tête dans <head> (et non dans <body>)
    if "</head><body>" in s.split("<title>")[0]:
        pre, post = s.split("<title>", 1)
        pre = pre.replace("</head><body>", "", 1)
        i = post.find("<header")
        if i > 0:
            post = post[:i] + "</head><body>\n" + post[i:]
            s = pre + "<title>" + post
    s = s.replace("<html>", '<html lang="fr">', 1)
    return s

for f in sorted(glob.glob("*.html")):
    s = open(f, encoding="utf-8").read()
    n = fix(s, f)
    open(f, "w", encoding="utf-8").write(n)

# 7. Intro (CSS) raccourcie
c = open("style.css", encoding="utf-8").read()
c = c.replace("animation:introOut .95s cubic-bezier(.75,0,.2,1) 1.9s forwards", "animation:introOut .5s cubic-bezier(.75,0,.2,1) .15s forwards")
open("style.css", "w", encoding="utf-8").write(c)

# 8. Formulaire branché sur Web3Forms (même service que le site pompe à chaleur)
j = open("script.js", encoding="utf-8").read()
j = j.replace("var PREVIEW=true;", "var PREVIEW=false;")
old = re.search(r"try\{fetch\(LEAD_ENDPOINT.*?\}catch\(e\)\{\}", j)
if old:
    j = j.replace(old.group(0), "try{var msg=rows.map(function(x){return x[0]==='##'?'\\n== '+x[1]+' ==':x[0]+' : '+x[1]}).join('\\n');"
        "fetch('https://api.web3forms.com/submit',{method:'POST',headers:{'Content-Type':'application/json','Accept':'application/json'},body:JSON.stringify({access_key:'fa22ba99-3326-4726-bbdf-8ef8ce21c6e9',subject:'Nouvelle demande AXIS Rénovation - '+(payload.prenom||'')+' '+(payload.tel||''),from_name:'Site AXIS Rénovation',botcheck:'',page:payload.page,prenom:payload.prenom,telephone:payload.tel,email:payload.mail,contact_prefere:payload.contact,moment:payload.moment,message:msg})})}catch(e){}")
open("script.js", "w", encoding="utf-8").write(j)

# 9. Plan du site et robots
pages = [f for f in sorted(glob.glob("*.html"))]
urls = [DOM] + [DOM + p.replace(".html", "") for p in pages if p != "index.html"]
open("sitemap.xml", "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
open("robots.txt", "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\n\nSitemap: {DOM}sitemap.xml\n")
print("ok", len(pages), "pages")
