/**
 * What moves and answers on TEN X. window.dk (dark.js) holds the shared helpers.
 */
( () => {
	const { all, still, seen, press, choose, stage } = window.dk;
	const one = ( selector, root = document ) => root.querySelector( selector );
	const ACCENT = '#F8BB19';
	// The same number for the same seed, so every visit draws the same picture.
	const chance = ( seed ) => ( ( ( Math.sin( seed * 127.1 ) * 43758.5453 ) % 1 ) + 1 ) % 1;

	/* ---- Menu on small screens ---- */
	const toggle = one( '.dk-toggle' );
	const menu = one( '.dk-menu' );
	if ( toggle && menu ) {
		const open = ( state ) => {
			toggle.setAttribute( 'aria-expanded', state );
			menu.classList.toggle( 'is-open', state );
		};
		toggle.addEventListener( 'click', () => open( ! menu.classList.contains( 'is-open' ) ) );
		addEventListener( 'keydown', ( event ) => {
			if ( event.key === 'Escape' && menu.classList.contains( 'is-open' ) ) {
				open( false );
				toggle.focus();
			}
		} );
	}

	/* ---- Numbers count up when they come into view ---- */
	all( '.tx-numbers .tx-number' ).forEach( ( block ) => {
		const [ , digits, rest ] = block.textContent.trim().match( /^(\d*)(.*)$/ );
		if ( ! digits || still ) {
			return;
		}
		seen.observe( block );
		block.addEventListener( 'dk-seen', () => {
			const start = performance.now();
			const step = ( now ) => {
				const part = Math.max( 0, Math.min( 1, ( now - start ) / 1300 ) );
				block.textContent = Math.round( digits * ( 1 - ( 1 - part ) ** 3 ) ) + ( part === 1 ? rest : '' );
				if ( part < 1 ) {
					requestAnimationFrame( step );
				}
			};
			step( start );
		} );
	} );

	/* ---- Four pillars ---- */
	const arcs = all( '.tx-ring path' );
	if ( arcs.length ) {
		const names = [ 'กลยุทธ์', 'เทคโนโลยี', 'คนและผู้นำ', 'วัฒนธรรม' ];
		const pick = choose( all( '.tx-pillars .dk-option' ), ( place ) => {
			arcs.forEach( ( arc, i ) => arc.classList.toggle( 'is-on', i === place ) );
			one( '.tx-ring .t1' ).textContent = place + 1;
			one( '.tx-ring .t2' ).textContent = names[ place ];
		} );
		arcs.forEach( ( arc, i ) => arc.addEventListener( 'click', () => pick( i ) ) );
	}

	/* ---- Committee or advisors ---- */
	const teams = all( '.tx-committee .tx-people' );
	const tabs = all( '.tx-committee .dk-switch button' );
	const team = ( place ) => {
		tabs.forEach( ( tab, i ) => tab.setAttribute( 'aria-pressed', i === place ) );
		teams.forEach( ( people, i ) => people.classList.toggle( 'is-off', i !== place ) );
	};
	tabs.forEach( ( tab, i ) => tab.addEventListener( 'click', () => team( i ) ) );
	if ( tabs.length ) {
		team( 0 );
	}

	/* ---- Company visits ---- */
	const map = one( '.tx-map' );
	if ( map ) {
		const visits = all( '.tx-visit .dk-option' );
		choose( visits, ( place, visit ) => {
			const abroad = one( 'p', visit ).textContent.includes( 'เวียดนาม' );
			one( '.th', map ).classList.toggle( 'is-on', ! abroad );
			one( '.vn', map ).classList.toggle( 'is-on', abroad );
			all( '.ar, .ds', map ).forEach( ( line ) => ( line.style.opacity = abroad ? 1 : 0 ) );
		}, Math.min( 3, visits.length - 1 ), 'aria-pressed' );
	}

	/* ---- Strip of photos ---- */
	const strip = one( '.tx-strip' );
	if ( strip ) {
		strip.tabIndex = 0;
		strip.setAttribute( 'role', 'region' );
		strip.setAttribute( 'aria-label', 'ภาพกิจกรรม TEN X' );
		const move = ( way ) => strip.scrollBy( { left: way * ( strip.firstElementChild.offsetWidth + 18 ), behavior: still ? 'auto' : 'smooth' } );
		all( '.dk-arrows button' ).forEach( ( arrow, i ) => arrow.addEventListener( 'click', () => move( i ? 1 : -1 ) ) );
		strip.addEventListener( 'keydown', ( event ) => {
			const way = { ArrowRight: 1, ArrowLeft: -1 }[ event.key ];
			if ( way && event.target === strip ) {
				event.preventDefault();
				move( way );
			}
		} );
	}

	/* ---- Early bird: the days left are counted from the date in the text; the line goes when the date has passed ---- */
	const months = [ 'มกราคม', 'กุมภาพันธ์', 'มีนาคม', 'เมษายน', 'พฤษภาคม', 'มิถุนายน', 'กรกฎาคม', 'สิงหาคม', 'กันยายน', 'ตุลาคม', 'พฤศจิกายน', 'ธันวาคม' ];
	all( '.tx-perks li' ).forEach( ( line ) => {
		const [ , day, month, year ] = line.textContent.match( /Early Bird.*?(\d+)\s+(\S+)\s+(25\d\d)/ ) || [];
		if ( ! months.includes( month ) ) {
			return;
		}
		const pad = ( number ) => String( number ).padStart( 2, '0' );
		const last = new Date( `${ year - 543 }-${ pad( months.indexOf( month ) + 1 ) }-${ pad( day ) }T23:59:00+07:00` );
		const left = Math.ceil( ( last - new Date() ) / 864e5 );
		if ( left < 1 ) {
			line.remove();
		} else {
			line.classList.add( 'is-early' );
			line.append( ` เหลืออีก ${ left } วัน` );
		}
	} );

	/* ---- The network: people drift apart, then gather into an X ---- */
	const network = one( 'canvas[data-scene=network]' );
	if ( network ) {
		const people = Array.from( { length: 150 }, ( _, i ) => {
			const side = i % 2 ? 1 : -1;
			const along = chance( i + 1 ) * 2 - 1;
			return {
				x: side * along * 0.72 + ( chance( i + 300 ) - 0.5 ) * 0.42,
				y: along * 0.95,
				farX: ( chance( i + 600 ) - 0.5 ) * 2.3,
				farY: ( chance( i + 900 ) - 0.5 ) * 2.2,
				phase: chance( i + 50 ) * 6.3,
				size: 1.6 + chance( i + 77 ) * 2.6,
			};
		} );
		let together = still ? 1 : 0;
		let goal = 1;
		network.addEventListener( 'click', () => {
			goal = 0;
			setTimeout( () => ( goal = 1 ), 1300 );
		} );
		stage( network, ( pen, width, height, time ) => {
			together += ( goal - together ) * 0.028;
			pen.clearRect( 0, 0, width, height );
			const scale = Math.min( width, height ) * 0.46;
			const reach = scale * 0.23;
			const dots = people.map( ( who ) => [
				width / 2 + ( who.farX + ( who.x - who.farX ) * together + Math.sin( time * 0.7 + who.phase ) * 0.025 ) * scale,
				height / 2 + ( who.farY + ( who.y - who.farY ) * together + Math.cos( time * 0.6 + who.phase ) * 0.025 ) * scale,
			] );
			pen.lineWidth = 1;
			dots.forEach( ( a, i ) => {
				for ( let j = i + 1; j < dots.length; j++ ) {
					const far = Math.hypot( a[ 0 ] - dots[ j ][ 0 ], a[ 1 ] - dots[ j ][ 1 ] );
					if ( far < reach ) {
						pen.strokeStyle = `rgba(248,187,25,${ ( 1 - far / reach ) * 0.5 })`;
						pen.beginPath();
						pen.moveTo( ...a );
						pen.lineTo( ...dots[ j ] );
						pen.stroke();
					}
				}
			} );
			dots.forEach( ( dot, i ) => {
				pen.fillStyle = i % 6 ? ACCENT : '#fff';
				pen.beginPath();
				pen.arc( ...dot, people[ i ].size, 0, 7 );
				pen.fill();
			} );
		} );
	}

	/* ---- The number in "381 คน" or "63 กิจกรรม" follows the list on the page ---- */
	const total = ( number ) => {
		const walker = document.createTreeWalker( one( '.tx-total .dk-sub' ), NodeFilter.SHOW_TEXT );
		for ( let node = walker.nextNode(); node; node = walker.nextNode() ) {
			if ( /\d+/.test( node.nodeValue ) ) {
				node.nodeValue = node.nodeValue.replace( /\d+/, number );
				return;
			}
		}
	};

	/* ---- Alumni ---- */
	const classes = all( '.tx-class' );
	if ( classes.length ) {
		const FIRST = 24;
		const name = ( i ) => one( 'h2', classes[ i ] ).textContent.trim();
		const people = classes.map( ( group ) => all( 'figure.wp-block-image', group ) );
		const plain = ( text ) => text.replace( /\s+/g, '' ).toLowerCase();
		const text = people.map( ( group ) => group.map( ( person ) => plain( person.textContent ) ) );
		const buttons = all( '.tx-filter .dk-switch button' );
		const input = one( '.tx-find input' );
		const none = one( '.tx-none' );
		let chosen = 0;
		total( people.flat().length );
		const more = classes.map( ( group, i ) => {
			if ( people[ i ].length <= FIRST ) {
				return null;
			}
			const button = document.createElement( 'button' );
			button.type = 'button';
			button.className = 'tx-all';
			button.textContent = `ดูทั้งหมด ${ people[ i ].length } คน`;
			button.addEventListener( 'click', () => {
				group.classList.remove( 'is-cut' );
				button.remove();
				more[ i ] = null;
			} );
			group.append( button );
			return button;
		} );
		const show = ( place ) => {
			chosen = place;
			none.classList.remove( 'is-on' );
			buttons.forEach( ( button, i ) => button.setAttribute( 'aria-pressed', i === place ) );
			classes.forEach( ( group, i ) => {
				group.classList.toggle( 'is-off', i !== place );
				group.classList.toggle( 'is-cut', !! more[ i ] );
				if ( more[ i ] ) {
					more[ i ].hidden = false;
				}
				people[ i ].forEach( ( person ) => person.classList.remove( 'is-off' ) );
			} );
		};
		buttons.forEach( ( button, i ) => {
			const size = document.createElement( 'small' );
			size.textContent = `${ people[ i ].length } คน`;
			button.append( size );
			button.addEventListener( 'click', () => {
				input.value = '';
				show( i );
			} );
		} );
		input.form.addEventListener( 'submit', ( event ) => event.preventDefault() );
		input.addEventListener( 'input', () => {
			const wanted = plain( input.value );
			if ( ! wanted ) {
				show( chosen );
				return;
			}
			let found = 0;
			buttons.forEach( ( button ) => button.setAttribute( 'aria-pressed', false ) );
			classes.forEach( ( group, i ) => {
				const hits = people[ i ].filter( ( person, j ) => {
					const hit = text[ i ][ j ].includes( wanted );
					person.classList.toggle( 'is-off', ! hit );
					return hit;
				} ).length;
				found += hits;
				group.classList.remove( 'is-cut' );
				group.classList.toggle( 'is-off', ! hits );
				if ( more[ i ] ) {
					more[ i ].hidden = true;
				}
			} );
			none.classList.toggle( 'is-on', ! found );
		} );
		show( 0 );

		// One dot is one person, one arm of the X is one class.
		const canvas = one( 'canvas[data-scene=alumni]' );
		const arms = [ [ -1, -1 ], [ 1, -1 ], [ -1, 1 ], [ 1, 1 ] ];
		const dots = [];
		people.forEach( ( group, k ) => group.forEach( ( _, j ) => {
			const [ x, y ] = arms[ k % 4 ];
			const seed = dots.length + 1;
			const along = 0.1 + 0.9 * ( ( j + chance( seed ) ) / group.length );
			dots.push( {
				k,
				x: x * along * 0.8 + ( chance( seed + 400 ) - 0.5 ) * 0.42,
				y: y * along * 0.92,
				farX: ( chance( seed + 800 ) - 0.5 ) * 2.4,
				farY: ( chance( seed + 1200 ) - 0.5 ) * 2.2,
				phase: chance( seed + 50 ) * 6.3,
				size: 1.5 + chance( seed + 77 ) * 2.2,
			} );
		} ) );
		if ( canvas ) {
			canvas.addEventListener( 'click', ( event ) => {
				const box = canvas.getBoundingClientRect();
				const place = ( event.clientY - box.top > box.height / 2 ? 2 : 0 ) + ( event.clientX - box.left > box.width / 2 ? 1 : 0 );
				if ( buttons[ place ] ) {
					buttons[ place ].click();
					if ( still ) {
						dispatchEvent( new Event( 'resize' ) );
					}
				}
			} );
		}
		let start = 0;
		stage( canvas, ( pen, width, height, time ) => {
			start = start || performance.now();
			const together = still ? 1 : 1 - Math.exp( ( start - performance.now() ) / 650 );
			const wide = Math.min( width * 0.56, height * 0.62 );
			const high = height * 0.46;
			const reach = ( high * 0.15 ) ** 2;
			const at = dots.map( ( dot ) => [
				width / 2 + ( dot.farX + ( dot.x - dot.farX ) * together + Math.sin( time * 0.7 + dot.phase ) * 0.02 ) * wide,
				height / 2 + ( dot.farY + ( dot.y - dot.farY ) * together + Math.cos( time * 0.6 + dot.phase ) * 0.02 ) * high,
			] );
			pen.clearRect( 0, 0, width, height );
			pen.lineWidth = 1;
			pen.strokeStyle = '#F8BB1966';
			pen.beginPath();
			at.forEach( ( a, i ) => {
				if ( dots[ i ].k !== chosen ) {
					return;
				}
				for ( let j = i + 1; j < at.length && dots[ j ].k === chosen; j++ ) {
					if ( ( a[ 0 ] - at[ j ][ 0 ] ) ** 2 + ( a[ 1 ] - at[ j ][ 1 ] ) ** 2 < reach ) {
						pen.moveTo( ...a );
						pen.lineTo( ...at[ j ] );
					}
				}
			} );
			pen.stroke();
			at.forEach( ( dot, i ) => {
				pen.fillStyle = dots[ i ].k === chosen ? ACCENT : '#85858c';
				pen.beginPath();
				pen.arc( ...dot, dots[ i ].size, 0, 7 );
				pen.fill();
			} );
			pen.font = '600 16px "IBM Plex Sans Thai",sans-serif';
			classes.slice( 0, 4 ).forEach( ( _, k ) => {
				pen.textAlign = arms[ k ][ 0 ] < 0 ? 'left' : 'right';
				pen.fillStyle = k === chosen ? ACCENT : '#EDEDEF';
				pen.fillText( name( k ), arms[ k ][ 0 ] < 0 ? 0 : width, height / 2 + arms[ k ][ 1 ] * high * 0.16 );
			} );
		} );
	}

	/* ---- Gallery: by kind and by year ---- */
	const cards = all( '.tx-activities .wp-block-post-template>li' );
	const years = all( '.dk-years button' );
	if ( cards.length && years.length ) {
		const slugs = [ '', 'visit', 'lecture', 'activity' ];
		const kinds = all( '.tx-kinds button' );
		const heading = one( '.tx-activities>.dk-h2' );
		const year = ( card ) => ( one( 'time', card ).textContent.match( /\d{4}/ ) || [ '' ] )[ 0 ];
		let when = years[ 0 ].dataset.year;
		let kind = 0;
		const show = () => {
			years.forEach( ( button ) => button.setAttribute( 'aria-pressed', button.dataset.year === when ) );
			kinds.forEach( ( button, i ) => button.setAttribute( 'aria-pressed', i === kind ) );
			cards.forEach( ( card ) => card.classList.toggle( 'is-off', ( !! when && year( card ) !== when ) || ( !! kind && ! card.classList.contains( `gallery_type-${ slugs[ kind ] }` ) ) ) );
			all( '.dk-years i' ).forEach( ( dot ) => dot.classList.toggle( 'is-dim', !! kind && dot.dataset.kind !== slugs[ kind ] ) );
			heading.textContent = ( kind ? kinds[ kind ].textContent : 'กิจกรรม' ) + ( when ? `ปี ${ when }` : 'ทุกปี' );
		};
		years.forEach( ( button ) => button.addEventListener( 'click', () => {
			when = button.dataset.year;
			show();
		} ) );
		kinds.forEach( ( button, i ) => button.addEventListener( 'click', () => {
			kind = i;
			show();
		} ) );
		total( cards.length );
		show();
	}
} )();
