/* Behaviour written for this page on the live site (japanese-concept__do-wa-kei), with class names as in the block markup. */
( function () {
(function(){var t=0;function u(){t=0;var b=document.querySelector('#mk .hero .b1')||document.querySelector('#mk .hero'),c=document.getElementById('apply'),vh=innerHeight,past=b?b.getBoundingClientRect().bottom<0:scrollY>vh,cl=false;if(c){var r=c.getBoundingClientRect();cl=r.top<vh&&r.bottom>0}document.body.classList.toggle('v2bar',past&&!cl);document.body.classList.toggle('v2cl',cl)}function q(){if(!t)t=requestAnimationFrame(u)}addEventListener('scroll',q,{passive:true});addEventListener('resize',q);document.addEventListener('DOMContentLoaded',u);addEventListener('load',u);u()})();
}() );
( function () {
window.DWK_O={"0":{"en":"The Purpose-Driven Leader","th":"ผู้นำที่รู้ว่าตัวเองนำไปเพื่ออะไร","d":"คุณจะได้ Ikigai Statement ที่เชื่อมสิ่งที่รัก สิ่งที่ถนัด พันธกิจ และคุณค่าทางธุรกิจเข้าด้วยกัน การนำจะไม่ได้มาจากหน้าที่อีกต่อไป แต่มาจากความเชื่อของตัวเอง เมื่อผู้นำชัดเจนในเป้าหมาย ทีมก็รับรู้ได้ถึงพลังนั้นและพร้อมเดินไปด้วยกัน"},"1":{"en":"The Golden Resilience","th":"ผู้นำที่เปลี่ยนรอยร้าวให้เป็นความแข็งแกร่ง","d":"Kintsugi คือศิลปะการซ่อมถ้วยชามที่แตกด้วยทอง จนรอยร้าวกลายเป็นส่วนที่สวยที่สุด คุณจะมองความล้มเหลวในอดีตด้วยมุมเดียวกัน และใช้ Shoshin หรือใจของผู้เริ่มต้น ละทิ้งสมมติฐานเดิมที่เคยจำกัดความคิด ผลที่ได้คือผู้นำที่ล้มแล้วลุกได้เร็ว และเปิดรับทางออกใหม่เสมอ"},"2":{"en":"The Harmony Builder","th":"ผู้นำที่ขับเคลื่อนคนด้วยความกลมกลืน ไม่ใช่แรงบังคับ","d":"คุณจะตัดสินใจด้วยหลัก Sanpo-Yoshi ที่ให้ประโยชน์ทั้งผู้ขาย ผู้ซื้อ และสังคม ก้าวข้ามแค่ Win-Win สู่ Win-Win-Win และสร้างความเห็นพ้องด้วย Nemawashi ก่อนทุกการตัดสินใจสำคัญ ข้อเสนอจะผ่านง่ายขึ้น แรงต้านลดลง และความสัมพันธ์กับผู้มีส่วนได้ส่วนเสียแข็งแรงขึ้นในระยะยาว"},"3":{"en":"The Legacy Architect","th":"ผู้นำที่สร้างสิ่งที่อยู่เกินอายุตัวเอง","d":"คุณจะกลับจากญี่ปุ่นพร้อม Legacy Blueprint ของหน่วยงานตัวเอง ประกอบด้วยวิสัยทัศน์ 100 ปี สินทรัพย์ Noren หรือคุณค่าที่มองไม่เห็นอย่างความเชื่อใจและชื่อเสียงที่ต้องปกป้อง และเครือข่าย Kizuna ที่พร้อมเติบโตไปด้วยกัน ความสำเร็จของคุณจะไม่จบลงเมื่อคุณก้าวลงจากตำแหน่ง"}};
(function(){
var m=document.getElementById('mk');if(!m)return;
var RM=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
var O=window.DWK_O,pair=[0,2,1,3];
var tgw=m.querySelector('.tgw');function tg(s){tgw.classList.toggle('far',!!s);tgw.querySelectorAll('.tg button').forEach(function(b,i){b.classList.toggle('on',i==s)})}
tgw.querySelectorAll('.tg button').forEach(function(b){b.addEventListener('click',function(){tg(+b.dataset.s)})});
var qz=m.querySelector('.qz'),sel=[];function q(){qz.querySelectorAll('.t-label').forEach(function(l,i){var on=sel.indexOf(i)>-1;l.classList.toggle('on',on)});var r=qz.querySelector('.qres');r.querySelectorAll('.qm2 span').forEach(function(s,k){s.classList.toggle('on',sel.some(function(i){return pair[i]===k}))});if(!sel.length){r.classList.add('empty');r.querySelector('h3').textContent='เลือกข้อที่ตรงกับคุณ';r.querySelector('h5').textContent='';r.querySelector('p').textContent='';return}r.classList.remove('empty');var o=O[pair[sel[0]]];r.querySelector('h3').textContent=o.en;r.querySelector('h5').textContent=o.th;r.querySelector('p').textContent=o.d}
qz.querySelectorAll('.t-label').forEach(function(l){l.addEventListener('click',function(e){e.preventDefault();sel=[+l.dataset.i];q()})});q();
var ou=m.querySelector('.out'),done=[],manual=false;function b(last){ou.querySelectorAll('.gc').forEach(function(g){g.classList.toggle('on',done.indexOf(+g.dataset.i)>-1)});ou.querySelectorAll('.dim').forEach(function(d){d.classList.toggle('on',+d.dataset.i===last)});ou.querySelector('.cnt').textContent=done.length===4?'KINTSUGI · COMPLETE':'KINTSUGI · '+done.length+'/4'}
ou.querySelectorAll('.dim').forEach(function(d){d.addEventListener('click',function(){manual=true;var i=+d.dataset.i;if(done.indexOf(i)<0)done.push(i);b(i)})});b(-1);
var pth=m.querySelector('.path'),dgs=m.querySelectorAll('.dg'),hero=m.querySelector('.hero'),fab=document.getElementById('mkfab');
function onScroll(){var vh=innerHeight;
var r=pth.getBoundingClientRect();var f=RM?1:Math.max(0,Math.min(1,(vh*0.85-r.top)/(vh*0.6)));pth.style.setProperty('--po',1100*(1-f));pth.querySelectorAll('.nd').forEach(function(n,i){n.classList.toggle('on',f>=[.3,.62,.98][i])});
dgs.forEach(function(d){var rr=d.getBoundingClientRect();if(RM||rr.top<vh*0.6)d.classList.add('on')});
if(!manual){var ro=ou.querySelector('.bowlw').getBoundingClientRect();var p=RM?1:(vh*0.75-ro.top)/(ro.height*0.9);var n=Math.max(0,Math.min(4,Math.floor(p*4+0.001)));if(n!==done.length){done=[0,1,2,3].slice(0,n);b(n?n-1:-1)}}
if(fab){var hb=hero.getBoundingClientRect().bottom;fab.classList.toggle('show',hb<80)}}
addEventListener('scroll',onScroll,{passive:true});addEventListener('resize',onScroll);onScroll();
m.querySelectorAll('a[href^="#"]').forEach(function(a){a.addEventListener('click',function(e){var t=document.querySelector(a.getAttribute('href'));if(t){e.preventDefault();t.scrollIntoView({behavior:RM?'auto':'smooth'})}})});
})();
}() );
( function () {
window.jvDraw=function(sc){if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;sc.querySelectorAll('path,circle,ellipse').forEach(p=>{const st=getComputedStyle(p);if(st.stroke==='none'||p.getAttribute('stroke-dasharray')||p.closest('[stroke-dasharray]'))return;let L=0;try{L=p.getTotalLength()}catch(e){}if(!L)return;p.style.transition='none';p.style.strokeDasharray=L;p.style.strokeDashoffset=L;p.getBoundingClientRect();p.style.transition='stroke-dashoffset 1.6s cubic-bezier(.4,0,.2,1)';p.style.strokeDashoffset=0;setTimeout(()=>{p.style.strokeDasharray='';p.style.strokeDashoffset=''},1700)})};
(function(){
const G='#E8C268',T='#13B4BC',R='#C8102E',W='rgba(255,255,255,.75)';
const ikigai=n=>document.querySelectorAll('#mk .ji .dg svg')[n]?.outerHTML||'';
const kintsugi=`<svg viewBox="-150 -150 300 300"><defs><filter id="gl"><feGaussianBlur stdDeviation="3"/></filter></defs>
<circle r="104" fill="rgba(255,255,255,.04)" stroke="${W}" stroke-width="1.5"/><circle r="70" fill="none" stroke="rgba(255,255,255,.18)"/>
<g stroke="${G}" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round">
<path d="M-104 -10 L-62 -4 L-40 -26 L-8 -18 L10 -46 L38 -40 L62 -72"/><path d="M-8 -18 L4 14 L-20 40 L-12 74 L6 103"/><path d="M4 14 L40 22 L70 8 L103 18"/></g>
<g stroke="${G}" stroke-width="9" fill="none" opacity=".35" filter="url(#gl)"><path d="M-104 -10 L-62 -4 L-40 -26 L-8 -18 L10 -46 L38 -40 L62 -72"/><path d="M-8 -18 L4 14 L-20 40 L-12 74 L6 103"/><path d="M4 14 L40 22 L70 8 L103 18"/></g></svg>`;
const enso=`<svg viewBox="-150 -150 300 300"><path d="M58 -88 A105 105 0 1 0 98 30" fill="none" stroke="#fff" stroke-opacity=".92" stroke-width="18" stroke-linecap="round"/>
<circle cx="78" cy="-56" r="3" fill="${G}"/><text x="0" y="6" text-anchor="middle" style="font-size:15px;letter-spacing:.3em;fill:${G}">BEGINNER'S MIND</text></svg>`;
const omote=`<svg viewBox="-150 -150 300 300"><g fill="none" stroke="${W}" stroke-width="2" stroke-linecap="round">
<path d="M-70 10 L-60 80 Q-58 92 -46 92 L46 92 Q58 92 60 80 L70 10 Z"/><path d="M70 26 Q104 30 96 56 Q90 72 62 70"/><ellipse cx="0" cy="10" rx="70" ry="12"/><path d="M-90 104 L90 104"/></g>
<g fill="none" stroke="${G}" stroke-width="3" stroke-linecap="round"><path d="M-30 -10 Q-46 -34 -30 -56 Q-14 -78 -30 -100"/><path d="M0 -14 Q-16 -40 0 -64 Q16 -88 0 -112"/><path d="M30 -10 Q14 -34 30 -56 Q46 -78 30 -100"/></g>
<g opacity=".45"><rect x="62" y="-128" width="78" height="34" rx="17" fill="none" stroke="#fff" stroke-dasharray="4 4"/><path d="M84 -94 L76 -80 L96 -94" fill="none" stroke="#fff" stroke-dasharray="4 4"/><text x="101" y="-106" text-anchor="middle" style="font-size:11px">ยังไม่ทันขอ</text></g></svg>`;
const nema=`<svg viewBox="-150 -150 300 300"><path d="M-140 -40 L140 -40" stroke="${W}" stroke-width="1.5"/>
<g fill="none" stroke="${G}" stroke-width="2.5" stroke-linecap="round"><path d="M0 -40 L0 -70"/><path d="M0 -62 Q-16 -80 -26 -74 Q-14 -64 0 -62"/><path d="M0 -56 Q18 -76 28 -68 Q16 -58 0 -56"/></g>
<g fill="none" stroke="${T}" stroke-width="2" stroke-linecap="round"><path d="M0 -40 Q-10 0 -70 20 Q-100 30 -110 70"/><path d="M0 -40 Q8 10 60 30 Q100 46 104 90"/><path d="M0 -40 Q-4 40 -20 110"/><path d="M-70 20 Q-40 60 -20 110"/><path d="M60 30 Q20 70 -20 110"/><path d="M-110 70 Q-60 96 -20 110"/></g>
${[[-70,20],[60,30],[-110,70],[104,90],[-20,110]].map(([x,y])=>`<circle cx="${x}" cy="${y}" r="7" fill="${T}"/><circle cx="${x}" cy="${y}" r="14" fill="none" stroke="${T}" stroke-opacity=".4"/>`).join('')}
<text x="0" y="-104" text-anchor="middle" style="font-size:12px;letter-spacing:.2em;fill:${G}">CONSENSUS BELOW THE SURFACE</text></svg>`;
const rings=`<svg viewBox="-150 -150 300 300">${Array.from({length:9},(_,i)=>{const r=14+i*12.5;return `<path d="${(()=>{let d='';for(let a=0;a<=360;a+=15){const rr=r*(1+0.04*Math.sin(a*Math.PI/45+i));const x=rr*Math.cos(a*Math.PI/180),y=rr*Math.sin(a*Math.PI/180);d+=(a?'L':'M')+x.toFixed(1)+' '+y.toFixed(1)}return d+'Z'})()}" fill="none" stroke="${i==8?G:W}" stroke-width="${i==8?3:1.2}" stroke-opacity="${i==8?1:.35+i*.06}"/>`}).join('')}
<text x="0" y="12" text-anchor="middle" style="font-family:Fraunces,serif;font-size:38px;fill:${G}">100</text><text x="0" y="32" text-anchor="middle" style="font-size:11px;letter-spacing:.3em">YEARS</text></svg>`;
const noren=`<svg viewBox="-150 -150 300 300"><path d="M-128 -104 L128 -104" stroke="${W}" stroke-width="5" stroke-linecap="round"/>
${[-1,0,1].map(k=>{const x=k*80;return `<path d="M${x-38} -100 L${x+38} -100 L${x+38} 70 Q${x+30} 84 ${x+20} 76 Q${x+8} 90 ${x} 80 Q${x-10} 92 ${x-20} 78 Q${x-30} 86 ${x-38} 72 Z" fill="rgba(16,48,58,.85)" stroke="${k?W:G}" stroke-width="${k?1.2:2}"/>`}).join('')}
<circle cx="0" cy="-20" r="26" fill="none" stroke="${G}" stroke-width="3"/><path d="M-14 -20 L14 -20 M0 -34 L0 -6" stroke="${G}" stroke-width="3"/>
<text x="0" y="118" text-anchor="middle" style="font-size:12px;letter-spacing:.25em;fill:${G}">TRUST · NAME · VALUE</text></svg>`;
const pts=[[0,-100],[95,-31],[59,81],[-59,81],[-95,-31]];
const kizuna=`<svg viewBox="-150 -150 300 300"><g fill="none" stroke="${R}" stroke-width="2.6" stroke-linecap="round">
${pts.map((p,i)=>pts.slice(i+1).map(q=>`<path d="M${p[0]} ${p[1]} Q${(p[0]+q[0])/4} ${(p[1]+q[1])/4} ${q[0]} ${q[1]}"/>`).join('')).join('')}</g>
${pts.map(([x,y])=>`<circle cx="${x}" cy="${y}" r="9" fill="#fff"/><circle cx="${x}" cy="${y}" r="17" fill="none" stroke="#fff" stroke-opacity=".35"/>`).join('')}
<circle r="10" fill="${R}"/><circle r="22" fill="none" stroke="${R}" stroke-opacity=".5"/></svg>`;
window.JV=[
{sc:[ikigai(0),kintsugi,enso],kn:['生き甲斐','金継ぎ','初心'],nm:['Ikigai','Kintsugi','Shoshin']},
{sc:[ikigai(1),omote,nema],kn:['三方よし','おもてなし','根回し'],nm:['Sanpo-Yoshi','Omotenashi','Nemawashi']},
{sc:[rings,noren,kizuna],kn:['百年','暖簾','絆'],nm:['100-Year Vision','Noren Value','Kizuna Ecosystem']}];
})();
window.jvInit=function(){
document.querySelectorAll('#mk .jp').forEach((jp,pi)=>{const ji=jp.querySelector('.ji');const d=JV[pi];
ji.querySelector('.jvs')?.remove();ji.querySelector('.jcap')?.remove();
ji.insertAdjacentHTML('beforeend',`<div class="jvs">${d.sc.map((s,k)=>`<div class="sc${k?'':' on'}">${s}</div>`).join('')}</div><div class="jcap"><div><div class="kn">${d.kn[0]}</div><div class="nm">${d.nm[0]}</div></div><div class="dt">${d.sc.map((s,k)=>`<i class="${k?'':'on'}"></i>`).join('')}</div></div>`);
const lis=[...jp.querySelectorAll('.jt :is(li,.t-li)')];
const set=k=>{ji.querySelectorAll('.sc').forEach((s,i)=>{s.classList.toggle('on',i==k);if(i==k)jvDraw(s)});ji.querySelectorAll('.dt i').forEach((s,i)=>s.classList.toggle('on',i==k));ji.querySelector('.kn').textContent=d.kn[k];ji.querySelector('.nm').textContent=d.nm[k];lis.forEach((l,i)=>l.classList.toggle('on',i==k))};
ji.querySelectorAll('.jvs svg').forEach((sv,si)=>{const fid='nf'+pi+'-'+si;const df=document.createElementNS('http://www.w3.org/2000/svg','defs');df.innerHTML='<filter id="'+fid+'" x="-20%" y="-40%" width="140%" height="180%"><feDropShadow dx="0" dy="1" stdDeviation="1" flood-color="#000" flood-opacity=".9"/><feDropShadow dx="0" dy="0" stdDeviation="3" flood-color="#000" flood-opacity=".7"/></filter>';sv.prepend(df);sv.querySelectorAll('text').forEach(t=>t.setAttribute('filter','url(#'+fid+')'))});ji.querySelectorAll('.jvs svg').forEach(sv=>sv.querySelectorAll('text').forEach(t=>{const g=t.closest('g[opacity]');(g&&g.parentNode===sv)?sv.appendChild(g):sv.appendChild(t)}));lis.forEach((l,i)=>{l.onclick=()=>set(i);l.onmouseenter=()=>{if(matchMedia('(hover:hover)').matches)set(i)}});set(0);jp.jvSet=set;});
return 'ok'};
function jvGo(){if(!document.querySelector('#mk .jp .ji'))return;jvInit();if('IntersectionObserver' in window){const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){const s=e.target.querySelector('.sc.on');if(s)jvDraw(s);io.unobserve(e.target)}}),{threshold:.35});document.querySelectorAll('#mk .jp .ji').forEach(j=>io.observe(j))}}if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',jvGo);else jvGo();
}() );
( function () {
(function(){function go(){(function(){
if(window.V2S)return;var ed=document.body.classList.contains("el-editor-active")||/el-preview/.test(location.search)||innerWidth>767;
var RM=matchMedia("(prefers-reduced-motion: reduce)").matches;
var V={list:[],ed:ed,rm:RM};window.V2S=V;
V.off=function(R){var sn=(R||document).querySelector(".sn");return sn?(parseFloat(getComputedStyle(sn).top)||0)+sn.getBoundingClientRect().height:0};
V.item=function(el){while(el.parentElement){var d=getComputedStyle(el.parentElement).display;if(d==="contents"||/grid|flex/.test(d))break;el=el.parentElement}return el};V.mob=function(){return innerWidth<768};
V.pin=function(o){var wrap=null,blk=null,cur=-1;o.step=o.step||.55;
function undo(){if(wrap){wrap.parentNode.insertBefore(blk,wrap);wrap.remove();blk.style.position="";blk.style.top="";blk.style.zIndex="";wrap=null}}
function setup(){undo();cur=-1;if(ed)return;blk=o.pick();if(o.nf)o.n=o.nf();if(!blk)return;var of=V.off(o.R),ah=innerHeight-of,bh=blk.getBoundingClientRect().height;
wrap=document.createElement("div");wrap.className="v2pin";blk.parentNode.insertBefore(wrap,blk);wrap.appendChild(blk);
o.sp=Math.round(innerHeight*o.step);o.fits=!RM&&bh<=ah-12;
if(o.fits){wrap.style.height=Math.round(bh+o.n*o.sp)+"px";blk.style.position="sticky";blk.style.zIndex="1";blk.style.top=Math.round(of+Math.max(0,(ah-bh)/2))+"px"}}
function upd(){if(!wrap)return;var r=wrap.getBoundingClientRect(),k;
if(o.fits)k=Math.floor((parseFloat(blk.style.top)-r.top)/o.sp+.001);else k=Math.floor((innerHeight*.55-r.top)/(r.height/o.n));
k=Math.max(0,Math.min(o.n-1,k));if(k!==cur){cur=k;o.on(k)}}
o.go=function(k){if(!wrap){o.on(k);return}var r=wrap.getBoundingClientRect(),y;
if(o.fits)y=r.top+scrollY-parseFloat(blk.style.top)+k*o.sp+o.sp*.3;else y=r.top+scrollY-innerHeight*.55+(k+.3)*r.height/o.n;scrollTo({top:y,behavior:"smooth"})};
V.list.push({setup:setup,upd:upd});return o};
V.side=function(o){var P=[].slice.call(o.host.children).filter(function(e){return e.classList.contains("pnl")});var cur=-1;
function setup(){if(ed)return;o.host.classList.add("v2stack");var g=o.gfx;g.classList.add("v2sg");g.style.position="sticky";g.style.zIndex="2";g.style.alignSelf="start";var m=V.mob(),of=V.off(o.R);g.style.top=(of+(m?0:24))+"px";if(m){var e=g,bg="";while(e&&e!==document.documentElement){var c=getComputedStyle(e).backgroundColor;if(c&&c!=="rgba(0, 0, 0, 0)"&&c!=="transparent"){bg=c;break}e=e.parentElement}bg=bg||"#0B1620";g.style.width="60%";g.style.marginLeft="auto";g.style.marginRight="auto";g.style.backgroundColor=bg;g.style.boxShadow="0 0 0 100vmax "+bg;g.style.clipPath="inset(-2px -100vmax -16px -100vmax)"}else{["width","marginLeft","marginRight","backgroundColor","boxShadow","clipPath"].forEach(function(k){g.style[k]=""})}}
function upd(){if(ed)return;var L=innerHeight*.5,k=0;P.forEach(function(p,i){if(p.getBoundingClientRect().top<=L)k=i});if(k!==cur){cur=k;o.on(k);P.forEach(function(p,i){p.classList.toggle("v2cur",i===k)})}}
o.go=function(k){var p=P[k];if(!p)return;scrollTo({top:p.getBoundingClientRect().top+scrollY-innerHeight*.45,behavior:"smooth"})};
V.list.push({setup:setup,upd:upd});return o};
V.flip=function(els,cls,cond){V.list.push({setup:function(){},upd:function(){if(ed)return;var L=innerHeight*.6;els.forEach(function(e){if(cond&&!cond())return;e.classList.toggle(cls,e.getBoundingClientRect().top<L)})}})};
V.row=function(bar){if(!bar)return;var mo=new MutationObserver(function(){if(bar.scrollWidth<=bar.clientWidth)return;var b=bar.querySelector("button.on");if(!b)return;bar.scrollTo({left:b.offsetLeft-(bar.clientWidth-b.offsetWidth)/2,behavior:"smooth"})});mo.observe(bar,{subtree:true,attributes:true,attributeFilter:["class"]});
bar.addEventListener("scroll",function(){bar.classList.toggle("v2end",bar.scrollLeft+bar.clientWidth>=bar.scrollWidth-4)},{passive:true})};
var t=0;function all(){V.list.forEach(function(x){x.upd()})}
V.start=function(){V.list.forEach(function(x){x.setup()});all()};
addEventListener("scroll",function(){if(!t)t=requestAnimationFrame(function(){t=0;all()})},{passive:true});
var rz=0,lw=innerWidth;addEventListener("resize",function(){clearTimeout(rz);rz=setTimeout(function(){if(Math.abs(innerWidth-lw)<2&&V.mob())return;lw=innerWidth;V.start()},250)});
var st=document.createElement("style");st.textContent=".v2stack>.pnl{display:block!important;margin-bottom:22px;opacity:.45;transition:opacity .5s}.v2stack>.pnl.v2cur{opacity:1}.v2stack>.pnl:last-child{margin-bottom:0}.v2sg{position:sticky;z-index:2;align-self:start}@media(prefers-reduced-motion:reduce){.v2stack>.pnl{opacity:1}}";document.head.appendChild(st);
})();
(function(){var V=window.V2S;if(!V||V.ed)return;var q=function(s,r){return (r||document).querySelector(s)},qa=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};var clk=function(s,k){var L=qa(s);if(L[k])L[k].click()};
V.off=function(){var h=document.querySelector('header.wp-block-template-part,header');var t=h?h.getBoundingClientRect().height:0;var hb=document.getElementById('wpadminbar');return Math.min(t,80)+(hb?hb.offsetHeight:0)};
function mode(m){var b=qa('.tg button')[m];if(b&&!b.classList.contains('on'))b.click()}
V.pin({pick:function(){return q('.tgw')},nf:function(){return V.mob()?qa('.pg .pc').length*2:2},on:function(k){if(!V.mob()){mode(k);return}var c=Math.floor(k/2);mode(k%2);qa('.pg .pc').forEach(function(p,i){p.classList.toggle('v2c',i===c)});var t=q('.tgw .v2dots');if(t)t.setAttribute('data-k',c)}});
V.pin({pick:function(){return q('.bowlw')},n:qa('button.dim').length||4,on:function(k){clk('button.dim',k)}});
qa('.jp').forEach(function(p,i){V.pin({pick:function(){return qa('.jp')[i]},n:qa('.jt :is(li,.t-li)',p).length||3,on:function(k){var P=qa('.jp')[i];var L=qa('.jt :is(li,.t-li)',P);if(L[k])L[k].click()}})});
if(!q('.tgw .v2dots')){var g=q('.tgw .pg');if(g){var d=document.createElement('div');d.className='v2dots';d.innerHTML=qa('.pc',g).map(function(){return '<i></i>'}).join('');g.parentNode.insertBefore(d,g)}}
qa('.pg .pc').forEach(function(p,i){if(i===0)p.classList.add('v2c')});
function st(){V.start();setTimeout(function(){if(!document.querySelector(".v2pin"))V.start()},1500)}if(document.readyState==="complete")setTimeout(st,300);else addEventListener("load",function(){setTimeout(st,300)});})();}if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",function(){setTimeout(go,200)});else setTimeout(go,200)})();
}() );
