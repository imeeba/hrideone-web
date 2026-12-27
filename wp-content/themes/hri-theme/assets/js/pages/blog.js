/* Behaviour written for this page on the live site (blog), with class names as in the block markup. */
( function () {
document.addEventListener('DOMContentLoaded',function(){document.querySelectorAll('.el-post__badge').forEach(function(b){if(/^(ไม่มีหมวดหมู่|Uncategorized)$/.test(b.textContent.trim()))b.remove()})});
}() );
( function () {
(function(){function go(){var p=location.pathname.replace(/\/page\/\d+\/?$/,'/').replace(/\/\d+\/?$/,'/');document.querySelectorAll('.bq-ch a').forEach(function(a){if(a.getAttribute('href')===p){a.classList.add('on');a.setAttribute('aria-current','page')}});document.querySelectorAll('.el-post').forEach(function(c){var m=c.querySelector('.el-post__meta-data'),h=c.querySelector('.el-post__title');if(m&&h&&!m.classList.contains('bq-date')){m.classList.add('bq-date');h.before(m)}})}if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',go);else go()})();
}() );
