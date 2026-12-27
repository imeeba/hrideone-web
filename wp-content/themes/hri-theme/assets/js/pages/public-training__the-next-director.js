/* Behaviour written for this page on the live site (public-training__the-next-director), with class names as in the block markup. */
( function () {
(function(){document.querySelectorAll('[class*="mkd_"]').forEach(function(e){[].slice.call(e.classList).forEach(function(c){var m=c.match(/^mkd_([a-z0-9-]+)_(.*)$/);if(m)e.setAttribute('data-'+m[1],m[2])})})})();
}() );
( function () {
(function(){var f=function(){
var R=document.getElementById('ndx');if(!R)return;
var $=function(s){return R.querySelector(s)},$$=function(s){return [].slice.call(R.querySelectorAll(s))};
function pick(sel,k){$$(sel+'>.pnl').forEach(function(p){p.classList.toggle('on',+p.getAttribute('data-k')===k)})}
var zm=$('.zm');$$('.tg button').forEach(function(b){b.onclick=function(){$$('.tg button').forEach(function(x){x.classList.toggle('on',x===b)});b.classList.toggle('dd',b.dataset.m==='1');if(zm)zm.classList.toggle('dir',b.dataset.m==='1')}});
window.ndMode=function(m){$$('.tg button')[m].click()};
var pli=$$('.pl :is(li,.t-li)'),pim=$$('.pv img');var ps=function(k){pli.forEach(function(l,i){l.classList.toggle('on',i===k)});pim.forEach(function(l,i){l.classList.toggle('on',i===k)})};pli.forEach(function(l,i){l.onclick=function(){ps(i)};l.onmouseenter=function(){ps(i)}});window.ndPain=ps;
var os=function(k){$$('.ring .nd').forEach(function(n,i){n.classList.toggle('on',i===k)});$$('.ring .sp').forEach(function(n,i){n.classList.toggle('on',i===k)});pick('.od',k)};
$$('.ring .nd').forEach(function(n,i){n.onclick=function(){os(i)};n.onmouseenter=function(){os(i)}});window.ndOut=os;
var gold=$('.stairs .gold'),L=gold?gold.getTotalLength():0;if(gold)gold.style.strokeDasharray=L;var nd=$$('.stairs .st').length;
var ds=function(k){$$('.stairs .st').forEach(function(n,i){n.classList.toggle('on',i===k);n.classList.toggle('done',i<k)});if(gold){gold.style.transition='stroke-dashoffset 1.2s';gold.style.strokeDashoffset=L*(1-(k*200+160)/(nd*200))}pick('.dp',k)};
$$('.stairs .st').forEach(function(n,i){n.onclick=function(){ds(i)}});ds(0);window.ndDay=ds;
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.15});$$('.rv').forEach(function(e){io.observe(e)});
window.ndAll=function(){$$('.rv').forEach(function(e){e.classList.add('in')})};
var f=document.getElementById('ndfab');if(f)f.classList.add('on');
};if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",f);else f()})();
}() );
( function () {
window.addEventListener('DOMContentLoaded',function(){var R=document.getElementById('ndx');if(!R)return;var F=document.getElementById('ndfab');if(F){var st=document.createElement('style');st.textContent='#ndfab{opacity:0!important;visibility:hidden!important;pointer-events:none!important;transform:translateY(16px)!important;transition:opacity .35s,transform .35s,visibility .35s!important}body.v2fab #ndfab{opacity:1!important;visibility:visible!important;pointer-events:auto!important;transform:none!important}';document.head.appendChild(st);var H=R.querySelector('.hero .cta')||R.querySelector('.hero');var C=R.querySelector('section.cl')||R.querySelector('.cl');var tk=0;function upd(){tk=0;var past=H?H.getBoundingClientRect().bottom<0:scrollY>innerHeight;var inC=false;if(C){var r=C.getBoundingClientRect();inC=r.top<innerHeight&&r.bottom>0}document.body.classList.toggle('v2fab',past&&!inC)}addEventListener('scroll',function(){if(!tk){tk=1;requestAnimationFrame(upd)}},{passive:true});addEventListener('resize',upd);upd()}
function lum(c){var m=String(c).match(/[\d.]+/g);if(!m)return 1;return (0.299*m[0]+0.587*m[1]+0.114*m[2])/255}
function fix(){R.querySelectorAll('svg text').forEach(function(t){if(t.dataset.nf)return;t.dataset.nf=1;t.style.stroke='none';t.style.strokeWidth='0';t.style.paintOrder='normal';var f=getComputedStyle(t).fill;if(lum(f)>0.55){t.style.filter='drop-shadow(0 1px 1.5px rgba(0,0,0,.9)) drop-shadow(0 0 5px rgba(0,0,0,.55))'}})}
fix();new MutationObserver(function(){fix()}).observe(R,{childList:true,subtree:true});});
}() );
( function () {
(function(){function f(){var R=document.getElementById("ndx");var s=R&&R.querySelector(".stairs");if(!s||!window.ndDay)return;var st=[].slice.call(s.querySelectorAll(".st"));var m=document.createElement("div");m.className="stm";var bs=st.map(function(n,i){var b=document.createElement("button");b.type="button";b.textContent="DAY "+(i+1);b.onclick=function(){window.ndDay(i)};m.appendChild(b);return b});var bar=document.createElement("div");bar.className="bar";bar.innerHTML="<i></i>";m.appendChild(bar);s.parentNode.insertBefore(m,s.nextSibling);var o=window.ndDay;function sync(k){bs.forEach(function(b,i){b.classList.toggle("on",i===k);b.classList.toggle("done",i<k)});bar.firstChild.style.width=((k+1)/bs.length*100)+"%"}window.ndDay=function(k){o(k);sync(k)};st.forEach(function(n,i){n.onclick=function(){window.ndDay(i)}});var c=st.findIndex(function(n){return n.classList.contains("on")});sync(c<0?0:c)}if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",function(){setTimeout(f,0)});else f()})();
}() );
( function () {
(function(){function f(){if(document.body.classList.contains("el-editor-active")||/el-preview/.test(location.search))return;var R=document.getElementById("ndx");if(!R)return;var dp=R.querySelector(".dp"),stm=R.querySelector(".stm"),sn=R.querySelector(".sn");if(!dp||!stm||!window.ndDay)return;
dp.classList.add("in");var P=[].slice.call(dp.children).filter(function(e){return e.classList.contains("pnl")});var B=[].slice.call(stm.querySelectorAll("button"));
var st=document.createElement("style");st.textContent="#ndx .stm.ss button{all:unset;box-sizing:border-box;cursor:pointer;text-align:center;padding:12px 6px;border-radius:14px;border:1px solid rgba(255,255,255,.16);background:rgba(255,255,255,.03);color:rgba(255,255,255,.6);font:600 13px/1.2 'Fraunces','IBM Plex Sans Thai',serif;letter-spacing:.08em;transition:.3s}#ndx .stm.ss button.done{border-color:rgba(217,181,108,.55);color:#D9B56C}#ndx .stm.ss button.on{background:linear-gradient(100deg,#F3DDA6,#D9B56C 50%,#B8893E);border-color:transparent;color:#1A1208}#ndx .stm.ss .bar{grid-column:1/-1;height:2px;background:rgba(255,255,255,.12);border-radius:2px;overflow:hidden}#ndx .stm.ss .bar i{display:block;height:100%;background:linear-gradient(90deg,#B8893E,#F3DDA6);transition:width .8s}#ndx{overflow:clip!important}#ndx .dp.ss{display:block!important;background:none!important;border:0!important;padding:0!important;border-radius:0!important;box-shadow:none!important}#ndx .dp.ss>.pnl{display:grid!important;margin-bottom:28px}#ndx .dp.ss>.pnl:last-child{margin-bottom:0}#ndx .stm.ss{display:grid!important;grid-template-columns:repeat(6,1fr);gap:10px;position:sticky;z-index:20;background:rgba(10,20,28,.92);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);padding:12px 0 10px;margin:0 0 28px}@media(max-width:767px){#ndx .stm.ss{grid-template-columns:repeat(3,1fr);margin:0 -20px 24px;padding:12px 20px 10px}}";document.head.appendChild(st);
var props=["gridTemplateColumns","columnGap","rowGap","alignItems","padding","borderRadius","backgroundColor","backgroundImage","border","boxShadow"];
function lay(){dp.classList.remove("ss");var cs=getComputedStyle(dp);P.forEach(function(p){props.forEach(function(k){p.style[k]=cs[k]})});dp.classList.add("ss");stm.classList.add("ss");stm.style.top=(sn?(parseFloat(getComputedStyle(sn).top)||0)+sn.getBoundingClientRect().height:0)+"px"}
lay();addEventListener("resize",lay);
var cur=-1;function spy(){var line=stm.getBoundingClientRect().bottom+innerHeight*.3,k=0;P.forEach(function(p,i){if(p.getBoundingClientRect().top<=line)k=i});if(k!==cur){cur=k;window.ndDay(k)}}
var t=0;addEventListener("scroll",function(){if(!t)t=requestAnimationFrame(function(){t=0;spy()})},{passive:true});spy();
function go(i){var y=P[i].getBoundingClientRect().top+scrollY-stm.getBoundingClientRect().height-(parseFloat(stm.style.top)||0)-12;scrollTo({top:y,behavior:"smooth"})}
B.forEach(function(b,i){b.onclick=function(){go(i)}});[].forEach.call(R.querySelectorAll(".stairs .st"),function(n,i){n.onclick=function(){go(i)}});
}if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",function(){setTimeout(f,50)});else setTimeout(f,50)})();
}() );
( function () {
(function(){function f(){var R=document.getElementById("ndx");if(!R)return;var a=[].filter.call(R.querySelectorAll(".sn a"),function(x){return /สมัคร/.test(x.textContent)})[0],c=R.querySelector("section.cl");if(!a||!c)return;var s=document.createElement("style");s.textContent="#ndx .sn a.v2h{opacity:0!important;pointer-events:none!important;transform:translateY(-6px)!important}#ndx .sn a{transition:opacity .3s,transform .3s}";document.head.appendChild(s);function u(){var r=c.getBoundingClientRect();a.classList.toggle("v2h",r.top<innerHeight&&r.bottom>0)}addEventListener("scroll",u,{passive:true});u()}if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",f);else f()})();
}() );
( function () {
(function(){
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
(function(){var go=function(){var V=window.V2S,R=document.getElementById("ndx");if(!V||!R||V.ed)return;
var B=[].slice.call(R.querySelectorAll(".tg button")),zm=R.querySelector(".zm");
function setM(m){B.forEach(function(x,i){x.classList.toggle("on",i===m)});if(B[1])B[1].classList.toggle("dd",m===1);if(zm)zm.classList.toggle("dir",m===1)}
var tog=V.pin({R:R,n:2,pick:function(){return V.mob()?zm:R.querySelector("#nd-shift .w")},on:setM});
B.forEach(function(b,i){b.onclick=function(){tog.go(i)}});
var pl=R.querySelector(".pl");var pp=V.pin({R:R,n:4,pick:function(){return pl},on:function(k){window.ndPain(k)}});
[].forEach.call(R.querySelectorAll(".pl :is(li,.t-li)"),function(l,i){l.onclick=function(){pp.go(i)};l.onmouseenter=null});
var ring=R.querySelector(".ring");var so=V.side({R:R,gfx:V.item(ring.closest("svg")||ring),host:R.querySelector(".od"),n:4,on:function(k){window.ndOut(k)}});
[].forEach.call(R.querySelectorAll(".ring .nd"),function(n,i){n.onclick=function(){so.go(i)};n.onmouseenter=null});
V.row(R.querySelector(".stm"));V.start()};function s(){setTimeout(go,200)}if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",s);else s()})();
}() );
