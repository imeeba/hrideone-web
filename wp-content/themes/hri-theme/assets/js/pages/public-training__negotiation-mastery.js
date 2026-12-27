/* Behaviour written for this page on the live site (public-training__negotiation-mastery), with class names as in the block markup. */
( function () {
(function(){var root=document.getElementById("nm4");if(!root)return;function els(){return [].slice.call(document.querySelectorAll("#nm4 .nm-fab, #nm4 .nm-mbar"))}function go(){var s=root.querySelectorAll(":scope > .t-section");if(!s.length)return;var hb=s[0].getBoundingClientRect().bottom,lt=s[s.length-1].getBoundingClientRect().top;var on=hb<60&&lt>innerHeight*0.9;els().forEach(function(b){b.style.setProperty("transition","opacity .3s,transform .3s,visibility .3s","important");b.style.setProperty("opacity",on?"1":"0","important");b.style.setProperty("visibility",on?"visible":"hidden","important");b.style.setProperty("pointer-events",on?"auto":"none","important");b.style.setProperty("transform",on?"none":"translateY(16px)","important")})}addEventListener("scroll",go,{passive:true});addEventListener("resize",go);if(document.readyState!="loading")go();else document.addEventListener("DOMContentLoaded",go);setTimeout(go,800)})();
}() );
( function () {
(function(){function fit(){var h=document.querySelector('body:has(.hri-style) header.wp-block-template-part');if(!h)return;var n=h.querySelector('nav.el-nav-menu--dropdown');if(!n)return;n.style.removeProperty('margin-top');var d=n.getBoundingClientRect().top-h.getBoundingClientRect().bottom;var m=parseFloat(getComputedStyle(n).marginTop)||0;n.style.setProperty('margin-top',(m-d)+'px','important');}document.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('.el-menu-toggle'))setTimeout(fit,30)});window.addEventListener('resize',fit);})();
}() );
( function () {
(function(){
var R=document.getElementById('nm4');if(!R)return;
var $=function(s,c){return (c||R).querySelector(s)},$$=function(s,c){return Array.prototype.slice.call((c||R).querySelectorAll(s))};
var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
if('IntersectionObserver' in window&&!reduce){R.classList.add('nm-anim');var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('nm-in');io.unobserve(e.target)}})},{rootMargin:'0px 0px -10% 0px',threshold:.12});$$('.nm-rv,.nm-jpop').forEach(function(el){io.observe(el)})}
var sx=document.getElementById('nmSplit');$$('.nm-mode').forEach(function(b){b.addEventListener('click',function(){var sp=b.dataset.mode==='split';sx.classList.toggle('is-split',sp);$$('.nm-mode').forEach(function(x){x.setAttribute('aria-pressed',String(x===b))})})});
var M=function(l,v,w,c){return '<div><div style="display:flex;justify-content:space-between;font-size:14px;color:#C9D4DC"><span>'+l+'</span><b style="color:#FFFFFF">'+v+'</b></div><div style="height:10px;border-radius:10px;background:rgba(255,255,255,.1);margin-top:6px"><div class="nm-mb" style="height:100%;width:0;border-radius:10px;background:'+c+';transition:width .7s cubic-bezier(.2,.8,.2,1)" data-w="'+w+'%"></div></div></div>'};
var RES={A:{tag:'ยอมง่าย',bg:'#C9D4DC',best:0,title:'ปิดดีลได้วันนี้ แต่กำไรหายไปเกือบ 1 ใน 3',why:'ถ้ากำไรขั้นต้นอยู่ที่ 30% การลด 10% ทำให้กำไรหายไปเกือบ 1 ใน 3 และลูกค้าจะจำไว้ว่าราคานี้ต่อรองได้เสมอ ครั้งหน้าก็จะขอลดอีก',m:[['โอกาสปิดดีล','สูง',90,'#13B4BC'],['กำไร','ต่ำ',30,'#E5484D'],['ดีลครั้งต่อไป','โดนขอลดอีก',35,'#E5484D']]},
B:{tag:'แข็งเกินไป',bg:'#C9D4DC',best:0,title:'รักษาราคาไว้ได้ แต่ดีลเสี่ยงหลุด',why:'ลูกค้ารู้สึกว่าไม่ได้รับการรับฟัง ไม่มีทางไปต่อ จึงมีโอกาสหันไปคุยกับคู่แข่งแทน แม้ราคาจะไม่ใช่ปัญหาที่แท้จริงก็ตาม',m:[['โอกาสปิดดีล','ต่ำ',30,'#E5484D'],['กำไร','ดี (ถ้าปิดได้)',75,'#13B4BC'],['ความสัมพันธ์','ตึงเครียด',35,'#E5484D']]},
C:{tag:'ขยายเค้ก',bg:'#F2A93B',best:1,title:'ได้ดีล ราคาไม่ลด แถมได้สัญญาระยะยาว',why:'เมื่อถามจนเข้าใจความต้องการจริงของลูกค้า คุณจะหาข้อเสนอที่ทั้งสองฝ่ายได้มากขึ้น แทนการแย่งส่วนลดกัน',m:[['โอกาสปิดดีล','สูง',85,'#13B4BC'],['กำไร','รักษาไว้ได้',85,'#13B4BC'],['ความสัมพันธ์','แข็งแรงขึ้น',90,'#F2A93B']]}};
(function(){if(document.body.classList.contains('el-editor-active'))return;['A','B','C'].forEach(function(k){var c=document.querySelector('#nm4 .nm-rd-'+k);if(!c)return;var t=function(s){var e=c.querySelector(s);return e?e.textContent.trim():''};var r=RES[k];r.tag=t('.nm-rd-tag')||r.tag;r.title=t('.nm-rd-title')||r.title;r.why=t('.nm-rd-why')||r.why;r.m.forEach(function(x,i){x[0]=t('.nm-rd-l'+i)||x[0];x[1]=t('.nm-rd-v'+i)||x[1]})});$$('#nm4 .nm-optsrc').forEach(function(w,i){var k='ABC'.charAt(i);var b=document.createElement('button');b.type='button';b.className='nm-opt';b.setAttribute('data-k',k);b.setAttribute('aria-pressed','false');b.innerHTML='<span class="nm-optk">'+k+'</span><span></span>';b.lastChild.textContent=w.textContent.trim();var c=(w.querySelector(':scope>.el-widget-container')||w)||w;c.innerHTML='';c.appendChild(b)});$$('#nm4 .nm-moresrc').forEach(function(w){var c=(w.querySelector(':scope>.el-widget-container')||w)||w;var d=document.createElement('details');d.className='nm-more';d.setAttribute('style',"margin-top:12px");var s=document.createElement('summary');s.setAttribute('style',"cursor:pointer;font-size:14px;font-weight:500;color:#0B6E73;min-height:32px;display:flex;align-items:center");s.textContent='อ่านเพิ่ม';d.appendChild(s);while(c.firstChild)d.appendChild(c.firstChild);c.appendChild(d)})})();
$$('.nm-opt').forEach(function(b){b.addEventListener('click',function(){var r=RES[b.dataset.k];$$('.nm-opt').forEach(function(x){x.setAttribute('aria-pressed',String(x===b))});
$('#nmResEmpty').hidden=true;$$('#nm4 .nm-res').forEach(function(p){var on=p.getAttribute('data-k')===b.dataset.k;p.classList.toggle('on',on);if(on){var bars=p.querySelectorAll('.nm-mb');bars.forEach(function(el){el.style.width='0'});requestAnimationFrame(function(){requestAnimationFrame(function(){bars.forEach(function(el){el.style.width=el.dataset.w})})})}})})});
var END=(function(){var c=document.querySelector('#nm4 .nmcdw .el-countdown-wrapper');var d=c&&parseInt(c.getAttribute('data-date'),10);return d?d*1000:Date.parse('2026-12-26T00:00:00+07:00')})(),cd=$('#nmCd'),eb=$('#nmEB');
function tick(){var l=END-Date.now();if(l<=0){if(eb)eb.hidden=true;return}var p=function(n){return String(n).padStart(2,'0')};if(cd)cd.textContent=Math.floor(l/864e5)+' วัน '+p(Math.floor(l/36e5)%24)+':'+p(Math.floor(l/6e4)%60)+' ชม.'}
tick();setInterval(tick,30000);
$$('.nm-yt').forEach(function(b){b.addEventListener('click',function(){var f=document.createElement('iframe');f.src='https://www.youtube.com/embed/'+b.dataset.id+'?autoplay=1&rel=0';f.title='รีวิวผู้เรียน Negotiation Mastery';f.allow='autoplay; encrypted-media; picture-in-picture';f.allowFullscreen=true;f.referrerPolicy='strict-origin-when-cross-origin';f.style.cssText='width:100%;aspect-ratio:9/16;border:0;border-radius:16px;display:block';b.replaceWith(f)})});
var G=window.NM4_GALLERY||[];
var gal=document.getElementById('nmGallery');
if(!G.length){if(gal)gal.hidden=true}else{
var tr=$('#nmGTrack'),dots=$('#nmGDots'),N=G.length,pos=N,lock=0;
for(var k=0;k<3*N;k++){var g=G[k%N];var fg=document.createElement('figure');fg.className='nm-slide';fg.innerHTML='<img decoding="async" src="'+g[0]+'" alt="'+(k>=N&&k<2*N?g[1]:'')+'" loading="lazy">';tr.appendChild(fg)}
for(var d=0;d<N;d++){var s=document.createElement('span');s.className='nm-dot';dots.appendChild(s)}
var sl=tr.children,dt=dots.children;
function draw(anim){tr.style.transition=anim?'':'none';tr.style.transform='translateX(calc(50% - (var(--sw) + 20px) * '+pos+' - var(--sw) / 2))';for(var i=0;i<sl.length;i++){sl[i].style.transition=anim?'':'none';sl[i].classList.toggle('on',i===pos);sl[i].classList.toggle('nb',Math.abs(i-pos)===1)}var gi=((pos%N)+N)%N;for(var j=0;j<N;j++)dt[j].classList.toggle('on',j===gi)}
function go(dir){pos+=dir;draw(true);if(pos>=2*N||pos<N){clearTimeout(lock);lock=setTimeout(function(){pos+=pos>=2*N?-N:N;draw(false)},750)}}
draw(false);$('#nmGNext').addEventListener('click',function(){go(1)});$('#nmGPrev').addEventListener('click',function(){go(-1)});
var auto=setInterval(function(){go(1)},3500);gal.addEventListener('mouseenter',function(){clearInterval(auto)});gal.addEventListener('mouseleave',function(){auto=setInterval(function(){go(1)},3500)});
}

})();
}() );
( function () {
(function(){document.querySelectorAll('#nm4 .el-widget-button.nx-w').forEach(function(w){var a=w.querySelector('a');if(a&&!a.getAttribute('href')){w.setAttribute('role','button');w.tabIndex=0;w.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();w.click()}})}})})();
}() );
( function () {
(function(){var h=document.querySelector('header.wp-block-template-part');function s(){if(!h)return;var a=document.getElementById('wpadminbar');var m=(a&&getComputedStyle(a).position==='fixed')?a.offsetHeight:0;var b=h.getBoundingClientRect().bottom;document.documentElement.style.setProperty('--nxtop',Math.max(m,Math.round(b))+'px')}s();addEventListener('resize',s);addEventListener('scroll',s,{passive:true});setTimeout(s,800)})();
}() );
( function () {
document.querySelectorAll('#nm4 [data-nm-open]').forEach(function(b){b.addEventListener('click',function(){setTimeout(function(){var f=document.querySelector('#nm4 .nxnf input:not([type=hidden])');f&&f.focus()},80)})});
}() );
( function () {
// The enquiry window of this page: every "สอบถามโปรโมชั่น" button opens it, the floating button and the
// phone bar hide while it is open (the form inside is the site's own lead form).
var modal = document.getElementById( 'nmModal' );
if ( ! modal ) {
	return;
}
var fab = document.querySelector( '.nm-fab' ), bar = document.getElementById( 'nmBar' );
function off( el, hide ) {
	if ( el ) {
		el.hidden = hide;
		el.classList.toggle( 'hri-off', hide );
	}
}
function closed() {
	return modal.classList.contains( 'hri-off' );
}
function sync() {
	off( fab, ! closed() );
	off( bar, ! closed() );
}
function open( event ) {
	if ( event ) {
		event.preventDefault();
	}
	off( modal, false );
	sync();
	setTimeout( function () {
		var first = modal.querySelector( 'input:not([type=hidden])' );
		if ( first ) {
			first.focus();
		}
	}, 50 );
}
function close( event ) {
	if ( event ) {
		event.preventDefault();
	}
	off( modal, true );
	sync();
}
[].forEach.call( document.querySelectorAll( '.d-nm-open, [data-nm-open]' ), function ( b ) {
	b.addEventListener( 'click', open );
} );
[].forEach.call( document.querySelectorAll( '.d-nm-close, [data-nm-close]' ), function ( b ) {
	b.addEventListener( 'click', close );
} );
modal.addEventListener( 'click', function ( event ) {
	if ( event.target === modal ) {
		close();
	}
} );
document.addEventListener( 'keydown', function ( event ) {
	if ( event.key === 'Escape' && ! closed() ) {
		close();
	}
} );
sync();
}() );
( function () {
var L={"al-2c73fc": "เลือกคำตอบ", "al-54176a": "รูปถัดไป", "al-74b46e": "เลือกแบบการเจรจา", "al-839094": "รูปก่อนหน้า", "al-88b24b": "ปิดฟอร์ม", "al-ec7e69": "เล่นคลิปรีวิวผู้เรียน"};function go(){Object.keys(L).forEach(function(k){document.querySelectorAll('.'+k).forEach(function(e){var a=e.getAttribute('aria-label');if(!a||a==='ปุ่ม')e.setAttribute('aria-label',L[k])})})}go();document.addEventListener('DOMContentLoaded',go);addEventListener('load',go);
}() );
