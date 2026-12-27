/* Behaviour written for this page on the live site (home), with class names as in the block markup. */
( function () {
document.addEventListener('DOMContentLoaded',function(){document.querySelectorAll('.el-post__badge').forEach(function(b){if(/^(ไม่มีหมวดหมู่|Uncategorized)$/.test(b.textContent.trim()))b.remove()})});
}() );
( function () {
document.addEventListener('DOMContentLoaded',function(){var m=document.querySelector('.bulbmap');if(!m)return;if(!('IntersectionObserver' in window)){m.classList.add('bm-on');return}var o=new IntersectionObserver(function(e){if(e[0].isIntersecting){m.classList.add('bm-on');o.disconnect()}},{threshold:.3});o.observe(m)});
}() );
( function () {
(function(){function go(){if(document.body.classList.contains("el-editor-active"))return;[].forEach.call(document.querySelectorAll(".hlg"),function(g){if(g.getAttribute("data-hlg"))return;g.setAttribute("data-hlg","1");var it=g.querySelectorAll(".gallery-item");[].forEach.call(it,function(f,i){f.style.setProperty("--i",i)});var box=g.parentNode,w=box.querySelector(".hlg-more"),b=w&&w.querySelector(".el-button"),t=b&&b.querySelector(".el-button-text");if(!t)return;if(it.length<=16){w.style.display="none";return}var lg=(document.documentElement.lang||"th").slice(0,2),txt=lg==="en"?"View all "+it.length+" organizations":lg==="ja"?"\u5168"+it.length+"\u793e\u3092\u898b\u308b":t.textContent.replace(/\d+/,it.length),cl=lg==="en"?"Show fewer":lg==="ja"?"\u9589\u3058\u308b":"ย่อรายชื่อ";t.textContent=txt;b.setAttribute("role","button");b.setAttribute("tabindex","0");b.setAttribute("aria-expanded","false");function tg(e){if(e)e.preventDefault();var o=b.getAttribute("aria-expanded")!=="true";g.classList.toggle("all",o);b.setAttribute("aria-expanded",o?"true":"false");t.textContent=o?cl:txt}b.addEventListener("click",tg);b.addEventListener("keydown",function(e){if(e.key==="Enter"||e.key===" ")tg(e)})})}if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",go);else go()})()
}() );
( function () {
(function(){function fit(){var h=document.querySelector('body:has(.hri-style) header.wp-block-template-part');if(!h)return;var n=h.querySelector('nav.el-nav-menu--dropdown');if(!n)return;n.style.removeProperty('margin-top');var d=n.getBoundingClientRect().top-h.getBoundingClientRect().bottom;var m=parseFloat(getComputedStyle(n).marginTop)||0;n.style.setProperty('margin-top',(m-d)+'px','important');}document.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('.el-menu-toggle'))setTimeout(fit,30)});window.addEventListener('resize',fit);})();
}() );
( function () {
var L={"al-001808": "เลื่อนขวา", "al-14a198": "2 / 7", "al-24d889": "1 / 7", "al-4f3616": "ดูรายละเอียด", "al-4f83a7": "5 / 7", "al-604cea": "7 / 7", "al-701aa4": "เลื่อนซ้าย", "al-7b23e5": "6 / 7", "al-992784": "4 / 7", "al-a8d90e": "Slides", "al-c9a301": "แกลเลอรี", "al-e3bd80": "3 / 7"};function go(){Object.keys(L).forEach(function(k){document.querySelectorAll('.'+k).forEach(function(e){var a=e.getAttribute('aria-label');if(!a||a==='ปุ่ม')e.setAttribute('aria-label',L[k])})})}go();document.addEventListener('DOMContentLoaded',go);addEventListener('load',go);
}() );
