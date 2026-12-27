/* Behaviour written for this page on the live site (in-house__leadership-development), with class names as in the block markup. */
( function () {
(function(){var L=function(i){return String.fromCharCode(65+i)};
function run(){var mk=document.getElementById('mk');if(!mk)return;var imgs=[].slice.call(mk.querySelectorAll('.row .el-post img')).map(function(i){return i.currentSrc||i.src});var tot=0,areas=0;
[].forEach.call(mk.querySelectorAll('.grp'),function(g){var pcs=[].slice.call(g.querySelectorAll('.pc')),ps=[].slice.call(g.querySelectorAll('.row .ps')),row=g.querySelector('.row');if(!row)return;var n=0;areas+=pcs.length;
ps.forEach(function(p,k){var arts=[].slice.call(p.querySelectorAll('.el-post'));var pc=pcs[k];var name=pc&&pc.querySelector('h3')?pc.querySelector('h3').textContent.trim():'';var multi=pcs.length>1;
if(pc&&pc.querySelector('.pk'))pc.querySelector('.pk').textContent=(multi?L(k)+' · ':'')+(arts.length?arts.length+' หลักสูตร':'ดูทั้งหมด');
arts.forEach(function(a){var l=a.querySelector('.el-post__thumbnail__link');if(l&&!l.querySelector('.tag')&&name)l.insertAdjacentHTML('beforeend','<span class="tag">'+(multi?L(k)+' · ':'')+name+'</span>')});n+=arts.length;tot+=arts.length;
if(!arts.length&&!p.querySelector('.mtile')){var t=document.createElement('div');t.className='mtile';t.innerHTML='<a class="more" href="/search-courses/"><span class="bg">'+imgs.slice(0,4).map(function(s){return '<img decoding="async" src="'+s+'" alt="">'}).join('')+'</span><i>'+(multi?L(k)+' · ':'')+name+'</i><b>ดูหลักสูตรทั้งหมด</b><span>ค้นหาหลักสูตร →</span></a>';p.appendChild(t);n++}});
if(n>5){row.classList.add('strip');if(!g.querySelector('.sctl')){var c=document.createElement('div');c.className='sctl';c.innerHTML='<button type="button" aria-label="ก่อนหน้า">←</button><button type="button" aria-label="ถัดไป">→</button>';row.after(c);var b=c.querySelectorAll('button');b[0].onclick=function(){row.scrollBy({left:-row.clientWidth*.8,behavior:'smooth'})};b[1].onclick=function(){row.scrollBy({left:row.clientWidth*.8,behavior:'smooth'})}}}
else row.style.gridTemplateColumns='repeat('+Math.max(n,1)+',1fr)';
var pil=g.querySelector('.pil');if(pil)pil.style.gridTemplateColumns='repeat('+pcs.length+',1fr)'});
var s=mk.querySelectorAll('.stats [data-c]');[].forEach.call(s,function(e){var c=e.getAttribute('data-c');if(c=='courses')e.textContent=tot;if(c=='areas')e.textContent=areas;if(c=='groups')e.textContent=mk.querySelectorAll('.grp').length})}
if(document.readyState=='loading')document.addEventListener('DOMContentLoaded',run);else run()})();
}() );
( function () {
(function(){
function run(){document.querySelectorAll('#mk .grp').forEach(function(g){
if(g.dataset.tb)return;var pcs=[].slice.call(g.querySelectorAll('.pc')),row=g.querySelector('.row');if(!row||!pcs.length)return;
var pss=[].slice.call(row.querySelectorAll('.ps'));g.dataset.tb=1;g.classList.add('tabs');row.classList.remove('strip');
var cnt=function(k){return pss[k]?pss[k].querySelectorAll('.el-post').length:0};
var live=[];pcs.forEach(function(p,k){if(!cnt(k)){p.classList.add('nofx');var pk=p.querySelector('.pk');if(pk)pk.textContent=pk.textContent.split('·')[0].trim()+' · หลักสูตร';var a=document.querySelector('#mk .jump a[href="#'+p.id+'"]');if(a)a.style.setProperty('display','none','important')}else live.push(k)});
var name=function(p){var h=p.querySelector('h3,h4');return h?h.innerText.trim():''};
var bar=document.createElement('div');bar.className='tbar';bar.setAttribute('role','tablist');var bs=[];
var mk=function(t,n,k){var b=document.createElement('button');b.type='button';b.setAttribute('role','tab');b.innerHTML=t+' <i>'+n+'</i>';b.onclick=function(){sel(k)};bar.appendChild(b);bs.push([b,k]);};
var total=0;live.forEach(function(k){total+=cnt(k)});
if(live.length>1)mk('ทั้งหมด',total,-1);live.forEach(function(k){mk(name(pcs[k]),cnt(k),k)});
var tip=document.createElement('span');tip.className='tip';tip.textContent='เลือกด้านที่สนใจ';bar.appendChild(tip);
row.parentNode.insertBefore(bar,row);
function sel(k){bs.forEach(function(x){x[0].classList.toggle('on',x[1]===k);x[0].setAttribute('aria-selected',x[1]===k)});g.classList.toggle('sel',k>=0);pcs.forEach(function(p,i){p.classList.toggle('on',i===k)});
pss.forEach(function(p,i){p.classList.toggle('hid',(k>=0&&i!==k)||!cnt(i))})}
g.tbSel=sel;live.forEach(function(k){pcs[k].onclick=function(e){if(e.target.closest('a'))return;sel(k)}});sel(live.length>1?-1:live[0]);
});
document.querySelectorAll('#mk .jump a').forEach(function(a){var id=(a.getAttribute('href')||'').slice(1);var pc=id&&document.getElementById(id);if(!pc||!pc.classList.contains('pc'))return;var g=pc.closest('.grp');if(!g||!g.tbSel)return;
if(!a.querySelector('.dn'))a.insertAdjacentHTML('beforeend','<span class="dn">↓</span>');
a.addEventListener('click',function(e){e.preventDefault();e.stopImmediatePropagation();var k=[].indexOf.call(g.querySelectorAll('.pc'),pc);g.tbSel(k);var b=g.querySelector('.tbar');window.scrollTo({top:b.getBoundingClientRect().top+window.scrollY-140,behavior:'smooth'})},true)});
function hs(){var id=location.hash.slice(1);var pc=id&&document.getElementById(id);if(!pc||!pc.classList.contains('pc')||pc.classList.contains('nofx'))return;var g=pc.closest('.grp');if(g&&g.tbSel){g.tbSel([].indexOf.call(g.querySelectorAll('.pc'),pc));var b=g.querySelector('.tbar');setTimeout(function(){window.scrollTo({top:b.getBoundingClientRect().top+window.scrollY-140})},60)}}
window.addEventListener('hashchange',hs);hs();
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',run);else run();})();
}() );
