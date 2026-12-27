/* Behaviour written for this page on the live site (public-training__lean-transformation-in-7-weeks), with class names as in the block markup. */
( function () {
// Lean Transformation in 7 Weeks: the live page drew itself with a script of its own. Here the blocks
// hold the content and this adds only the movement: fade-in, industry tabs, the two sliders, the seat counter.
const root = document.getElementById( 'lean' );
if ( ! root ) {
	return;
}
const all = ( selector, scope ) => Array.from( ( scope || root ).querySelectorAll( selector ) );
const still = matchMedia( '(prefers-reduced-motion: reduce)' ).matches;

// Fade in on scroll.
if ( still || ! ( 'IntersectionObserver' in window ) ) {
	all( '.rv' ).forEach( ( el ) => el.classList.add( 'in' ) );
} else {
	const io = new IntersectionObserver( ( entries ) => entries.forEach( ( entry ) => {
		if ( entry.isIntersecting ) {
			entry.target.classList.add( 'in' );
			io.unobserve( entry.target );
		}
	} ), { rootMargin: '0px 0px -8% 0px' } );
	all( '.rv' ).forEach( ( el ) => io.observe( el ) );
}

// The course menu sticks under the site header when that one is sticky.
const header = document.querySelector( 'header.wp-block-template-part' );
const fixTop = () => {
	let top = 0;
	if ( header ) {
		const style = getComputedStyle( header );
		if ( style.position === 'sticky' || style.position === 'fixed' ) {
			top = ( parseFloat( style.top ) || 0 ) + header.offsetHeight;
		}
	}
	root.style.setProperty( '--lnTop', top + 'px' );
};
fixTop();
addEventListener( 'resize', fixTop );
// The header gets lower once the page is scrolled: follow its height.
if ( header && 'ResizeObserver' in window ) {
	new ResizeObserver( fixTop ).observe( header );
}

// Industry tabs: one panel per industry.
const tabs = all( '[data-lean="tab"]' );
const panels = all( '.lean-pn' );
if ( tabs.length > 1 && panels.length === tabs.length ) {
	const on = tabs[ 0 ].className;
	const off = tabs[ 1 ].className;
	tabs.forEach( ( tab, i ) => tab.addEventListener( 'click', () => {
		tabs.forEach( ( other, k ) => {
			other.className = k === i ? on : off;
			other.setAttribute( 'aria-pressed', k === i ? 'true' : 'false' );
		} );
		panels.forEach( ( panel, k ) => panel.classList.toggle( 'hri-off', k !== i ) );
	} ) );
}

// Sliders: the middle slide is the big one; the list is repeated so it never ends.
const slider = ( track, prev, next, look, onChange ) => {
	if ( ! track || ! track.children.length ) {
		return;
	}
	const base = Array.from( track.children );
	const n = base.length;
	for ( let copy = 0; copy < 2; copy++ ) {
		base.forEach( ( el ) => {
			const twin = el.cloneNode( true );
			twin.setAttribute( 'aria-hidden', 'true' );
			all( 'a', twin ).forEach( ( a ) => ( a.tabIndex = -1 ) );
			track.appendChild( twin );
		} );
	}
	const items = Array.from( track.children );
	let pos = n;
	let timer = 0;
	const draw = ( animated ) => {
		track.style.transition = animated && ! still ? 'transform .7s cubic-bezier(.4,0,.2,1)' : 'none';
		track.style.transform = 'translateX(calc(50% - (var(--sw) + 20px) * ' + pos + ' - var(--sw) / 2))';
		items.forEach( ( el, i ) => {
			const far = Math.abs( i - pos );
			el.style.transition = animated && ! still ? 'transform .7s cubic-bezier(.4,0,.2,1), opacity .7s' : 'none';
			el.style.transform = far ? 'scale(' + look.small + ')' : 'scale(1)';
			el.style.opacity = far === 0 ? '1' : far === 1 ? look.near : look.far;
			el.classList.toggle( 'on', far === 0 );
		} );
		if ( onChange ) {
			onChange( items[ pos ] );
		}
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
	draw( false );
	if ( prev ) {
		prev.addEventListener( 'click', () => go( -1 ) );
	}
	if ( next ) {
		next.addEventListener( 'click', () => go( 1 ) );
	}
	items.forEach( ( el, i ) => el.addEventListener( 'click', ( event ) => {
		if ( i !== pos ) {
			event.preventDefault();
			go( i - pos );
		}
	} ) );
};
const one = ( selector ) => root.querySelector( selector );
const clipName = one( '.lean-cname' );
slider( one( '.ctrack > *' ), one( '[data-lean="cprev"]' ), one( '[data-lean="cnext"]' ), { small: 0.82, near: '0.45', far: '0.22' }, ( slide ) => {
	const picture = slide.querySelector( 'img' );
	if ( clipName && picture && picture.alt ) {
		clipName.textContent = picture.alt;
	}
} );
slider( one( '.gtrack > *' ), one( '[data-lean="gprev"]' ), one( '[data-lean="gnext"]' ), { small: 0.84, near: '0.5', far: '0.28' } );

// Seat counter: the price for 2 people is on the page, each further person adds the amount named there.
const seatsEl = one( '.lean-seats' );
const totalEl = one( '.lean-total' );
const avgEl = one( '.lean-avg' );
if ( seatsEl && totalEl ) {
	const number = ( text ) => parseInt( String( text ).replace( /[^\d]/g, '' ), 10 ) || 0;
	const base = number( totalEl.textContent );
	const card = totalEl.closest( '.rv' ) || root;
	const extra = number( ( /ท่านละ\s*([\d,]+)\s*บาท\s*$/.exec( card.textContent.replace( /\s+/g, ' ' ).split( 'ส่งผู้เรียน' )[ 0 ].trim() ) || [] )[ 1 ] ) || 30000;
	let seats = 2;
	const update = () => {
		const total = base + ( seats - 2 ) * extra;
		seatsEl.textContent = seats;
		totalEl.textContent = total.toLocaleString( 'en-US' );
		if ( avgEl ) {
			avgEl.textContent = 'เฉลี่ยท่านละ ' + Math.round( total / seats ).toLocaleString( 'en-US' ) + ' บาท';
		}
	};
	const less = one( '[data-lean="less"]' );
	const more = one( '[data-lean="more"]' );
	if ( less ) {
		less.addEventListener( 'click', () => {
			seats = Math.max( 2, seats - 1 );
			update();
		} );
	}
	if ( more ) {
		more.addEventListener( 'click', () => {
			seats = Math.min( 10, seats + 1 );
			update();
		} );
	}
}
}() );
( function () {
var L={"al-2be542": "เลื่อนไปคลิปจาก บุญรอดบริวเวอรี่", "al-54176a": "รูปถัดไป", "al-6a870c": "ลดจำนวนผู้เรียน", "al-77278b": "เพิ่มจำนวนผู้เรียน", "al-839094": "รูปก่อนหน้า", "al-a5e253": "คลิปก่อนหน้า", "al-c28f21": "เลื่อนไปคลิปจาก SST Auto Parts", "al-e083f6": "คลิปถัดไป", "al-edf2d2": "เลือกธุรกิจของคุณ", "al-fb18ea": "เลื่อนไปคลิปจาก แคปปิตัล เทรดดิ้ง"};function go(){Object.keys(L).forEach(function(k){document.querySelectorAll('.'+k).forEach(function(e){var a=e.getAttribute('aria-label');if(!a||a==='ปุ่ม')e.setAttribute('aria-label',L[k])})})}go();document.addEventListener('DOMContentLoaded',go);addEventListener('load',go);
}() );
