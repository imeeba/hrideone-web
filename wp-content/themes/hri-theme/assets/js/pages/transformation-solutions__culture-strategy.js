/* Behaviour written for this page on the live site (transformation-solutions__culture-strategy), with class names as in the block markup. */
( function () {
(function(){function go(){document.querySelectorAll('.ga-mq .row').forEach(function(r){if(r.dataset.mq2)return;r.dataset.mq2='1';var k=[].slice.call(r.children);if(r.dataset.dup)k=k.slice(0,k.length/2);r.innerHTML='';for(var i=0;i<6;i++)k.forEach(function(n){var c=n.cloneNode(true);c.loading='eager';if(i)c.setAttribute('aria-hidden','true'),c.alt='';r.appendChild(c)})})}if(document.readyState==='complete')go();else window.addEventListener('load',go);})();
}() );
( function () {
(function(){var R=matchMedia('(prefers-reduced-motion: reduce)').matches;window.tsR=R;
window.tsPut=function(s){var c=s.classList[1];var sl=document.querySelector('.tsx-slot[data-s="'+c+'"]');if(sl){sl.innerHTML='';sl.appendChild(s)}};
function hh(){var ab0=document.getElementById('wpadminbar');if(document.body.classList.contains('hri-hdhide')){document.documentElement.style.setProperty('--hh',(ab0&&getComputedStyle(ab0).position=='fixed'?ab0.offsetHeight:0)+'px');return}var h=document.querySelector('header');var ab=document.getElementById('wpadminbar');var a=ab&&getComputedStyle(ab).position=='fixed'?ab.offsetHeight:0;if(!h){document.documentElement.style.setProperty('--hh',a+'px');return}var p=getComputedStyle(h).position;var v=(p=='sticky'||p=='fixed')?Math.max(0,h.getBoundingClientRect().bottom):a;if(p=='sticky'||p=='fixed')v=(parseFloat(getComputedStyle(h).top)||0)+h.offsetHeight;document.documentElement.style.setProperty('--hh',v+'px')}
hh();addEventListener('resize',hh);document.body.classList.add('hri-pagenav');var lastY=scrollY;addEventListener('scroll',function(){var y=scrollY;if(Math.abs(y-lastY)<6)return;var hd=y>lastY&&y>320&&!document.querySelector('header.wp-block-template-part .sub-menu[aria-hidden=false], header.wp-block-template-part .el-menu-toggle.el-active');document.body.classList.toggle('hri-hdhide',!!hd);lastY=y;hh()},{passive:true});addEventListener('load',hh);
var f=document.getElementById('tsfab'),b=document.getElementById('tsbar');if(f)(document.querySelector('main.hri-v2')||document.body).appendChild(f);if(b)(document.querySelector('main.hri-v2')||document.body).appendChild(b);
var hero=document.querySelector('.ga-hero');function fab(){var s=!hero||hero.getBoundingClientRect().bottom<80;if(f)f.classList.toggle('in',s);if(b)b.classList.toggle('in',s)}addEventListener('scroll',fab,{passive:true});fab();
window.tsQ=function(el){var r=el.getBoundingClientRect();return Math.max(0,Math.min(1,(innerHeight*.85-r.top)/(innerHeight*.5)))};
window.tsOn=function(fn){var t=0;function go(){if(t)return;t=requestAnimationFrame(function(){t=0;fn()})}addEventListener('scroll',go,{passive:true});addEventListener('resize',go);fn()};window.tsReady=function(f){document.readyState=='loading'?document.addEventListener('DOMContentLoaded',f):f()};})();tsReady(function(){var e=document.querySelector(".ccyc");if(!e)return;var nd=[].slice.call(e.querySelectorAll(".cy .nd")),dt=[].slice.call(e.querySelectorAll(".dts .dt")),arcs=[].slice.call(e.querySelectorAll(".cy svg circle[data-a]"));window.cultureCyc=function(k){nd.forEach(function(n,i){n.classList.toggle("done",i<k-1);n.classList.toggle("on",i==k-1)});dt.forEach(function(d,i){d.classList.toggle("on",i==k-1)});arcs.forEach(function(c,i){var on=i<k-1;c.setAttribute("stroke",on?"url(#cg)":"rgba(255,255,255,.12)");c.setAttribute("stroke-width",on?0.9:0.5);c.style.filter=on?"drop-shadow(0 0 1.5px #13B4BC)":""})};window.cultureCyc._v2=1;nd.forEach(function(n,i){n.dataset.i=i+1;n.onclick=function(){window.ccLock=1;cultureCyc(i+1)}});cultureCyc(1);var k=1;tsOn(function(){if(window.ccLock||innerWidth>767)return;var gr=e.querySelector(".gr")||e,rr=gr.getBoundingClientRect(),q=tsR?1:Math.max(0,Math.min(1,(innerHeight*.6-rr.top)/(rr.height*.9)));var n=Math.max(1,Math.min(5,1+Math.floor(q*5)));if(n!=k){k=n;cultureCyc(k)}})});
}() );
( function () {
(function(){if(document.body.classList.contains("el-editor-active")||/el-preview/.test(location.search))return;var s=document.currentScript,root=s.closest(".tsxw")||document;root.querySelectorAll(".tsn-w").forEach(function(w){if(w.contains(s))return;var c=w.querySelector(":scope>")||w;var f=document.createDocumentFragment();while(c.firstChild)f.appendChild(c.firstChild);w.replaceWith(f)});root.querySelectorAll(".tsn").forEach(function(e){e.className=[].filter.call(e.classList,function(c){return c!="tsn"&&!/^(elementor-|e-con|e-flex|e-child|e-parent|e-grid|e-lazy)/.test(c)}).join(" ");["data-id","data-element_type","data-e-type","data-settings"].forEach(function(a){e.removeAttribute(a)})})})();
}() );
( function () {
(function(){if(document.body.classList.contains('el-editor-active'))return;var RM=matchMedia('(prefers-reduced-motion: reduce)').matches;document.documentElement.classList.add('js');
function run(){var root=document.querySelectorAll('.ga-root');if(!root.length)return;
var sel='.ga-kick,.ga-h2,.ga-cols>.el-element,.ga-row,.ga-big,.ga-card,.ga-stat,.ga-q,.ga-qp,.ga-dt,.ga-dp,.ga-pc,.ga-ch,.ga-btn,.ga-diag';
document.querySelectorAll('.ga-root').forEach(function(r){r.querySelectorAll(sel).forEach(function(e){if(e.closest('.ga-hero'))return;e.classList.add('ga-rv');var p=e.parentElement,i=[].indexOf.call(p.children,e);e.style.setProperty('--d',Math.min(i,6))})});
function count(el){var h=el.querySelector('.el-heading-title');if(!h||h.dataset.done)return;h.dataset.done=1;var tn=h.firstChild;if(!tn||tn.nodeType!==3)return;var m=tn.nodeValue.match(/^(\D*)(\d+)(.*)$/);if(!m)return;var to=+m[2],from=to>1000?to-60:0,t0=null,D=1600;if(RM)return;function f(t){if(!t0)t0=t;var k=Math.min(1,(t-t0)/D),e=1-Math.pow(1-k,3);tn.nodeValue=m[1]+Math.round(from+(to-from)*e)+m[3];if(k<1)requestAnimationFrame(f)}tn.nodeValue=m[1]+from+m[3];requestAnimationFrame(f)}
function lite(svg){if(svg.dataset.done)return;svg.dataset.done=1;var n=svg.querySelectorAll('.ga-node');if(RM){n.forEach(function(x){x.classList.add('on')});return}var i=0;function step(){n.forEach(function(x,j){x.classList.toggle('on',j===i%4)});i++;setTimeout(step,i<4?700:2400)}step()}
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(!e.isIntersecting)return;var t=e.target;t.classList.add('in');if(t.classList.contains('ga-n'))count(t);if(t.tagName==='svg')lite(t);io.unobserve(t)})},{threshold:.18,rootMargin:'0px 0px -6% 0px'});
document.querySelectorAll('.ga-root .ga-rv,.ga-root .ga-n,.ga-root svg.ga-dia').forEach(function(e){io.observe(e)});
document.querySelectorAll('.ga-mq .row').forEach(function(r){if(!r.dataset.dup){r.dataset.dup=1;r.innerHTML+=r.innerHTML}})}
if(document.readyState!=='loading')run();else document.addEventListener('DOMContentLoaded',run)})();
}() );
( function () {
(function(){function fit(){var h=document.querySelector('body:has(.hri-style) header.wp-block-template-part');if(!h)return;var n=h.querySelector('nav.el-nav-menu--dropdown');if(!n)return;n.style.removeProperty('margin-top');var d=n.getBoundingClientRect().top-h.getBoundingClientRect().bottom;var m=parseFloat(getComputedStyle(n).marginTop)||0;n.style.setProperty('margin-top',(m-d)+'px','important');}document.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('.el-menu-toggle'))setTimeout(fit,30)});window.addEventListener('resize',fit);})();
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
(function(){var V=window.V2S;if(!V||V.ed)return;var q=function(s,r){return (r||document).querySelector(s)},qa=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};V.off=function(){var g=document.querySelector('.tsxw-ring');if(g){var c=getComputedStyle(g);return (parseFloat(c.top)||0)+g.getBoundingClientRect().height}var h=document.querySelector('header');return h?Math.min(h.getBoundingClientRect().height,80):0};
var mine=0,dep=0,P;function re(){if(V._b){V._p=1;return}if(dep>3)return;dep++;V._b=1;try{V.start()}finally{V._b=0}window.ccLock=P&&P.fits?1:0;if(V._p){V._p=0;re()}dep--}
P=V.pin({pick:function(){return q('.ccyc .gr')},n:5,on:function(k){if(!P||!P.fits)return;if(V._skip){V._skip=0;return}var L=qa('.ccyc .nd');if(!window.cultureCyc||!L[k]||L[k].classList.contains('on'))return;mine=1;window.cultureCyc(k+1);mine=0}});
function st(){var oc=window.cultureCyc;if(oc&&!oc._v2){window.cultureCyc=function(k){oc(k);if(!mine)V._skip=1;re()};window.cultureCyc._v2=1}re()}
if(document.readyState==="complete")setTimeout(st,300);else addEventListener("load",function(){setTimeout(st,300)});})();}if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",function(){setTimeout(go,200)});else setTimeout(go,200)})();
}() );
