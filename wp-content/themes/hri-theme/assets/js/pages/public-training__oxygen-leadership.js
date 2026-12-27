/* Behaviour written for this page on the live site (public-training__oxygen-leadership), with class names as in the block markup. */
( function () {
(function(){var root=document.getElementById("o2");if(!root)return;function els(){return [].slice.call(document.querySelectorAll("#o2 .fab, #o2 .mbar"))}function go(){var s=root.querySelectorAll(":scope > .t-section");if(!s.length)return;var hb=s[0].getBoundingClientRect().bottom,lt=s[s.length-1].getBoundingClientRect().top;var on=hb<60&&lt>innerHeight*0.9;els().forEach(function(b){b.style.setProperty("transition","opacity .3s,transform .3s,visibility .3s","important");b.style.setProperty("opacity",on?"1":"0","important");b.style.setProperty("visibility",on?"visible":"hidden","important");b.style.setProperty("pointer-events",on?"auto":"none","important");b.style.setProperty("transform",on?"none":"translateY(16px)","important")})}addEventListener("scroll",go,{passive:true});addEventListener("resize",go);if(document.readyState!="loading")go();else document.addEventListener("DOMContentLoaded",go);setTimeout(go,800)})();
}() );
( function () {
(function(){
var R=document.getElementById('o2');if(!R)return;
var $$=function(s){return Array.prototype.slice.call(R.querySelectorAll(s))};
var FORM=window.O2_FORM||{post_id:'17529',form_id:'a02f1e7',queried_id:'17530'};
var END=Date.parse('2027-01-09T00:00:00+07:00');
var S={mode:'oxy',lead:0,ti:0,pos:8,anim:true,form:'closed'};
window.O2S=S;var C=$$('.o2c');
function cond(n){var m;
if(n==='isOxy')return S.mode==='oxy';if(n==='isToxic')return S.mode!=='oxy';
if(n==='showFab')return S.form==='closed';if(n==='formOpen')return S.form!=='closed';
if(n==='formSending')return S.form==='open';if(n==='formSent')return S.form==='sent';
if(n==='ebOpen')return END-Date.now()>0;
if((m=n.match(/^tShow(\d)$/)))return ((+m[1]-S.ti+4)%4)<2;
if((m=n.match(/^lead(\d):(on|off)$/)))return (S.lead===+m[1])===(m[2]==='on');
if((m=n.match(/^tdot(\d):(on|off)$/)))return (S.ti===+m[1])===(m[2]==='on');
if((m=n.match(/^gdot(\d):(on|off)$/)))return ((((S.pos%8)+8)%8)===+m[1])===(m[2]==='on');
return true}
var track=R.querySelector('[data-g="track"]'),slides=$$('[data-g="slide"]');
function drawGallery(){if(!track)return;
track.style.transition=S.anim?'transform .7s cubic-bezier(.4,0,.2,1)':'none';
track.style.transform='translateX(calc(50% - (var(--sw) + 20px) * '+S.pos+' - var(--sw) / 2))';
slides.forEach(function(f,i){var on=i===S.pos;f.style.transition=S.anim?'transform .7s cubic-bezier(.4,0,.2,1), opacity .7s':'none';
f.style.transform='scale('+(on?1:.84)+')';f.style.opacity=on?1:(Math.abs(i-S.pos)===1?.45:.25);
f.style.boxShadow=on?'0 30px 60px -30px rgba(11,36,39,.6)':'none'})}
var t3;function go(d){var p=S.pos+d;S.pos=p;S.anim=true;render();clearTimeout(t3);
if(p>=16||p<=0){t3=setTimeout(function(){S.pos=p>=16?p-8:p+8;S.anim=false;render()},750)}}
function tick(){var l=Math.max(0,END-Date.now()),p=function(n){return String(n).padStart(2,'0')};
var v={'cd.d':Math.floor(l/864e5),'cd.h':p(Math.floor(l/36e5)%24),'cd.m':p(Math.floor(l/6e4)%60)};
$$('[data-b]').forEach(function(el){el.textContent=v[el.dataset.b]})}
function render(){C.forEach(function(el){el.classList.toggle('off',!cond(el.dataset.c))});drawGallery();tick()}
R.addEventListener('click',function(e){
var yt=e.target.closest('a[href*="youtube.com/shorts/"]');
if(yt&&R.contains(yt)){e.preventDefault();var id=yt.getAttribute('href').split('/shorts/')[1].split(/[?#]/)[0];
var f=document.createElement('iframe');f.src='https://www.youtube.com/embed/'+id+'?autoplay=1&rel=0';f.title='รีวิวผู้เรียน Oxygen Leadership';
f.allow='autoplay; encrypted-media; picture-in-picture';f.allowFullscreen=true;f.referrerPolicy='strict-origin-when-cross-origin';
f.style.cssText='width:100%;aspect-ratio:9/16;border:0;border-radius:16px;display:block';yt.replaceWith(f);return}
var b=e.target.closest('[data-a]');if(!b||!R.contains(b))return;var a=b.dataset.a,m;
if(a==='setOxy')S.mode='oxy';else if(a==='setToxic')S.mode='toxic';
else if((m=a.match(/^lead:(\d)$/)))S.lead=+m[1];
else if(a==='prev'){go(-1);restartGal();return}else if(a==='next'){go(1);restartGal();return}
else if(a==='openForm'){S.form='open';render();setTimeout(function(){var i=R.querySelector('#o2Form input');if(i)i.focus()},50);
if(window.dataLayer)dataLayer.push({event:'o2_interest_form_open'});return}
else if(a==='closeForm')S.form='closed';
render()});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&S.form!=='closed'){S.form='closed';render()}});
var form=R.querySelector('#o2Form'),err=R.querySelector('#o2Err');
if(form)form.addEventListener('submit',function(e){e.preventDefault();err.style.display='none';
var bad=Array.prototype.slice.call(form.querySelectorAll('[required]')).filter(function(i){return i.type==='checkbox'?!i.checked:!i.value.trim()||!i.checkValidity()});
if(bad.length){err.textContent=bad[0].type==='checkbox'?'กรุณาติ๊กยินยอมการเก็บข้อมูลก่อนส่งค่ะ':'กรุณากรอกข้อมูลที่มีเครื่องหมาย * ให้ครบและถูกต้องค่ะ';err.style.display='block';bad[0].focus();return}
var btn=form.querySelector('[type=submit]'),label=btn.textContent,fd=new FormData(form);fd.delete('o2_consent');
fd.append('action','elementor_pro_forms_send_form');fd.append('post_id',FORM.post_id);fd.append('form_id',FORM.form_id);fd.append('queried_id',FORM.queried_id);
fd.append('referer_title',document.title);fd.append('referrer',location.href);fd.append('lang',(document.documentElement.lang||'th').slice(0,2));
btn.disabled=true;btn.textContent='กำลังส่ง…';
fetch('/wp-admin/admin-ajax.php',{method:'POST',body:fd,credentials:'same-origin'}).then(function(r){return r.json()}).then(function(j){
if(j&&j.success){form.reset();S.form='sent';render();if(window.dataLayer)dataLayer.push({event:'o2_interest_form_submit'})}else{throw 0}})
.catch(function(){err.textContent='ส่งข้อมูลไม่สำเร็จ กรุณาลองอีกครั้ง หรือโทร 065-097-9444';err.style.display='block'})
.then(function(){btn.disabled=false;btn.textContent=label})});
window.O2R=render;
setInterval(function(){S.ti=(S.ti+1)%4;render()},5000);
var gal;function restartGal(){clearInterval(gal);gal=setInterval(function(){go(1)},3500)}restartGal();
setInterval(tick,30000);
if('IntersectionObserver' in window&&!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches)){R.classList.add('anim');
var io=new IntersectionObserver(function(es){es.filter(function(e){return e.isIntersecting}).sort(function(a,b){return (a.boundingClientRect.top-b.boundingClientRect.top)||(a.boundingClientRect.left-b.boundingClientRect.left)}).forEach(function(e,i){var el=e.target;el.style.transitionDelay=Math.min(i*.1,.4)+'s';el.classList.add('in');io.unobserve(el);setTimeout(function(){el.style.transitionDelay=''},1600)})},{rootMargin:'0px 0px -8% 0px',threshold:0});
$$('.rv').forEach(function(el){io.observe(el)})}
render();
})();
}() );
( function () {
(function(){var h=document.querySelector('header.wp-block-template-part'),o=document.getElementById('o2');if(!h||!o)return;function u(){var a=document.getElementById('wpadminbar');var m=(a&&getComputedStyle(a).position==='fixed')?a.offsetHeight:0;var r=h.getBoundingClientRect();o.style.setProperty('--o2top',Math.max(m,Math.round(r.bottom))+'px')}u();addEventListener('scroll',u,{passive:true});addEventListener('resize',u);setTimeout(u,1500)})();
}() );
( function () {
(function(){var o=document.getElementById('o2');if(!o)return;[].forEach.call(o.querySelectorAll('[data-a] .el-button:not([href])'),function(b){b.setAttribute('role','button');b.setAttribute('tabindex','0');var w=b.closest('[data-a]');if(w&&w.hasAttribute('aria-label'))b.setAttribute('aria-label',w.getAttribute('aria-label'));b.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();b.click()}})})})();
}() );
( function () {
(function(){function fit(){var h=document.querySelector('body:has(.hri-style) header.wp-block-template-part');if(!h)return;var n=h.querySelector('nav.el-nav-menu--dropdown');if(!n)return;n.style.removeProperty('margin-top');var d=n.getBoundingClientRect().top-h.getBoundingClientRect().bottom;var m=parseFloat(getComputedStyle(n).marginTop)||0;n.style.setProperty('margin-top',(m-d)+'px','important');}document.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('.el-menu-toggle'))setTimeout(fit,30)});window.addEventListener('resize',fit);})();
}() );
( function () {
var L={"al-397ec9": "เลือกแบบผู้นำ", "al-54176a": "รูปถัดไป", "al-749e5f": "ดูคลิปรีวิวผู้เรียน คลิปที่ 2 บน YouTube", "al-7efabd": "ดูคลิปรีวิวผู้เรียน คลิปที่ 3 บน YouTube", "al-839094": "รูปก่อนหน้า", "al-88b24b": "ปิดฟอร์ม", "al-e3216f": "เลือก Lead", "al-fd212a": "ดูคลิปรีวิวผู้เรียน คลิปที่ 1 บน YouTube"};function go(){Object.keys(L).forEach(function(k){document.querySelectorAll('.'+k).forEach(function(e){var a=e.getAttribute('aria-label');if(!a||a==='ปุ่ม')e.setAttribute('aria-label',L[k])})})}go();document.addEventListener('DOMContentLoaded',go);addEventListener('load',go);
}() );
