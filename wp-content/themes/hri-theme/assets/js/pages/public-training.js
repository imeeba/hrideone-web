/* Behaviour written for this page on the live site (public-training), with class names as in the block markup. */
( function () {
(function(){function fit(){var h=document.querySelector('body:has(.hri-style) header.wp-block-template-part');if(!h)return;var n=h.querySelector('nav.el-nav-menu--dropdown');if(!n)return;n.style.removeProperty('margin-top');var d=n.getBoundingClientRect().top-h.getBoundingClientRect().bottom;var m=parseFloat(getComputedStyle(n).marginTop)||0;n.style.setProperty('margin-top',(m-d)+'px','important');}document.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('.el-menu-toggle'))setTimeout(fit,30)});window.addEventListener('resize',fit);})();
}() );
( function () {
// Public Training: everything about dates comes from the schedule block (which reads the course pages):
// the next class in the hero and on each course row, the numbers in the hero, the filter chips.
const root = document.getElementById( 'hdpt' );
if ( ! root ) {
	return;
}
const make = ( tag, className, text ) => {
	const node = document.createElement( tag );
	if ( className ) {
		node.className = className;
	}
	if ( text ) {
		node.textContent = text;
	}
	return node;
};
const path = ( url ) => {
	try {
		return new URL( url, location.href ).pathname.replace( /\/+$/, '' );
	} catch ( error ) {
		return '';
	}
};

// Fade in on scroll.
root.classList.add( 'js' );
const shown = ( el ) => el.classList.add( 'on' );
if ( 'IntersectionObserver' in window && ! matchMedia( '(prefers-reduced-motion: reduce)' ).matches ) {
	const io = new IntersectionObserver( ( entries ) => entries.forEach( ( entry ) => {
		if ( entry.isIntersecting ) {
			shown( entry.target );
			io.unobserve( entry.target );
		}
	} ), { rootMargin: '0px 0px -6% 0px' } );
	root.querySelectorAll( '.rv' ).forEach( ( el ) => io.observe( el ) );
} else {
	root.querySelectorAll( '.rv' ).forEach( shown );
}

const table = root.querySelector( '.hri-sched[data-courses]' );
let courses = [];
try {
	courses = table ? JSON.parse( table.dataset.courses ) : [];
} catch ( error ) {
	courses = [];
}
const grid = document.getElementById( 'hdGrid' );
const rows = Array.from( root.querySelectorAll( '.rw' ) );
const titleOf = ( row ) => ( row.querySelector( 'h3' ) || row ).textContent.trim();
const linkOf = ( row ) => ( row.querySelector( 'a[href]' ) || {} ).href || '';
const courseOf = ( row ) => courses.find( ( course ) => course.title === titleOf( row ) ) || courses.find( ( course ) => course.link && path( course.link ).length > 1 && path( course.link ) === path( linkOf( row ) ) && new URL( course.link, location.href ).host === new URL( linkOf( row ), location.href ).host );
const daysTo = ( day ) => Math.ceil( ( new Date( day + 'T00:00:00' ) - new Date() ) / 86400000 );

// Course rows: the next class and the classes after it; the course that starts first goes on top.
const found = rows.map( ( row ) => ( { row, course: courseOf( row ) } ) );
found.forEach( ( { row, course } ) => {
	const box = row.querySelector( '.nxw' );
	if ( ! box || ! course || ! course.runs.length ) {
		return;
	}
	const next = course.runs[ 0 ];
	const info = make( 'div', 'nx' );
	const label = make( 'small', '', 'Upcoming' + ( next.batch ? ' · Class ' + next.batch : '' ) );
	const left = next.first ? daysTo( next.first ) : -1;
	if ( next.full ) {
		label.appendChild( make( 'i', '', 'เต็มแล้ว' ) );
	} else if ( left > 0 && left <= 30 ) {
		label.appendChild( make( 'i', '', 'อีก ' + left + ' วัน' ) );
	}
	info.appendChild( label );
	info.appendChild( make( 'b', '', next.dates ) );
	if ( next.note ) {
		info.appendChild( make( 'span', '', next.note ) );
	}
	const list = make( 'div', 'bc' );
	course.runs.forEach( ( run, i ) => list.appendChild( make( 'span', i ? '' : 'cur', ( run.batch ? 'รุ่น ' + run.batch + ' · ' : '' ) + run.short ) ) );
	box.replaceChildren( info, list );
} );
if ( grid && rows.length ) {
	const order = ( item ) => ( item.course && item.course.runs.length && item.course.runs[ 0 ].first ) || '9999';
	const holder = rows[ 0 ].parentNode;
	found.slice().sort( ( a, b ) => ( order( a ) < order( b ) ? -1 : order( a ) > order( b ) ? 1 : 0 ) ).forEach( ( item ) => holder.appendChild( item.row ) );
}

// Hero: the very next class and the numbers.
const first = courses.filter( ( course ) => course.runs.length && course.runs[ 0 ].first ).sort( ( a, b ) => ( a.runs[ 0 ].first < b.runs[ 0 ].first ? -1 : 1 ) )[ 0 ];
const pill = document.getElementById( 'hdNp' );
if ( pill && first ) {
	const run = first.runs[ 0 ];
	const link = make( 'a', pill.className );
	link.id = 'hdNp';
	link.href = '#hdCourses';
	link.appendChild( make( 'small', '', 'Next Class' ) );
	const text = make( 'span' );
	text.appendChild( make( 'strong', '', first.title + ( run.batch ? ' · Class ' + run.batch : '' ) ) );
	text.appendChild( make( 'em', '', run.dates ) );
	link.appendChild( text );
	const left = daysTo( run.first );
	if ( left > 0 ) {
		const count = make( 'span', 'cd' );
		count.appendChild( make( 'b', '', String( left ) ) );
		count.appendChild( make( 'span', '', 'days to go' ) );
		link.appendChild( count );
	}
	pill.replaceWith( link );
}
const put = ( id, value ) => {
	const el = document.getElementById( id );
	if ( el ) {
		el.textContent = value;
	}
};
put( 'hdCount', String( rows.length ) );
put( 'hdRuns', String( courses.reduce( ( sum, course ) => sum + course.runs.length, 0 ) ) );

// Filter chips, made from the group named on each row.
const chips = document.getElementById( 'hdChips' );
const groupOf = ( row ) => ( ( row.querySelector( '.tag' ) || {} ).textContent || '' ).trim();
const groups = Array.from( new Set( rows.map( groupOf ).filter( Boolean ) ) );
put( 'hdCats', String( groups.length ) );
if ( chips && groups.length > 1 ) {
	const buttons = [ 'All', ...groups ].map( ( name, i ) => {
		const button = make( 'button', '', name );
		button.type = 'button';
		button.setAttribute( 'aria-pressed', i ? 'false' : 'true' );
		button.addEventListener( 'click', () => {
			buttons.forEach( ( other ) => other.setAttribute( 'aria-pressed', other === button ? 'true' : 'false' ) );
			rows.forEach( ( row ) => {
				row.style.display = ! i || groupOf( row ) === name ? '' : 'none';
				shown( row );
			} );
		} );
		return button;
	} );
	chips.replaceChildren( ...buttons );
}
}() );
( function () {
var L={"al-18d28d": "กรองตามกลุ่มหลักสูตร"};function go(){Object.keys(L).forEach(function(k){document.querySelectorAll('.'+k).forEach(function(e){var a=e.getAttribute('aria-label');if(!a||a==='ปุ่ม')e.setAttribute('aria-label',L[k])})})}go();document.addEventListener('DOMContentLoaded',go);addEventListener('load',go);
}() );
