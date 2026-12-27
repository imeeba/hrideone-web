/* Behaviour written for this page on the live site (public-training__the-round-table), with class names as in the block markup. */
( function () {
// The Round Table: fade-in and the picture slider of the live page (its enquiry form is the site's own form now).
const root = document.getElementById( 'rt' );
if ( ! root ) {
	return;
}
const part = ( name ) => root.querySelector( '[data-rt="' + name + '"]' );
const all = ( selector ) => Array.from( root.querySelectorAll( selector ) );
const still = matchMedia( '(prefers-reduced-motion: reduce)' ).matches;
if ( ! still && 'IntersectionObserver' in window ) {
	root.classList.add( 'anim' );
	const io = new IntersectionObserver( ( entries ) => {
		entries.filter( ( entry ) => entry.isIntersecting ).forEach( ( entry, i ) => {
			const el = entry.target;
			el.style.transitionDelay = Math.min( i * 0.1, 0.4 ) + 's';
			el.classList.add( 'in' );
			setTimeout( () => ( el.style.transitionDelay = '' ), 1600 );
			io.unobserve( el );
		} );
	}, { rootMargin: '0px 0px -8% 0px', threshold: 0 } );
	all( '.rv' ).forEach( ( el ) => io.observe( el ) );
} else {
	all( '.rv' ).forEach( ( el ) => el.classList.add( 'in' ) );
}

const track = part( 'track' );
const dotsBox = part( 'dots' );
if ( track && track.children.length ) {
	const base = Array.from( track.children );
	const n = base.length;
	for ( let copy = 0; copy < 2; copy++ ) {
		base.forEach( ( el ) => {
			const twin = el.cloneNode( true );
			twin.setAttribute( 'aria-hidden', 'true' );
			track.appendChild( twin );
		} );
	}
	const figs = Array.from( track.children );
	const dots = dotsBox ? Array.from( dotsBox.children ) : [];
	let pos = n;
	let timer = 0;
	let auto = 0;
	const draw = ( animated ) => {
		track.style.transition = animated ? 'transform .7s cubic-bezier(.4,0,.2,1)' : 'none';
		track.style.transform = 'translateX(calc(50% - (var(--sw) + 20px) * ' + pos + ' - var(--sw) / 2))';
		figs.forEach( ( fig, i ) => {
			const far = Math.abs( i - pos );
			fig.style.transition = animated ? '' : 'none';
			fig.style.transform = far ? 'scale(.84)' : 'scale(1)';
			fig.style.opacity = far === 0 ? '1' : far === 1 ? '.5' : '.28';
			fig.style.boxShadow = far ? 'none' : '0 30px 60px -30px rgba(15,34,54,.6)';
		} );
		dots.forEach( ( dot, i ) => {
			const on = i === ( ( pos % n ) + n ) % n;
			dot.style.width = on ? '22px' : '6px';
			dot.style.background = on ? '#5A3FD6' : '#C9D9DA';
		} );
	};
	const wrap = () => {
		if ( pos >= 2 * n ) {
			pos -= n;
			draw( false );
		} else if ( pos <= 0 ) {
			pos += n;
			draw( false );
		}
	};
	const go = ( step ) => {
		clearTimeout( timer );
		wrap();
		void track.offsetWidth;
		pos += step;
		draw( true );
		timer = setTimeout( wrap, 750 );
	};
	const run = () => {
		clearInterval( auto );
		if ( ! still ) {
			auto = setInterval( () => {
				if ( ! document.hidden ) {
					go( 1 );
				}
			}, 3500 );
		}
	};
	draw( false );
	run();
	const prev = part( 'prev' );
	const next = part( 'next' );
	if ( prev ) {
		prev.addEventListener( 'click', () => {
			go( -1 );
			run();
		} );
	}
	if ( next ) {
		next.addEventListener( 'click', () => {
			go( 1 );
			run();
		} );
	}
}
}() );
( function () {
var L={"al-54176a": "รูปถัดไป", "al-839094": "รูปก่อนหน้า"};function go(){Object.keys(L).forEach(function(k){document.querySelectorAll('.'+k).forEach(function(e){var a=e.getAttribute('aria-label');if(!a||a==='ปุ่ม')e.setAttribute('aria-label',L[k])})})}go();document.addEventListener('DOMContentLoaded',go);addEventListener('load',go);
}() );
