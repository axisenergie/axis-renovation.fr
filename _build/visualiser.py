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

FORM = f"""<form class="vz-form" name="visualisation" method="POST" data-netlify="true" netlify-honeypot="bot-field" enctype="multipart/form-data" novalidate>
<input type="hidden" name="form-name" value="visualisation">
<p class="vz-hp"><label>Ne pas remplir <input name="bot-field"></label></p>
<label class="f">Votre projet<select name="projet" required>{opts}</select></label>
<div class="f"><span style="font-weight:600">Style souhaité</span><div class="vz-chips">{styles}</div></div>
<div class="full"><label class="vz-drop" for="vz-photo"><strong>Ajouter une photo de votre pièce</strong><span>Prenez la pièce en entier, de jour, depuis l'entrée. Jusqu'à 2 photos.</span><span class="btn" style="margin:6px 0 0">Choisir une photo</span>
<input id="vz-photo" type="file" name="photo" accept="image/*" required></label>
<input id="vz-photo2" type="file" name="photo2" accept="image/*" hidden>
<div class="vz-prev" aria-live="polite"></div></div>
<label class="f full">Vos envies <small>(facultatif)</small><textarea name="envies" placeholder="Ex. : cuisine ouverte, façades blanches, plan de travail bois, garder le carrelage…"></textarea></label>
<label class="f">Nom<input type="text" name="nom" autocomplete="family-name" required></label>
<label class="f">Prénom<input type="text" name="prenom" autocomplete="given-name" required></label>
<label class="f">Téléphone<input type="tel" name="telephone" inputmode="tel" autocomplete="tel" placeholder="06 12 34 56 78" required></label>
<label class="f">Ville<input type="text" name="ville" autocomplete="address-level2" placeholder="Ex. : Vienne" required></label>
<label class="f full">Email <small>(facultatif, pour recevoir la simulation)</small><input type="email" name="email" autocomplete="email"></label>
<label class="vz-ok full"><input type="checkbox" name="accord" value="oui" required><span>J'accepte qu'AXIS Rénovation utilise ma photo uniquement pour préparer ma simulation et me recontacte au sujet de mon projet. Mes données ne sont ni revendues ni transmises.</span></label>
<button type="submit" class="btn oak vz-go full">Recevoir ma simulation gratuite</button>
<p class="vz-msg full" role="status" aria-live="polite"></p>
</form>"""

JS = r"""<script>
(function(){var f=document.querySelector('.vz-form');if(!f)return;var p1=f.querySelector('#vz-photo'),p2=f.querySelector('#vz-photo2'),pv=f.querySelector('.vz-prev'),m=f.querySelector('.vz-msg'),b=f.querySelector('.vz-go'),files=[];
function shrink(file){return new Promise(function(res){if(!file||!/^image\//.test(file.type)){res(file);return}var r=new FileReader();r.onload=function(){var im=new Image();im.onload=function(){var M=1800,w=im.width,h=im.height,k=Math.min(1,M/Math.max(w,h));var c=document.createElement('canvas');c.width=Math.round(w*k);c.height=Math.round(h*k);c.getContext('2d').drawImage(im,0,0,c.width,c.height);c.toBlob(function(bl){res(bl?new File([bl],(file.name||'photo').replace(/\.\w+$/,'')+'.jpg',{type:'image/jpeg'}):file)},'image/jpeg',.82)};im.onerror=function(){res(file)};im.src=r.result};r.readAsDataURL(file)})}
function show(){pv.innerHTML='';files.forEach(function(x){var i=document.createElement('img');i.alt='Photo envoyée';i.src=URL.createObjectURL(x);pv.appendChild(i)});var d=f.querySelector('.vz-drop strong');d.textContent=files.length?(files.length+' photo'+(files.length>1?'s':'')+' ajoutée'+(files.length>1?'s':'')+(files.length<2?' — vous pouvez en ajouter une 2e':'')):'Ajouter une photo de votre pièce'}
p1.addEventListener('change',function(){var x=p1.files[0];if(!x)return;if(files.length>=2)files=[];files.push(x);p1.value='';show()});
f.addEventListener('submit',function(ev){ev.preventDefault();m.className='vz-msg full';var ok=true;['nom','prenom','ville'].forEach(function(n){var el=f[n];el.removeAttribute('aria-invalid');if(!el.value.trim()){el.setAttribute('aria-invalid','true');ok=false}});var t=f.telephone;t.removeAttribute('aria-invalid');if(t.value.replace(/\D/g,'').length<10){t.setAttribute('aria-invalid','true');ok=false}
if(!files.length){ok=false;f.querySelector('.vz-drop').style.borderColor='#E07A5F'}if(!f.accord.checked)ok=false;
if(!ok){m.className='vz-msg err full';m.textContent='Merci d\'ajouter une photo, de remplir nom, prénom, téléphone et ville, et de cocher l\'accord.';return}
if(f['bot-field'].value)return;b.disabled=true;b.textContent='Envoi en cours…';
Promise.all(files.map(shrink)).then(function(sm){var fd=new FormData();['form-name','projet','envies','nom','prenom','telephone','ville','email'].forEach(function(n){fd.append(n,f[n].value)});fd.append('style',(f.querySelector('input[name=style]:checked')||{}).value||'');fd.append('accord','oui');fd.append('photo',sm[0]);if(sm[1])fd.append('photo2',sm[1]);
var nf=fetch('/',{method:'POST',body:fd}).then(function(r){return r.ok}).catch(function(){return false});
var resume='VISUALISATION - '+f.nom.value.trim().toUpperCase()+' '+f.prenom.value.trim()+' - '+f.ville.value.trim()+' - '+f.telephone.value.trim()+' ('+f.projet.value+')';
var wf=fetch('https://api.web3forms.com/submit',{method:'POST',headers:{'Content-Type':'application/json','Accept':'application/json'},body:JSON.stringify({access_key:'fa22ba99-3326-4726-bbdf-8ef8ce21c6e9',subject:resume,from_name:'Site AXIS Rénovation',nom:f.nom.value,prenom:f.prenom.value,telephone:f.telephone.value,ville:f.ville.value,email:f.email.value,projet:f.projet.value,style:(f.querySelector('input[name=style]:checked')||{}).value,envies:f.envies.value,photos:'Voir les photos dans Netlify > Forms > visualisation',botcheck:''})}).then(function(r){return r.ok}).catch(function(){return false});
return Promise.all([nf,wf])}).then(function(r){if(r[0]||r[1]){[].forEach.call(f.querySelectorAll('label,.vz-go,.full>.vz-drop,.vz-prev,div.f,.vz-chips'),function(x){x.style.display='none'});m.className='vz-msg ok full';m.textContent='Merci '+f.prenom.value.trim()+' ! Votre demande est bien reçue. Nous préparons votre simulation et vous rappelons rapidement.'+(r[0]?'':' Pour nous envoyer la photo, vous pouvez aussi l\'envoyer sur WhatsApp au 06 51 96 37 88.')}else{throw 0}}).catch(function(){b.disabled=false;b.textContent='Recevoir ma simulation gratuite';m.className='vz-msg err full';m.textContent='Petit souci d\'envoi. Envoyez-nous votre photo sur WhatsApp au 06 51 96 37 88.'})})})();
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
