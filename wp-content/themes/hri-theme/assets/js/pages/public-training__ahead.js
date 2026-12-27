/* Behaviour written for this page on the live site (public-training__ahead), with class names as in the block markup. */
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
(function(){if(document.body.classList.contains("el-editor-active")||innerWidth>767)return;function st(){var T=[].slice.call(document.querySelectorAll('.ah-ag .el-tab-title'));if(!T.length||!('IntersectionObserver' in window))return;var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){var t=e.target;if(!t.classList.contains('el-active'))t.click();io.unobserve(t)}})},{rootMargin:"0px 0px -40% 0px"});T.forEach(function(t){io.observe(t)})}if(document.readyState==="complete")setTimeout(st,300);else addEventListener("load",function(){setTimeout(st,300)})})();}if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",function(){setTimeout(go,200)});else setTimeout(go,200)})();
}() );
