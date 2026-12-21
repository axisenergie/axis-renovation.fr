# Bloc « Parlons de votre projet » (rappel en 2 champs + appel + WhatsApp) sur les pages métiers et villes — idempotent
import os, re, glob, html
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public"))
SKIP = {"index.html", "contact.html", "a-propos.html", "aides-cee.html", "mentions-legales.html", "metiers.html", "realisations.html", "zone-intervention.html"}

def block(sujet):
    s = html.escape(sujet, quote=True)
    return (f'<section class="rappel" id="rappel"><div class="wrap"><div class="rp-in">'
            f'<div class="rp-l"><span class="eyebrow">{s}</span><h2>Parlons de votre projet</h2>'
            '<p class="rp-sub">Le plus simple : laissez votre prénom et votre numéro, <strong>nous vous rappelons</strong>. C\'est gratuit et sans engagement.</p>'
            f'<form class="rp-form" data-sujet="{s}" novalidate>'
            '<label>Votre prénom<input name="prenom" autocomplete="given-name" required></label>'
            '<label>Votre téléphone<input name="tel" type="tel" inputmode="tel" autocomplete="tel" placeholder="06 12 34 56 78" required></label>'
            '<input type="checkbox" name="botcheck" class="rp-hp" tabindex="-1" aria-hidden="true">'
            '<button type="submit" class="btn oak rp-go">Être rappelé gratuitement</button>'
            '<p class="rp-msg" role="status" aria-live="polite"></p></form></div>'
            '<div class="rp-r"><p class="rp-or">Vous préférez nous joindre directement ?</p>'
            '<a class="rp-big" href="tel:+33651963788"><span class="rp-ic" aria-hidden="true">📞</span><span><small>Appelez-nous</small>06 51 96 37 88</span></a>'
            '<a class="rp-big rp-wa" href="https://wa.me/33651963788" target="_blank" rel="noopener"><span class="rp-ic" aria-hidden="true">💬</span><span><small>Écrivez-nous sur</small>WhatsApp</span></a>'
            '<a class="rp-more" href="#projet">Ou décrivez votre projet en détail (30 secondes) →</a>'
            '<p class="rp-h">Du lundi au samedi, de 8h à 18h</p></div></div></div></section>')

n = 0
for f in sorted(glob.glob("*.html")):
    if f in SKIP: continue
    s = open(f, encoding="utf-8").read()
    if 'id="rappel"' in s or 'id="projet"' not in s: continue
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
.rp-form{margin-top:24px;display:grid;grid-template-columns:1fr 1fr;gap:14px;align-items:end}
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
.rp-ic{width:48px;height:48px;border-radius:50%;background:var(--sage);display:grid;place-items:center;font-size:1.4rem;flex:none}
.rp-wa .rp-ic{background:#DDF3E4}
.rp-more{color:#fff;font-weight:600;font-size:1.02rem}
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
var p=f.prenom,t=f.tel,m=f.querySelector('.rp-msg'),b=f.querySelector('.rp-go'),ok=true;
p.removeAttribute('aria-invalid');t.removeAttribute('aria-invalid');m.className='rp-msg';
if(!p.value.trim()){p.setAttribute('aria-invalid','true');ok=false}
var digits=t.value.replace(/\D/g,'');if(digits.length<10){t.setAttribute('aria-invalid','true');ok=false}
if(!ok){m.className='rp-msg err';m.textContent='Merci d\'indiquer votre prénom et un numéro de téléphone valide.';return}
if(f.botcheck.checked)return;b.disabled=true;b.textContent='Envoi en cours…';
fetch('https://api.web3forms.com/submit',{method:'POST',headers:{'Content-Type':'application/json','Accept':'application/json'},body:JSON.stringify({access_key:'fa22ba99-3326-4726-bbdf-8ef8ce21c6e9',subject:'À RAPPELER - '+p.value.trim()+' '+t.value.trim()+' ('+f.getAttribute('data-sujet')+')',from_name:'Site AXIS Rénovation',prenom:p.value.trim(),telephone:t.value.trim(),projet:f.getAttribute('data-sujet'),page:location.href,botcheck:''})})
.then(function(r){return r.json()}).then(function(j){if(j&&j.success){f.querySelectorAll('label,.rp-go').forEach(function(x){x.style.display='none'});m.className='rp-msg ok';m.textContent='Merci '+p.value.trim()+' ! Votre demande est bien reçue, nous vous rappelons très vite.'}else{throw 0}})
.catch(function(){b.disabled=false;b.textContent='Être rappelé gratuitement';m.className='rp-msg err';m.textContent='Petit souci d\'envoi. Appelez-nous directement au 06 51 96 37 88.'})})})})();
"""
j = open("script.js", encoding="utf-8").read()
if "/* rappel-cta */" not in j:
    with open("script.js", "a", encoding="utf-8") as fh: fh.write(JS)
print("ok, bloc ajouté sur", n, "pages")
