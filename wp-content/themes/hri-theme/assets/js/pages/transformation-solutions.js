/* Behaviour written for this page on the live site (transformation-solutions), with class names as in the block markup. */
( function () {
(function(){function go(){document.querySelectorAll('.ga-mq .row').forEach(function(r){if(r.dataset.mq2)return;r.dataset.mq2='1';var k=[].slice.call(r.children);if(r.dataset.dup)k=k.slice(0,k.length/2);r.innerHTML='';for(var i=0;i<6;i++)k.forEach(function(n){var c=n.cloneNode(true);c.loading='eager';if(i)c.setAttribute('aria-hidden','true'),c.alt='';r.appendChild(c)})})}if(document.readyState==='complete')go();else window.addEventListener('load',go);})();
}() );
( function () {
(function(){function go(){if(document.body.classList.contains("el-editor-active"))return;[].forEach.call(document.querySelectorAll(".ga-mqn .gallery"),function(g){if(g.getAttribute("data-mq"))return;g.setAttribute("data-mq","1");var it=[].slice.call(g.querySelectorAll(".gallery-item"));if(!it.length)return;it.forEach(function(f){var m=f.querySelector("img");if(!m)return;m.removeAttribute("srcset");m.removeAttribute("sizes");m.loading="eager";var u=m.getAttribute("src")||"";if(/\.png$/.test(u)){m.onerror=function(){this.onerror=null;this.src=u};m.src=u.slice(0,-3)+"webp"}});var n=Math.max(2,Math.ceil(48/it.length));if(n%2)n++;for(var k=1;k<n;k++)it.forEach(function(f){var c=f.cloneNode(true);c.setAttribute("aria-hidden","true");var m=c.querySelector("img");if(m){m.alt="";var u=f.querySelector("img");m.onerror=function(){this.onerror=null;this.src=u.getAttribute("src").replace(/\.webp$/,".png")}}g.appendChild(c)})})}if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",go);else go()})()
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
