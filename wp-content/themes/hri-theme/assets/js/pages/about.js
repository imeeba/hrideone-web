/* Behaviour written for this page on the live site (about), with class names as in the block markup. */
( function () {
document.addEventListener('DOMContentLoaded',function(){document.querySelectorAll('.ab-wave svg').forEach(function(s){s.setAttribute('preserveAspectRatio','none')})});
}() );
( function () {
document.addEventListener('DOMContentLoaded',function(){document.querySelectorAll('.el-post__badge').forEach(function(b){if(/^(ไม่มีหมวดหมู่|Uncategorized)$/.test(b.textContent.trim()))b.remove()})});
}() );
( function () {
(function(){function go(){if(document.body.classList.contains("el-editor-active"))return;[].forEach.call(document.querySelectorAll(".hlg"),function(g){if(g.getAttribute("data-hlg"))return;g.setAttribute("data-hlg","1");var it=g.querySelectorAll(".gallery-item");[].forEach.call(it,function(f,i){f.style.setProperty("--i",i)});var box=g.parentNode,w=box.querySelector(".hlg-more"),b=w&&w.querySelector(".el-button"),t=b&&b.querySelector(".el-button-text");if(!t)return;if(it.length<=16){w.style.display="none";return}var lg=(document.documentElement.lang||"th").slice(0,2),txt=lg==="en"?"View all "+it.length+" organizations":lg==="ja"?"\u5168"+it.length+"\u793e\u3092\u898b\u308b":t.textContent.replace(/\d+/,it.length),cl=lg==="en"?"Show fewer":lg==="ja"?"\u9589\u3058\u308b":"ย่อรายชื่อ";t.textContent=txt;b.setAttribute("role","button");b.setAttribute("tabindex","0");b.setAttribute("aria-expanded","false");function tg(e){if(e)e.preventDefault();var o=b.getAttribute("aria-expanded")!=="true";g.classList.toggle("all",o);b.setAttribute("aria-expanded",o?"true":"false");t.textContent=o?cl:txt}b.addEventListener("click",tg);b.addEventListener("keydown",function(e){if(e.key==="Enter"||e.key===" ")tg(e)})})}if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",go);else go()})()
}() );
( function () {
(function(){function fit(){var h=document.querySelector('body:has(.hri-style) header.wp-block-template-part');if(!h)return;var n=h.querySelector('nav.el-nav-menu--dropdown');if(!n)return;n.style.removeProperty('margin-top');var d=n.getBoundingClientRect().top-h.getBoundingClientRect().bottom;var m=parseFloat(getComputedStyle(n).marginTop)||0;n.style.setProperty('margin-top',(m-d)+'px','important');}document.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('.el-menu-toggle'))setTimeout(fit,30)});window.addEventListener('resize',fit);})();
}() );
