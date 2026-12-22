# Page « Visualisez votre projet » : le client envoie une photo + ses coordonnées,
# Yannis prépare la simulation lui-même. Idempotent. À lancer après build_villes.py.
import os, re, glob, html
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
        s = re.sub(a, b, s, count=1)
    return s.replace(' aria-current="page"', "")

PROJETS = ["Cuisine", "Salle de bain", "Séjour / salon", "Chambre", "Rénovation complète", "Sols", "Façade (ITE)", "Extension", "Autre"]
STYLES = ["Moderne et épuré", "Bois et chaleureux", "Classique / ancien", "Je ne sais pas encore"]

opts = "".join(f'<option>{p}</option>' for p in PROJETS)
styles = "".join(f'<label class="vz-chip"><input type="radio" name="style" value="{s}"{" checked" if i == 3 else ""}><span>{s}</span></label>' for i, s in enumerate(STYLES))

CSS = """<style>
.vz-steps{list-style:none;padding:0;margin:28px 0 0;display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.vz-steps li{background:#fff;border:1px solid var(--line);border-radius:18px;padding:22px}
.vz-steps b{display:grid;place-items:center;width:38px;height:38px;border-radius:50%;background:var(--green);color:#fff;margin-bottom:12px}
.vz-steps h3{font-size:1.12rem;margin-bottom:6px}
.vz-note{margin-top:18px;font-size:.95rem;color:var(--muted)}
.vz-form{display:grid;grid-template-columns:1fr 1fr;gap:16px 18px;background:#fff;border:1px solid var(--line);border-radius:22px;padding:clamp(20px,3vw,34px)}
.vz-form .full{grid-column:1/-1}
.vz-form label.f{display:grid;gap:6px;font-weight:600}
.vz-form input[type=text],.vz-form input[type=tel],.vz-form input[type=email],.vz-form select,.vz-form textarea{font:inherit;font-size:1.1rem;padding:14px 16px;border:2px solid #C9CFC4;border-radius:14px;background:#fff;color:var(--ink);width:100%;min-height:54px}
.vz-form textarea{min-height:110px}
.vz-form input:focus,.vz-form select:focus,.vz-form textarea:focus{outline:none;border-color:var(--oak)}
.vz-form [aria-invalid=true]{border-color:#E07A5F!important}
.vz-form small{font-weight:500;color:var(--muted)}
.vz-chips{display:flex;flex-wrap:wrap;gap:10px}
.vz-chip input{position:absolute;opacity:0}
.vz-chip span{display:inline-block;padding:11px 16px;border:2px solid #C9CFC4;border-radius:999px;font-weight:600;cursor:pointer}
.vz-chip input:checked+span{border-color:var(--green);background:var(--green);color:#fff}
.vz-wa-info{background:var(--cream);border:1px solid var(--line);border-radius:14px;padding:14px 16px;font-size:1rem;line-height:1.5}
.vz-msg .btn{display:inline-flex;margin:12px 0 6px}
.vz-drop{display:grid;place-items:center;text-align:center;gap:8px;border:2px dashed #B9C2B6;border-radius:18px;padding:26px;cursor:pointer;background:var(--cream)}
.vz-drop strong{font-size:1.1rem}
.vz-drop input{position:absolute;opacity:0;width:1px;height:1px}
.vz-prev{display:flex;gap:10px;flex-wrap:wrap;margin-top:10px}
.vz-prev img{width:96px;height:96px;object-fit:cover;border-radius:12px;border:1px solid var(--line)}
.vz-ok{display:flex;gap:10px;align-items:flex-start;font-size:.95rem}
.vz-ok input{width:22px;height:22px;margin-top:2px;flex:none}
.vz-go{min-height:60px;font-size:1.15rem;margin:0}
.vz-msg{font-size:1.05rem}
.vz-msg.ok{background:var(--sage);border-radius:14px;padding:16px 18px;font-weight:600;color:var(--green)}
.vz-msg.err{color:#B3402A;font-weight:600}
.vz-hp{position:absolute;left:-9999px}
@media(max-width:900px){.vz-steps,.vz-form{grid-template-columns:1fr}}
</style>"""

FORM = f"""<form class="vz-form" name="visualisation" method="POST" novalidate>
<p class="vz-hp"><label>Ne pas remplir <input name="bot-field"></label></p>
<label class="f">Votre projet<select name="projet" required>{opts}</select></label>
<div class="f"><span style="font-weight:600">Style souhaité</span><div class="vz-chips">{styles}</div></div>
<div class="full vz-wa-info"><strong>Et la photo ?</strong> Juste après l'envoi de ce formulaire, un bouton vous permet de nous envoyer la photo de votre pièce sur WhatsApp, en un geste depuis votre téléphone.</div>
<label class="f full">Vos envies <small>(facultatif)</small><textarea name="envies" placeholder="Ex. : cuisine ouverte, façades blanches, plan de travail bois, garder le carrelage…"></textarea></label>
<label class="f">Nom<input type="text" name="nom" autocomplete="family-name" required></label>
<label class="f">Prénom<input type="text" name="prenom" autocomplete="given-name" required></label>
<label class="f">Téléphone<input type="tel" name="telephone" inputmode="tel" autocomplete="tel" placeholder="06 12 34 56 78" required></label>
<label class="f">Ville<input type="text" name="ville" autocomplete="address-level2" placeholder="Ex. : Vienne" required></label>
<label class="f full">Email <small>(facultatif, pour recevoir la simulation)</small><input type="email" name="email" autocomplete="email"></label>
<label class="vz-ok full"><input type="checkbox" name="accord" value="oui" required><span>J'accepte qu'AXIS Rénovation utilise ma photo et mes informations uniquement pour préparer ma simulation et me recontacte au sujet de mon projet. Mes données ne sont ni revendues ni transmises.</span></label>
<button type="submit" class="btn oak vz-go full">Recevoir ma simulation gratuite</button>
<p class="vz-msg full" role="status" aria-live="polite"></p>
</form>"""

JS = r"""<script>
(function(){var f=document.querySelector('.vz-form');if(!f)return;var m=f.querySelector('.vz-msg'),b=f.querySelector('.vz-go');
f.addEventListener('submit',function(ev){ev.preventDefault();m.className='vz-msg full';var ok=true;['nom','prenom','ville'].forEach(function(n){var el=f[n];el.removeAttribute('aria-invalid');if(!el.value.trim()){el.setAttribute('aria-invalid','true');ok=false}});var t=f.telephone;t.removeAttribute('aria-invalid');if(t.value.replace(/\D/g,'').length<10){t.setAttribute('aria-invalid','true');ok=false}
if(!f.accord.checked)ok=false;
if(!ok){m.className='vz-msg err full';m.textContent='Merci de remplir nom, prénom, téléphone et ville, et de cocher l\'accord.';return}
if(f['bot-field'].value)return;b.disabled=true;b.textContent='Envoi en cours…';
var st=(f.querySelector('input[name=style]:checked')||{}).value||'';
var resume='VISUALISATION - '+f.nom.value.trim().toUpperCase()+' '+f.prenom.value.trim()+' - '+f.ville.value.trim()+' - '+f.telephone.value.trim()+' ('+f.projet.value+')';
fetch('https://api.web3forms.com/submit',{method:'POST',headers:{'Content-Type':'application/json','Accept':'application/json'},body:JSON.stringify({access_key:'fa22ba99-3326-4726-bbdf-8ef8ce21c6e9',subject:resume,from_name:'Site AXIS Rénovation',nom:f.nom.value,prenom:f.prenom.value,telephone:f.telephone.value,ville:f.ville.value,email:f.email.value,projet:f.projet.value,style:st,envies:f.envies.value,photos:'Envoyées par WhatsApp',botcheck:''})}).then(function(r){if(!r.ok)throw 0;
[].forEach.call(f.querySelectorAll('label,.vz-go,div.f,.vz-chips,.vz-wa-info'),function(x){x.style.display='none'});
var txt='Bonjour, voici la photo de ma pièce pour la simulation ('+f.projet.value+'). '+f.prenom.value.trim()+' '+f.nom.value.trim()+', '+f.ville.value.trim()+'.';
m.className='vz-msg ok full';m.innerHTML='';var p=document.createElement('p');p.textContent='Merci '+f.prenom.value.trim()+' ! Votre demande est bien reçue. Dernière étape : envoyez-nous la photo de votre pièce.';m.appendChild(p);
var a=document.createElement('a');a.className='btn oak';a.href='https://wa.me/33651963788?text='+encodeURIComponent(txt);a.target='_blank';a.rel='noopener';a.textContent='Envoyer ma photo sur WhatsApp';m.appendChild(a);
var q=document.createElement('p');q.style.fontSize='.95rem';q.textContent='Pas de WhatsApp ? Envoyez-la par SMS au 06 51 96 37 88.';m.appendChild(q)
}).catch(function(){b.disabled=false;b.textContent='Recevoir ma simulation gratuite';m.className='vz-msg err full';m.textContent='Petit souci d\'envoi. Appelez-nous ou écrivez-nous sur WhatsApp au 06 51 96 37 88.'})})})();
</script>"""

title = "Visualisez votre projet de rénovation avant les travaux | AXIS Rénovation"
desc = "Envoyez une photo de votre pièce : nous vous préparons gratuitement une simulation de votre future cuisine, salle de bain ou séjour. Lyon, Vienne, Isère."
s = head(TPL, title, desc, "visualisez-votre-projet")
s = s.replace("</head>", CSS + "</head>", 1)
main_tail = TPL[TPL.find('<section class="dark">'):TPL.find("</main>")]
tail = main_tail[main_tail.find('<section class="sage">'):] if '<section class="sage">' in main_tail else ""
tail = re.sub(r'<section class="cream" id="projet">.*?</section>', "", tail, flags=re.S)
body = ('<main><section class="phead"><div class="wrap"><p class="crumbs"><a href="index.html">Accueil</a> / Visualisez votre projet</p>'
        '<h1 style="font-size:clamp(2.1rem,5vw,3.6rem)">Visualisez votre projet avant les travaux</h1>'
        '<p class="lead">Envoyez-nous une photo de votre pièce. Nous vous préparons gratuitement une simulation de ce qu\'elle pourrait devenir, puis nous en parlons ensemble.</p>'
        '<ol class="vz-steps"><li><b>1</b><h3>Une photo de votre pièce</h3><p>Prise avec votre téléphone, en 30 secondes.</p></li>'
        '<li><b>2</b><h3>Votre simulation</h3><p>Nous préparons une image de votre future pièce selon vos envies.</p></li>'
        '<li><b>3</b><h3>On en parle</h3><p>Nous vous rappelons, venons voir sur place et vous remettons un devis détaillé.</p></li></ol>'
        '<p class="vz-note">La simulation est une image créée par ordinateur, à titre indicatif : elle sert à imaginer le projet, pas à le reproduire à l\'identique. Gratuit et sans engagement.</p></div></section>\n'
        f'<section id="simulation"><div class="wrap" style="max-width:860px">{FORM}</div></section>\n'
        + tail + "</main>")
s = s[:s.find("<main>")] + body + s[s.find("</main>") + 7:]
s = s.replace('href="#projet"', 'href="#simulation"')
s = s.replace("</body>", JS + "</body>", 1)
with open("visualisez-votre-projet.html", "w", encoding="utf-8") as fh: fh.write(s)

# Liens : pied de page + bloc sur l'accueil (avant « Réalisations »)
LNK = '<li><a href="visualisez-votre-projet.html">Visualisez votre projet</a></li>'
BAND = ('<section class="sage" id="visualiser"><div class="wrap"><div class="inline-cta rv" style="justify-content:space-between;flex-wrap:wrap;gap:18px">'
        '<div><span class="eyebrow">Nouveau</span><h2 style="margin:10px 0 8px;font-size:clamp(1.9rem,3.6vw,2.6rem)">Visualisez votre projet avant les travaux</h2>'
        '<p class="lead" style="font-size:1.08rem">Envoyez une photo de votre pièce : nous vous préparons gratuitement une simulation de votre future cuisine, salle de bain ou séjour.</p></div>'
        '<a class="btn oak" href="visualisez-votre-projet.html">Envoyer ma photo</a></div></div></section>\n')
for f in glob.glob("*.html"):
    t = open(f, encoding="utf-8").read(); t2 = t
    if LNK not in t2:
        t2 = t2.replace('<li><a href="realisations.html">Réalisations</a></li><li><a href="aides-cee.html">Aides et financement', '<li><a href="realisations.html">Réalisations</a></li>' + LNK + '<li><a href="aides-cee.html">Aides et financement', 1)
    if f == "index.html" and 'id="visualiser"' not in t2:
        k = t2.find('<section class="cream"><div class="wrap"><div class="sec-head rv"><span class="eyebrow">Réalisations</span>')
        if k > 0: t2 = t2[:k] + BAND + t2[k:]
    if t2 != t:
        with open(f, "w", encoding="utf-8") as fh: fh.write(t2)

pages = sorted(glob.glob("*.html"))
urls = [DOM] + [DOM + p[:-5] for p in pages if p != "index.html"]
with open("sitemap.xml", "w", encoding="utf-8") as fh:
    fh.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
print("ok visualisez-votre-projet,", len(pages), "pages")
