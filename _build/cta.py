# Bloc « Parlons de votre projet » (rappel en 2 champs + appel + WhatsApp) sur les pages métiers et villes — idempotent
import os, re, glob, html
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public"))
SKIP = {"index.html", "contact.html", "a-propos.html", "aides-cee.html", "mentions-legales.html", "metiers.html", "realisations.html", "zone-intervention.html"}

def block(sujet):
    s = html.escape(sujet, quote=True)
    return (f'<section class="rappel" id="rappel"><div class="wrap"><div class="rp-in">'
            f'<div class="rp-l"><span class="eyebrow">{s}</span><h2>Parlons de votre projet</h2>'
            '<p class="rp-sub">Le plus simple : laissez vos coordonnées, <strong>nous vous rappelons</strong>. C\'est gratuit et sans engagement.</p>'
            f'<form class="rp-form" data-sujet="{s}" novalidate>'
            '<label>Nom<input name="nom" autocomplete="family-name" required></label>'
            '<label>Prénom<input name="prenom" autocomplete="given-name" required></label>'
            '<label>Téléphone<input name="tel" type="tel" inputmode="tel" autocomplete="tel" placeholder="06 12 34 56 78" required></label>'
            '<label>Ville<input name="ville" autocomplete="address-level2" placeholder="Ex. : Vienne" required></label>'
            '<input type="checkbox" name="botcheck" class="rp-hp" tabindex="-1" aria-hidden="true">'
            '<button type="submit" class="btn oak rp-go">Être rappelé gratuitement</button>'
            '<p class="rp-msg" role="status" aria-live="polite"></p></form></div>'
            '<div class="rp-r"><p class="rp-or">Vous préférez nous joindre directement ?</p>'
            '<a class="rp-big" href="tel:+33651963788"><span class="rp-ic" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg></span><span><small>Appelez-nous</small>06 51 96 37 88</span></a>'
            '<a class="rp-big rp-wa" href="https://wa.me/33651963788" target="_blank" rel="noopener"><span class="rp-ic" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 21l1.7-5A8.5 8.5 0 1 1 8 19.3z"/><path d="M9 9.5c0 3 2.5 5.5 5.5 5.5l1-1.6-2-1-1 .8a4 4 0 0 1-1.7-1.7l.8-1-1-2z"/></svg></span><span><small>Écrivez-nous sur</small>WhatsApp</span></a>'
            '<a class="rp-big rp-write" href="#projet"><span class="rp-ic" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h4"/></svg></span><span><small>Vous préférez écrire ?</small>Décrire mon projet en détail<em>Formulaire guidé en 30 secondes. Nous revenons vers vous rapidement.</em></span><b class="rp-arr" aria-hidden="true">→</b></a>'
            '<p class="rp-h">Du lundi au samedi, de 8h à 18h</p></div></div></div></section>')

n = 0
for f in sorted(glob.glob("*.html")):
    if f in SKIP: continue
    s = open(f, encoding="utf-8").read()
    s = re.sub(r'\n?<section class="rappel" id="rappel">.*?</section>', '', s, flags=re.S)
    if 'id="projet"' not in s: continue
    i = s.find('<section><div class="wrap grid2">')
    if i < 0: continue
    j = s.find("</section>", i) + len("</section>")
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
    sujet = re.sub("<[^>]+>", "", h1.group(1)).strip() if h1 else "Votre projet"
    s = s[:j] + "\n" + block(sujet) + s[j:]
    with open(f, "w", encoding="utf-8") as fh: fh.write(s)
    n += 1

CSS = """
/* rappel-cta */
.rappel{background:var(--cream);color:var(--ink);border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding-block:clamp(44px,6vw,76px)}
.rappel .eyebrow{color:var(--oak-d)}
.rp-in{display:grid;grid-template-columns:1.15fr .85fr;gap:clamp(28px,5vw,64px);align-items:center}
.rappel h2{color:var(--ink);margin:10px 0 12px}
.rp-sub{font-size:1.15rem;color:var(--muted);max-width:46ch}
.rp-form{margin-top:24px;display:grid;grid-template-columns:1fr 1fr;gap:14px 16px;align-items:end}
.rp-form label{display:grid;gap:6px;font-weight:600;font-size:1rem;color:var(--ink)}
.rp-form input{font:inherit;font-size:1.15rem;padding:15px 16px;border-radius:14px;border:2px solid #C9CFC4;background:#fff;color:var(--ink);min-height:56px;width:100%}
.rp-form input:focus{outline:none;border-color:var(--oak)}
.rp-form input[aria-invalid=true]{border-color:#E07A5F}
.rp-go{grid-column:1/-1;font-size:1.15rem;min-height:60px;margin:0}
.rp-hp{position:absolute;left:-9999px}
.rp-msg{grid-column:1/-1;font-size:1.05rem;min-height:1.2em}
.rp-msg.ok{background:var(--sage);color:var(--green);border-radius:14px;padding:16px 18px;font-weight:600}
.rp-msg.err{color:#B3402A;font-weight:600}
.rp-r{display:grid;gap:14px;background:var(--green);color:#fff;border:0;border-radius:22px;padding:clamp(20px,3vw,30px)}
.rp-or{font-weight:700;font-size:1.1rem}
.rp-big{display:flex;align-items:center;gap:16px;background:#fff;color:var(--ink);text-decoration:none;border-radius:16px;padding:16px 18px;font-size:1.35rem;font-weight:700;transition:transform .2s}
.rp-big small{display:block;font-size:.85rem;font-weight:600;color:var(--muted)}
.rp-big:hover{transform:translateY(-2px)}
.rp-ic{width:46px;height:46px;border-radius:50%;background:var(--sage);color:var(--green);display:grid;place-items:center;flex:none}
.rp-wa .rp-ic{background:#E3F1E6;color:#1E7A45}
.rp-write{background:var(--oak);color:#1B1408;border:2px solid var(--oak);margin-top:6px}.rp-write small{color:#4A3415}.rp-write .rp-ic{background:#F6EBDB;color:var(--oak-d)}.rp-arr{margin-left:auto;font-size:1.3rem;color:#4A3415;transition:transform .2s}.rp-write:hover .rp-arr{transform:translateX(4px)}.rp-write em{display:block;font-style:normal;font-weight:500;font-size:.92rem;color:#3A2A12;margin-top:4px;line-height:1.35}
.rp-h{color:#B7C2BA;font-size:.95rem}
@media(max-width:900px){.rp-in{grid-template-columns:1fr}.rp-form{grid-template-columns:1fr}}
"""
c = open("style.css", encoding="utf-8").read()
k = c.find("\n/* rappel-cta */")
if k >= 0: c = c[:k]
with open("style.css", "w", encoding="utf-8") as fh: fh.write(c + CSS)

JS = r"""
/* rappel-cta */
(function(){var fs=document.querySelectorAll('.rp-form');[].forEach.call(fs,function(f){f.addEventListener('submit',function(e){e.preventDefault();
var p=f.prenom,n=f.nom,t=f.tel,v=f.ville,m=f.querySelector('.rp-msg'),b=f.querySelector('.rp-go'),ok=true;
[p,n,t,v].forEach(function(x){x.removeAttribute('aria-invalid')});m.className='rp-msg';
[p,n,v].forEach(function(x){if(!x.value.trim()){x.setAttribute('aria-invalid','true');ok=false}});
var digits=t.value.replace(/\D/g,'');if(digits.length<10){t.setAttribute('aria-invalid','true');ok=false}
if(!ok){m.className='rp-msg err';m.textContent='Merci de remplir les 4 cases (avec un numéro de téléphone valide).';return}
if(f.botcheck.checked)return;b.disabled=true;b.textContent='Envoi en cours…';
fetch('https://api.web3forms.com/submit',{method:'POST',headers:{'Content-Type':'application/json','Accept':'application/json'},body:JSON.stringify({access_key:'fa22ba99-3326-4726-bbdf-8ef8ce21c6e9',subject:'À RAPPELER - '+n.value.trim().toUpperCase()+' '+p.value.trim()+' - '+v.value.trim()+' - '+t.value.trim()+' ('+f.getAttribute('data-sujet')+')',from_name:'Site AXIS Rénovation',nom:n.value.trim(),prenom:p.value.trim(),telephone:t.value.trim(),ville:v.value.trim(),projet:f.getAttribute('data-sujet'),page:location.href,botcheck:''})})
.then(function(r){return r.json()}).then(function(j){if(j&&j.success){f.querySelectorAll('label,.rp-go').forEach(function(x){x.style.display='none'});m.className='rp-msg ok';m.textContent='Merci '+p.value.trim()+' '+n.value.trim()+' ! Votre demande est bien reçue, nous vous rappelons très vite.'}else{throw 0}})
.catch(function(){b.disabled=false;b.textContent='Être rappelé gratuitement';m.className='rp-msg err';m.textContent='Petit souci d\'envoi. Appelez-nous directement au 06 51 96 37 88.'})})})})();
"""
j = open("script.js", encoding="utf-8").read()
k = j.find("\n/* rappel-cta */")
if k >= 0: j = j[:k]
with open("script.js", "w", encoding="utf-8") as fh: fh.write(j + JS)
print("ok, bloc ajouté sur", n, "pages")
