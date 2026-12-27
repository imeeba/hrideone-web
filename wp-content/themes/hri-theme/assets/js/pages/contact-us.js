/* Behaviour written for this page on the live site (contact-us), with class names as in the block markup. */
( function () {
document.addEventListener("DOMContentLoaded",function(){function q(s,r){return[].slice.call((r||document).querySelectorAll(s))}
q('.pain .el-image-box-description').forEach(function(d){var p=d.innerHTML.split(/<br\s*\/?>\s*<br\s*\/?>/i);if(p.length<2)return;d.innerHTML='<span class="pd">'+p[0].trim()+'</span><details class="sol"><summary>ทางออกจากหลักสูตร <i aria-hidden="true">+</i></summary><p class="sp">'+p.slice(1).join(' ').trim()+'</p></details>'});
q('.outc .el-icon-box-title').forEach(function(t){var e=t.querySelector('a,span')||t;var h=e.innerHTML,i=h.indexOf(':');if(i<0)return;e.innerHTML=h.slice(0,i).trim()+'<span class="st">'+h.slice(i+1).trim()+'</span>'});
q('.phh .el-heading-title').forEach(function(t){var m=t.textContent.match(/^\s*(PHASE\s*\d+)\s*:\s*(.*)$/i);if(m)t.innerHTML='<span class="ph-n">'+m[1]+'</span>'+m[2]});
var L=q('.sn a[href^="#"]'),S=L.map(function(a){return document.getElementById(a.getAttribute('href').slice(1))});
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){var i=S.indexOf(e.target);L.forEach(function(a,j){a.classList.toggle('is-on',i===j)})}})},{rootMargin:'-45% 0px -50% 0px'});S.forEach(function(s){s&&io.observe(s)})}});
}() );
( function () {
document.addEventListener("DOMContentLoaded",function(){var m={"form_fields[name]":"name","form_fields[field_00ea703]":"organization","form_fields[field_b307421]":"tel","form_fields[email]":"email"};for(var k in m){var e=document.querySelector("[name=\""+k+"\"]");if(e)e.setAttribute("autocomplete",m[k]);}});
}() );
