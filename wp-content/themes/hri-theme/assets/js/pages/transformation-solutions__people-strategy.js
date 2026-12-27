/* Behaviour written for this page on the live site (transformation-solutions__people-strategy), with class names as in the block markup. */
( function () {
(function(){function go(){document.querySelectorAll('.ga-mq .row').forEach(function(r){if(r.dataset.mq2)return;r.dataset.mq2='1';var k=[].slice.call(r.children);if(r.dataset.dup)k=k.slice(0,k.length/2);r.innerHTML='';for(var i=0;i<6;i++)k.forEach(function(n){var c=n.cloneNode(true);c.loading='eager';if(i)c.setAttribute('aria-hidden','true'),c.alt='';r.appendChild(c)})})}if(document.readyState==='complete')go();else window.addEventListener('load',go);})();
}() );
( function () {
(function(){if(document.body.classList.contains("el-editor-active")||/el-preview/.test(location.search))return;var s=document.currentScript,root=s.closest(".tsxw")||document;root.querySelectorAll(".tsn-w").forEach(function(w){if(w.contains(s))return;var c=w.querySelector(":scope>")||w;var f=document.createDocumentFragment();while(c.firstChild)f.appendChild(c.firstChild);w.replaceWith(f)});root.querySelectorAll(".tsn").forEach(function(e){e.className=[].filter.call(e.classList,function(c){return c!="tsn"&&!/^(elementor-|e-con|e-flex|e-child|e-parent|e-grid|e-lazy)/.test(c)}).join(" ");["data-id","data-element_type","data-e-type","data-settings"].forEach(function(a){e.removeAttribute(a)})})})();
}() );
( function () {
(function(){function go(){var r=document.querySelector('.plb');if(!r)return;var ph=r.querySelectorAll('.ph'),it=r.querySelectorAll('.pit'),tag=r.querySelector('.tag'),bar=r.querySelector('.prog i'),cur=0,user=false,t0=0,D=4000,vis=false,RM=matchMedia('(prefers-reduced-motion: reduce)').matches;function set(i){cur=i;ph.forEach(function(p,k){p.classList.toggle('on',k==i)});it.forEach(function(p,k){p.classList.toggle('on',k==i)});t0=performance.now()}it.forEach(function(el,i){el.tabIndex=0;el.addEventListener('mouseenter',function(){user=true;set(i);bar.style.width='0'});el.addEventListener('click',function(){user=true;set(i);bar.style.width='0'});el.addEventListener('keydown',function(e){if(e.key=='Enter'||e.key==' '){e.preventDefault();user=true;set(i)}})});if('IntersectionObserver' in window)new IntersectionObserver(function(e){vis=e[0].isIntersecting;if(vis)t0=performance.now()}).observe(r);function tick(now){if(vis&&!user&&!RM){var p=(now-t0)/D;if(p>=1){set((cur+1)%4);p=0}bar.style.width=(p*100)+'%'}requestAnimationFrame(tick)}requestAnimationFrame(tick)}if(document.readyState=='loading')document.addEventListener('DOMContentLoaded',go);else go()})();
}() );
( function () {
(function(){if(document.body.classList.contains("el-editor-active")||/el-preview/.test(location.search))return;var s=document.currentScript,root=s.closest(".tsxw")||document;root.querySelectorAll(".tsn-w").forEach(function(w){if(w.contains(s))return;var c=w.querySelector(":scope>")||w;var f=document.createDocumentFragment();while(c.firstChild)f.appendChild(c.firstChild);w.replaceWith(f)});root.querySelectorAll(".tsn").forEach(function(e){e.className=[].filter.call(e.classList,function(c){return c!="tsn"&&!/^(elementor-|e-con|e-flex|e-child|e-parent|e-grid|e-lazy)/.test(c)}).join(" ");["data-id","data-element_type","data-e-type","data-settings"].forEach(function(a){e.removeAttribute(a)})})})();
}() );
( function () {
(function(){function go(){var s=document.getElementById('cvx');if(!s)return;var st=s.querySelector('.cst'),R=matchMedia('(prefers-reduced-motion: reduce)').matches;function P0(){return innerWidth<768?[[28,6],[72,20],[28,80],[72,94]]:[[14,16],[86,20],[12,82],[88,80]]}function P1(){return innerWidth<768?[[26,12],[74,12],[26,88],[74,88]]:[[27,24],[73,24],[27,76],[73,76]]}function set(p){s.style.setProperty('--p',p);var W=st.clientWidth,H=st.clientHeight,a=P0(),b=P1(),cr=(innerWidth<768?95:130)*(.72+.28*p)+4;s.querySelectorAll('.ch').forEach(function(c,i){var x=a[i][0]+(b[i][0]-a[i][0])*p,y=a[i][1]+(b[i][1]-a[i][1])*p;c.style.left=x+'%';c.style.top=y+'%';var px=x/100*W,py=y/100*H,cx=W/2,cy=H/2,dx=px-cx,dy=py-cy,d=Math.hypot(dx,dy)||1,ex=(cx+dx/d*cr)/W*100,ey=(cy+dy/d*cr)/H*100,l=s.querySelector('.ln[data-i="'+i+'"]');l.setAttribute('d','M'+x+' '+y+' Q '+((x+ex)/2)+' '+y+' '+ex+' '+ey);var L=l.getTotalLength();l.style.strokeDasharray=L+' '+L;l.style.strokeDashoffset=L*(1-Math.min(1,p*1.2));l.style.opacity=.3+.7*p})}var last=-1,tk=0;function upd(){tk=0;var p=1;if(!R){var r=st.getBoundingClientRect(),vh=innerHeight,a=vh*.85,b=vh*.5-r.height/2;p=(a-r.top)/(a-b);p=Math.max(0,Math.min(1,p));p=p*p*(3-2*p)}if(Math.abs(p-last)>.002){last=p;set(p)}}function q(){if(!tk)tk=requestAnimationFrame(upd)}addEventListener('scroll',q,{passive:true});addEventListener('resize',function(){last=-1;q()});upd()}if(document.readyState=='loading')document.addEventListener('DOMContentLoaded',go);else go()})();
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
(function(){var V=window.V2S;if(!V||V.ed)return;var q=function(s,r){return (r||document).querySelector(s)},qa=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};var clk=function(s,k){var L=qa(s);if(L[k])L[k].click()};V.off=function(){var g=document.querySelector('.tsxw-ring');if(g){var c=getComputedStyle(g);return (parseFloat(c.top)||0)+g.getBoundingClientRect().height}var h=document.querySelector('header');return h?Math.min(h.getBoundingClientRect().height,80):0};
V.pin({pick:function(){return q('.plb')},n:qa('.plb .pit').length||4,on:function(k){clk('.plb .pit',k)}});function st(){V.start();setTimeout(function(){if(!document.querySelector(".v2pin"))V.start()},1500);setTimeout(function(){if(!document.querySelector(".v2pin"))V.start()},3500)}if(document.readyState==="complete")setTimeout(st,300);else addEventListener("load",function(){setTimeout(st,300)});})();}if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",function(){setTimeout(go,200)});else setTimeout(go,200)})();
}() );
