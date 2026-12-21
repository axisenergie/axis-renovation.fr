(function(){
  /* Adresse du récepteur de demandes (Google Apps Script). Vide = mode aperçu, rien n'est envoyé. */
  var PREVIEW=false; /* passer à false à la mise en ligne réelle */
  var LEAD_ENDPOINT='https://script.google.com/macros/s/AKfycbygoG5yEjCTML2jmLwFFXVeZ-AvGA6pwdEXoj1TpfqwwEzDScVaZH8HFaz28AKkOVtnyg/exec';
  var d=document,reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  /* menu */
  var burger=d.querySelector('.burger'),nav=d.querySelector('nav');
  if(burger&&nav){burger.addEventListener('click',function(){var o=nav.classList.toggle('open');burger.setAttribute('aria-expanded',o)})}
  var dd=d.querySelector('.dd'),ddb=d.querySelector('.ddb');
  if(dd&&ddb){
    ddb.addEventListener('click',function(e){e.stopPropagation();var o=dd.classList.toggle('open');ddb.setAttribute('aria-expanded',o)});
    d.addEventListener('click',function(e){if(!dd.contains(e.target)){dd.classList.remove('open');ddb.setAttribute('aria-expanded','false')}});
    d.addEventListener('keydown',function(e){if(e.key==='Escape'){dd.classList.remove('open');ddb.setAttribute('aria-expanded','false')}});
  }
  /* apparitions au défilement */
  [].forEach.call(d.querySelectorAll('.stag'),function(g){var gap=g.classList.contains('seq')?.24:.12;[].forEach.call(g.children,function(c,i){c.style.transitionDelay=(i*gap)+'s'})});
  [].forEach.call(d.querySelectorAll('.grid2 > .rv'),function(c,i){c.classList.add(i%2?'r':'l')});
  [].forEach.call(d.querySelectorAll('.reviews .marq'),function(c){c.classList.add('z')});
  var els=[].slice.call(d.querySelectorAll('.rv,.steps'));
  function show(e){e.classList.add('in')}
  if('IntersectionObserver' in window){
    var io=new IntersectionObserver(function(en){en.forEach(function(x){if(x.isIntersecting){show(x.target);io.unobserve(x.target)}})},{threshold:.12});
    els.forEach(function(e){io.observe(e)});
  }else{els.forEach(show)}
  setTimeout(function(){els.forEach(function(e){var r=e.getBoundingClientRect();if(r.top<innerHeight*.9&&r.bottom>0)show(e)})},300);
  setTimeout(function(){els.forEach(show)},9000);
  /* transitions entre pages */
  [].forEach.call(d.querySelectorAll('a[href]'),function(a){
    var h=a.getAttribute('href');
    if(!h||h.charAt(0)==='#'||/^(https?:|mailto:|tel:)/.test(h)||a.target==='_blank')return;
    a.addEventListener('click',function(e){
      if(e.metaKey||e.ctrlKey||e.shiftKey)return;
      e.preventDefault();d.body.classList.add('leaving');
      setTimeout(function(){location.href=h},330);
    });
  });
  addEventListener('pageshow',function(e){if(e.persisted)d.body.classList.remove('leaving')});
  /* avant / après */
  [].forEach.call(d.querySelectorAll('.ba'),function(b){
    var i=b.querySelector('input'),a=b.querySelector('.after'),bar=b.querySelector('.bar');
    function up(){var v=i.value;a.style.clipPath='inset(0 0 0 '+v+'%)';bar.style.left=v+'%'}
    i.addEventListener('input',up);up();
  });
  /* défilement : barre de progression, parallaxe, bandeau, bouton flottant */
  var prog=d.querySelector('.prog'),pars=[].slice.call(d.querySelectorAll('[data-par]')),bands=[].slice.call(d.querySelectorAll('[data-h]')),sticky=d.getElementById('sticky'),projet=d.getElementById('projet'),projetVisible=false,tick=false;
  if(projet&&'IntersectionObserver' in window){new IntersectionObserver(function(en){projetVisible=en[0].isIntersecting;onScroll()},{threshold:.05}).observe(projet)}
  function onScroll(){
    var st=window.scrollY||0,h=d.documentElement.scrollHeight-innerHeight;
    if(prog)prog.style.transform='scaleX('+(h>0?Math.min(st/h,1):0)+')';
    if(!reduce){
      if(st<innerHeight*1.6)pars.forEach(function(p){p.style.transform='translate3d(0,'+(st*parseFloat(p.getAttribute('data-par')))+'px,0)'});
      bands.forEach(function(b){var half=b.scrollWidth/2;if(half)b.style.transform='translate3d('+(-((st*.35)%half))+'px,0,0)'});
    }
    if(sticky)sticky.classList.toggle('on',st>520&&!projetVisible);
    tick=false;
  }
  addEventListener('scroll',function(){if(!tick){tick=true;requestAnimationFrame(onScroll)}},{passive:true});
  addEventListener('resize',onScroll);onScroll();
  /* formulaire de projet : 2 étapes obligatoires (projet, coordonnées) puis un complément facultatif */
  var quotes=[].slice.call(d.querySelectorAll('[data-quote]'));
  function selProject(q,k){var b=q.querySelector('.opt.big[data-k="'+k+'"]');if(b)b.setAttribute('aria-pressed','true')}
  quotes.forEach(function(q){
    var step=1,phase='main',sent=false,err=q.querySelector('.qerr'),next=q.querySelector('.next'),back=q.querySelector('.back'),skip=q.querySelector('.skip');
    function keys(){return [].map.call(q.querySelectorAll('.opt.big[aria-pressed="true"]'),function(b){return b.getAttribute('data-k')})}
    function vals(g){return [].map.call(g.querySelectorAll('.opt[aria-pressed="true"]'),function(o){return o.textContent.trim()}).join(', ')}
    function val(label){var g=q.querySelector('.grp[data-g="'+label+'"]');return g?vals(g):''}
    function f(n){var e=q.querySelector('[data-f="'+n+'"]');return e?(e.type==='checkbox'?e.checked:e.value.trim()):''}
    function show(n,scroll){
      step=n;
      [].forEach.call(q.querySelectorAll('.qs'),function(p){var on=+p.getAttribute('data-step')===n;p.hidden=!on;p.classList.toggle('on',on)});
      var bars=q.querySelectorAll('.qbar i');
      [].forEach.call(bars,function(i,x){i.classList.toggle('on',x<n);i.hidden=(phase==='main'&&x>1)});
      q.querySelector('.qn').textContent=phase==='main'?('Étape '+n+' sur 2'):('Pour préparer l\u2019appel, question '+(n-2)+' sur 2 (facultatif)');
      if(n===4){var ks=keys();[].forEach.call(q.querySelectorAll('.pq'),function(p){p.hidden=ks.indexOf(p.getAttribute('data-k'))<0})}
      back.hidden=(n===1||n===3);
      skip.hidden=(phase==='main');
      next.textContent=n===2?'Envoyer ma demande':n===4?'Envoyer le complément':'Continuer';
      err.hidden=true;
      if(scroll)q.scrollIntoView({block:'start',behavior:'smooth'});
    }
    q.addEventListener('click',function(e){
      var o=e.target.closest('.opt');if(!o||!q.contains(o))return;
      var on=o.getAttribute('aria-pressed')==='true',g=o.closest('.grp'),multi=o.classList.contains('big')||(g&&g.hasAttribute('data-multi'));
      if(!multi){[].forEach.call(o.parentNode.children,function(x){x.setAttribute('aria-pressed','false')})}
      o.setAttribute('aria-pressed',on?'false':'true');err.hidden=true;
    });
    function rowsMain(){
      var r=[['Projet(s)',[].map.call(q.querySelectorAll('.opt.big[aria-pressed="true"]'),function(b){return b.textContent.trim()}).join(', ')]];
      [['Prénom',f('prenom')],['Téléphone',f('tel')],['Email',f('mail')],['Commune',f('ville')],['Contact',[val('Je préfère être contacté par'),val('Meilleur moment')].filter(Boolean).join(', ')]].forEach(function(x){if(x[1])r.push(x)});
      return r;
    }
    function rowsExtra(){
      var r=[['Type','Complément de projet'],['Projet(s)',[].map.call(q.querySelectorAll('.opt.big[aria-pressed="true"]'),function(b){return b.textContent.trim()}).join(', ')]];
      [].forEach.call(q.querySelector('.qs[data-step="3"]').querySelectorAll('.grp'),function(g){var v=vals(g);if(v)r.push([g.getAttribute('data-g'),v])});
      [].forEach.call(q.querySelectorAll('.pq'),function(p){
        if(p.hidden)return;var tmp=[];
        [].forEach.call(p.querySelectorAll('.grp'),function(g){var v=vals(g);if(v)tmp.push([g.getAttribute('data-g'),v])});
        var ta=p.querySelector('textarea');if(ta&&ta.value.trim())tmp.push(['Description',ta.value.trim()]);
        r.push(['##',p.querySelector('h4').textContent]);tmp.forEach(function(x){r.push(x)});
      });
      if(f('detail'))r.push(['Détail',f('detail')]);
      r.push(['Prénom',f('prenom')]);if(f('tel'))r.push(['Téléphone',f('tel')]);if(f('mail'))r.push(['Email',f('mail')]);
      return r;
    }
    function send(rows){
      if(PREVIEW||!LEAD_ENDPOINT||f('site'))return;
      var payload={date:new Date().toISOString(),page:location.pathname,rows:rows,prenom:f('prenom'),tel:f('tel'),mail:f('mail'),contact:val('Je préfère être contacté par'),moment:val('Meilleur moment')};
      try{var msg=rows.map(function(x){return x[0]==='##'?'\n== '+x[1]+' ==':x[0]+' : '+x[1]}).join('\n');fetch('https://api.web3forms.com/submit',{method:'POST',headers:{'Content-Type':'application/json','Accept':'application/json'},body:JSON.stringify({access_key:'fa22ba99-3326-4726-bbdf-8ef8ce21c6e9',subject:'Nouvelle demande AXIS Rénovation - '+(payload.prenom||'')+' '+(payload.tel||''),from_name:'Site AXIS Rénovation',botcheck:'',page:payload.page,prenom:payload.prenom,telephone:payload.tel,email:payload.mail,contact_prefere:payload.contact,moment:payload.moment,message:msg})})}catch(e){}
    }
    function recap(rows){
      var dl=q.querySelector('[data-r="recap"]');dl.innerHTML='';
      rows.forEach(function(x){var t=d.createElement('dt');t.textContent=x[0]==='##'?x[1]:x[0];if(x[0]==='##'){t.className='sub';dl.appendChild(t);return}var v=d.createElement('dd');v.textContent=x[1];dl.appendChild(t);dl.appendChild(v)});
    }
    function done(extra){
      var rows=rowsMain();if(extra)rows=rows.concat(rowsExtra().filter(function(x){return x[0]!=='Type'&&x[0]!=='Projet(s)'&&x[0]!=='Prénom'&&x[0]!=='Téléphone'&&x[0]!=='Email'}));
      recap(rows);
      q.querySelector('[data-r="prenom"]').textContent=f('prenom');
      var c2=val('Je préfère être contacté par'),mo=val('Meilleur moment');
      var how=c2==='Un email'?'par email':c2==='Un SMS'?'par SMS':c2==='WhatsApp'?'sur WhatsApp':'par téléphone';
      q.querySelector('[data-r="msg"]').textContent='Nous revenons vers vous '+how+(mo&&mo!=='Peu importe'?' ('+mo.toLowerCase()+')':'')+' pour vous faire une première réponse.';
      [].forEach.call(q.querySelectorAll('.qs,.qnav,.qerr,.qstep'),function(x){x.hidden=true;x.classList.remove('on')});
      [].forEach.call(q.querySelectorAll('.qbar i'),function(i){i.hidden=false;i.classList.add('on')});
      var more=q.querySelector('.qmore');if(more)more.hidden=!!extra;
      var wn=q.querySelector('.qdone .warn');if(wn)wn.hidden=!PREVIEW;
      q.querySelector('.qdone').hidden=false;q.scrollIntoView({block:'start',behavior:'smooth'});
    }
    back.addEventListener('click',function(){show(step-1,true)});
    skip.addEventListener('click',function(){done(false)});
    var more=q.querySelector('.qmore button');
    if(more)more.addEventListener('click',function(){
      phase='extra';q.querySelector('.qdone').hidden=true;
      [].forEach.call(q.querySelectorAll('.qnav,.qerr,.qstep'),function(x){x.hidden=false});
      [].forEach.call(q.querySelectorAll('.qbar i'),function(i){i.hidden=false});
      show(3,true);
    });
    next.addEventListener('click',function(){
      var m='';
      if(step===1&&!keys().length)m='Choisissez au moins un projet pour continuer.';
      if(step===2){
        var c=val('Je préfère être contacté par');
        if(!f('prenom'))m='Indiquez votre prénom.';
        else if(c==='Un email'&&!f('mail'))m='Indiquez votre email pour être recontacté par email.';
        else if(!f('tel')&&!f('mail'))m='Indiquez un téléphone ou un email.';
        else if(f('mail')&&!/^\S+@\S+\.\S+$/.test(f('mail')))m='Cet email ne semble pas valide.';
        else if(f('tel')&&f('tel').replace(/\D/g,'').length<9)m='Ce numéro ne semble pas valide.';
        else if(!f('ok'))m='Cochez la case pour être recontacté.';
      }
      if(m){err.textContent=m;err.hidden=false;return}
      if(step===1){show(2,true);return}
      if(step===2){send(rowsMain());sent=true;done(false);return}
      if(step===3){show(4,true);return}
      if(step===4){send(rowsExtra());done(true);return}
    });
    q._go=show;
    show(1,false);
    var pre=q.getAttribute('data-pre');
    if(pre){selProject(q,pre);show(2,false)}
  });
  [].forEach.call(d.querySelectorAll('.chips button'),function(b){b.addEventListener('click',function(){
    var q=d.getElementById('q');if(!q)return;selProject(q,b.getAttribute('data-p'));
    var s=d.getElementById('projet');if(s)s.scrollIntoView({behavior:'smooth'});
  })});
  /* invitation discrète : jamais bloquante, une seule fois par visite */
  var nudge=d.getElementById('nudge');
  if(nudge){
    var gone=false,shown=false;
    try{gone=sessionStorage.getItem('nudge')==='1'}catch(e){}
    function hideN(remember){nudge.classList.remove('on');setTimeout(function(){nudge.hidden=true},400);if(remember){gone=true;try{sessionStorage.setItem('nudge','1')}catch(e){}}}
    function openN(){if(gone||shown||projetVisible||d.body.classList.contains('leaving'))return;shown=true;nudge.hidden=false;requestAnimationFrame(function(){requestAnimationFrame(function(){nudge.classList.add('on')})})}
    setTimeout(openN,28000);
    addEventListener('scroll',function(){var h=d.documentElement.scrollHeight-innerHeight;if(h>0&&(window.scrollY||0)/h>.45)openN()},{passive:true});
    nudge.querySelector('.nx').addEventListener('click',function(){hideN(true)});
    d.addEventListener('keydown',function(e){if(e.key==='Escape'&&shown&&!nudge.hidden)hideN(true)});
    if(projet&&'IntersectionObserver' in window){new IntersectionObserver(function(en){if(en[0].isIntersecting&&nudge.classList.contains('on'))hideN(false)},{threshold:.15}).observe(projet)}
    [].forEach.call(nudge.querySelectorAll('.nchips button'),function(b){b.addEventListener('click',function(){
      hideN(true);
      var q=d.getElementById('q');
      if(q&&q._go){selProject(q,b.getAttribute('data-k'));q._go(2,false);var s=d.getElementById('projet');if(s)s.scrollIntoView({behavior:'smooth'})}
      else{d.body.classList.add('leaving');setTimeout(function(){location.href=b.getAttribute('data-slug')},330)}
    })});
  }
  var y=d.getElementById('year');if(y)y.textContent=new Date().getFullYear();
})();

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
