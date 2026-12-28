/**
 * Public Training (component "pub" of the light pages): what the class dates make of the page.
 *
 * The dates come from the schedule block (every class of every course, as entered on the course pages). From them:
 * - the opening shows the very next class with its days to go, and the three figures
 * - every course row shows its next class and its other classes; the course that starts first goes on top
 * - a filter by kind of course is built from the kinds named on the rows
 * - the year chart is drawn where the schedule block printed its table
 *
 * What is past is worked out here, in the visitor's browser, so a cached page is right every day. Without this
 * script the page shows the courses in their written order and the table of coming classes.
 */
( () => {
	const section = document.querySelector( '.lt-pubcourses' );
	const page = document.querySelector( 'main.lt' );
	if ( ! section || ! page ) {
		return;
	}
	const holder = page.querySelector( '.hri-sched[data-courses]' );
	let data = [];
	try {
		data = JSON.parse( holder.dataset.courses );
	} catch ( error ) {
		data = [];
	}

	const SHORT = [ '', 'ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.' ];
	const LONG = [ '', 'มกราคม', 'กุมภาพันธ์', 'มีนาคม', 'เมษายน', 'พฤษภาคม', 'มิถุนายน', 'กรกฎาคม', 'สิงหาคม', 'กันยายน', 'ตุลาคม', 'พฤศจิกายน', 'ธันวาคม' ];
	const esc = ( text ) => String( text ).replace( /[&<>"']/g, ( sign ) => ( { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' } )[ sign ] );
	const make = ( tag, cls, html ) => {
		const el = document.createElement( tag );
		if ( cls ) {
			el.className = cls;
		}
		if ( html !== undefined ) {
			el.innerHTML = html;
		}
		return el;
	};
	const date = ( day ) => new Date( Number( day.slice( 0, 4 ) ), Number( day.slice( 5, 7 ) ) - 1, Number( day.slice( 8, 10 ) ) );
	const today = new Date();
	today.setHours( 0, 0, 0, 0 );
	const daysTo = ( day ) => Math.round( ( date( day ) - today ) / 864e5 );
	const still = matchMedia( '(prefers-reduced-motion: reduce)' ).matches;

	/* ---------- The classes of the year shown ---------- */
	// A class starts on its first day; one whose days are not fixed yet counts from the first of its month.
	const first = ( run ) => ( run.month ? run.month + '-01' : run.days[ 0 ] );
	const last = ( run ) => ( run.month ? run.month + '-28' : [ ...run.days, ...run.more.flatMap( ( item ) => item.days ) ].sort().pop() );
	const starts = data.flatMap( ( course ) => course.runs.filter( ( run ) => run.month || run.days.length ).map( ( run ) => Number( first( run ).slice( 0, 4 ) ) ) );
	// This year while it has classes, else the next year that has some.
	const thisYear = today.getFullYear();
	const year = starts.includes( thisYear ) ? thisYear : starts.filter( ( y ) => y > thisYear ).sort()[ 0 ] || Math.max( thisYear, ...starts );
	const era = year + 543;

	const path = ( href ) => {
		try {
			const url = new URL( href, location.href );
			return url.host + url.pathname.replace( /\/$/, '' );
		} catch ( error ) {
			return '';
		}
	};
	const courses = Array.from( section.querySelectorAll( '.lt-pubrow' ) ).map( ( row, index ) => {
		const heading = row.querySelector( 'h3' );
		const link = row.querySelector( '.wp-block-button__link' );
		const title = heading ? heading.textContent.trim() : '';
		const found = data.find( ( course ) => course.title.trim().toLowerCase() === title.toLowerCase() ) || ( link && data.find( ( course ) => course.link && path( course.link ) === path( link.href ) ) );
		if ( ! row.id ) {
			row.id = 'course-' + ( index + 1 );
		}
		const kind = row.querySelector( '.lt-pubrow__kind' );
		return {
			row,
			heading,
			title,
			kind: kind ? kind.textContent.trim() : '',
			tone: row.style.getPropertyValue( '--tone' ) || '#0b6e73',
			runs: ( found ? found.runs : [] )
				.filter( ( run ) => ( run.month || run.days.length ) && Number( first( run ).slice( 0, 4 ) ) === year )
				.sort( ( a, b ) => ( parseInt( a.batch, 10 ) || 0 ) - ( parseInt( b.batch, 10 ) || 0 ) ),
		};
	} );

	/* ---------- Dates in words ---------- */
	// "5, 12–13 ก.พ. · 5 มี.ค. 2570": the days of a month together, days that follow each other as a span.
	const words = ( days ) => {
		const months = [];
		days.forEach( ( day ) => {
			const month = Number( day.slice( 5, 7 ) );
			let group = months[ months.length - 1 ];
			if ( ! group || group.month !== month ) {
				group = { month, days: [] };
				months.push( group );
			}
			group.days.push( Number( day.slice( 8, 10 ) ) );
		} );
		return (
			months
				.map( ( group ) => {
					const spans = [];
					group.days.forEach( ( day ) => {
						const span = spans[ spans.length - 1 ];
						if ( span && day === span[ 1 ] + 1 ) {
							span[ 1 ] = day;
						} else {
							spans.push( [ day, day ] );
						}
					} );
					return `<span>${ spans.map( ( [ a, b ] ) => ( a === b ? a : a + '–' + b ) ).join( ', ' ) } ${ SHORT[ group.month ] }</span>`;
				} )
				.join( ' · ' ) +
			' ' +
			era
		);
	};
	const when = ( run ) => {
		if ( run.month ) {
			return `${ LONG[ Number( run.month.slice( 5, 7 ) ) ] } ${ era } · รอยืนยันวัน`;
		}
		if ( run.label ) {
			return esc( run.label );
		}
		if ( run.span ) {
			return `${ words( [ run.days[ 0 ] ] ) } – ${ words( [ run.days[ run.days.length - 1 ] ] ) }`.replace( ' ' + era + ' –', ' –' );
		}
		return words( run.days );
	};
	const brief = ( run ) => ( run.month ? `${ SHORT[ Number( run.month.slice( 5, 7 ) ) ] } TBC` : `${ Number( run.days[ 0 ].slice( 8, 10 ) ) } ${ SHORT[ Number( run.days[ 0 ].slice( 5, 7 ) ) ] }` );
	// The class to show for a course: the next to start, else the one going on now.
	const pick = ( course ) => course.runs.find( ( run ) => date( first( run ) ) >= today ) || course.runs.find( ( run ) => date( first( run ) ) < today && date( last( run ) ) >= today ) || null;
	const soon = ( run ) => {
		if ( run.month ) {
			return '';
		}
		const left = daysTo( first( run ) );
		if ( run.full ) {
			return 'เต็มแล้ว';
		}
		return 0 === left ? 'เริ่มวันนี้' : left > 0 && left <= 30 ? `อีก ${ left } วัน` : '';
	};

	/* ---------- What rises into view ---------- */
	const seen = new IntersectionObserver(
		( entries ) =>
			entries.forEach( ( entry ) => {
				if ( entry.isIntersecting ) {
					entry.target.classList.add( 'is-in' );
					seen.unobserve( entry.target );
				}
			} ),
		{ rootMargin: '0px 0px -6% 0px', threshold: 0.12 }
	);
	const rise = ( el, order ) => {
		el.classList.add( 'lt-rise' );
		if ( order ) {
			el.style.setProperty( '--i', order );
		}
		seen.observe( el );
	};
	page.querySelectorAll( '.lt-pubwhy > .lt-pubkicker, .lt-pubwhy > h2, .lt-pubcourses__head > *, .lt-pubyear > .lt-pubkicker, .lt-pubyear > h2, .lt-pubband > *' ).forEach( ( el ) => rise( el ) );
	page.querySelectorAll( '.lt-pubwhy__card' ).forEach( ( card, index ) => rise( card, index ) );

	/* ---------- Opening: the figures and the very next class ---------- */
	const count = ( el, to ) => {
		if ( ! el ) {
			return;
		}
		if ( still ) {
			el.textContent = to;
			return;
		}
		el.textContent = '0';
		setTimeout( () => {
			const start = performance.now();
			const step = ( now ) => {
				const part = Math.min( 1, ( now - start ) / 1300 );
				el.textContent = Math.round( to * ( 1 - Math.pow( 1 - part, 3 ) ) );
				if ( part < 1 ) {
					requestAnimationFrame( step );
				}
			};
			requestAnimationFrame( step );
		}, 450 );
	};
	const kinds = Array.from( new Set( courses.map( ( course ) => course.kind ).filter( Boolean ) ) );
	const figures = page.querySelectorAll( '.lt-pubhero__stats strong' );
	if ( courses.some( ( course ) => course.runs.length ) ) {
		count( figures[ 0 ], courses.filter( ( course ) => course.runs.length ).length );
		count( figures[ 1 ], courses.reduce( ( sum, course ) => sum + course.runs.filter( ( run ) => date( last( run ) ) >= today ).length, 0 ) );
		count( figures[ 2 ], kinds.length );
	}
	const card = page.querySelector( '.lt-pubhero__next a' );
	const coming = courses
		.flatMap( ( course ) => course.runs.filter( ( run ) => ! run.month && daysTo( first( run ) ) >= 0 ).map( ( run ) => ( { course, run, left: daysTo( first( run ) ) } ) ) )
		.sort( ( a, b ) => a.left - b.left )[ 0 ];
	if ( card && coming ) {
		const label = card.textContent.trim();
		card.href = '#' + coming.course.row.id;
		card.innerHTML = `<small>${ esc( label ) }</small><span><strong>${ esc( coming.run.name || coming.course.title ) } · Class ${ esc( coming.run.batch ) }</strong><em>${ when( coming.run ) }</em></span><span class="lt-pubhero__days"><b>${ coming.left }</b><span>days to go</span></span>`;
		card.parentElement.classList.add( 'is-set' );
	}

	/* ---------- Course rows: next class, order, filter ---------- */
	const shown = courses.map( ( course ) => ( { course, run: pick( course ) } ) ).filter( ( item ) => item.run );
	shown.forEach( ( { course, run } ) => {
		const tag = soon( run );
		const extra = [ ...( run.note ? [ esc( run.note ) ] : [] ), ...run.more.map( ( item ) => `${ esc( item.label ) } ${ words( item.days ) }` ) ];
		const box = make(
			'div',
			'lt-pubrow__next',
			`<div class="lt-pubrow__when"><small>Upcoming · Class ${ esc( run.batch ) }${ tag ? ` <i>${ tag }</i>` : '' }</small><b>${ when( run ) }</b>${ extra.length ? `<span>${ extra.join( ' · ' ) }</span>` : '' }</div>` +
				`<div class="lt-pubrow__rounds">${ course.runs.map( ( other ) => `<span${ other === run ? ' class="is-next"' : date( last( other ) ) < today ? ' class="is-past"' : '' }>รุ่น ${ esc( other.batch ) } · ${ brief( other ) }</span>` ).join( '' ) }</div>`
		);
		course.row.insertBefore( box, course.row.querySelector( '.wp-block-buttons' ) );
		if ( run.name && course.heading ) {
			course.heading.textContent = run.name;
		}
	} );
	const list = courses.length ? courses[ 0 ].row.parentElement : null;
	const none = make( 'p', 'lt-pubcourses__none' );
	none.textContent = 'ยังไม่มีรอบอบรมในกลุ่มนี้';
	const show = ( kind ) => {
		const rows = shown.filter( ( item ) => ! kind || item.course.kind === kind ).sort( ( a, b ) => date( first( a.run ) ) - date( first( b.run ) ) );
		courses.forEach( ( course ) => {
			course.row.hidden = true;
		} );
		rows.forEach( ( item ) => {
			item.course.row.hidden = false;
			list.appendChild( item.course.row );
			rise( item.course.row );
		} );
		if ( rows.length ) {
			none.remove();
		} else {
			list.appendChild( none );
		}
	};
	if ( shown.length ) {
		show( '' );
		const head = section.querySelector( '.lt-pubcourses__head' );
		if ( head && kinds.length > 1 ) {
			const bar = make( 'div', 'lt-pubcourses__kinds' );
			bar.setAttribute( 'role', 'group' );
			bar.setAttribute( 'aria-label', 'กรองตามกลุ่มหลักสูตร' );
			const buttons = [ '', ...kinds ].map( ( kind ) => {
				const button = make( 'button' );
				button.type = 'button';
				button.textContent = kind || 'All';
				button.setAttribute( 'aria-pressed', kind ? 'false' : 'true' );
				button.addEventListener( 'click', () => {
					buttons.forEach( ( other ) => other.setAttribute( 'aria-pressed', other === button ? 'true' : 'false' ) );
					show( kind );
				} );
				return button;
			} );
			bar.append( ...buttons );
			head.appendChild( bar );
		}
	} else {
		courses.forEach( ( course ) => rise( course.row ) );
	}

	/* ---------- The year chart ---------- */
	const charted = courses.filter( ( course ) => course.runs.length );
	if ( holder && charted.length ) {
		const leap = ( 0 === year % 4 && 0 !== year % 100 ) || 0 === year % 400;
		const length = [ 0, 31, leap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31 ];
		const before = [ 0 ];
		for ( let month = 1; month <= 12; month++ ) {
			before[ month ] = before[ month - 1 ] + length[ month - 1 ];
		}
		const total = before[ 12 ] + length[ 12 ];
		const dayOf = ( day ) => before[ Number( day.slice( 5, 7 ) ) ] + Number( day.slice( 8, 10 ) ) - 1;
		const share = ( days ) => ( ( days / total ) * 100 ).toFixed( 3 );
		const months = `<div class="lt-gantt__months">${ SHORT.slice( 1 )
			.map( ( name, i ) => `<span${ i % 2 ? ' class="is-odd"' : '' } style="left:${ share( before[ i + 1 ] ) }%;width:${ share( length[ i + 1 ] ) }%"></span>` )
			.join( '' ) }</div>`;
		let html = `<div class="lt-gantt__name is-head">หลักสูตร</div><div class="lt-gantt__track is-head">${ months }${ SHORT.slice( 1 )
			.map( ( name, i ) => `<span class="lt-gantt__month" style="left:${ share( before[ i + 1 ] ) }%;width:${ share( length[ i + 1 ] ) }%">${ name }</span>` )
			.join( '' ) }</div>`;
		const now = today.getFullYear() === year ? `<i class="lt-gantt__now" style="left:${ share( before[ today.getMonth() + 1 ] + today.getDate() - 1 ) }%"></i>` : '';
		charted.forEach( ( course, index ) => {
			// Classes that overlap (or nearly touch) go on lines of their own.
			const lanes = [];
			const lane = course.runs.map( ( run ) => {
				const month = run.month ? Number( run.month.slice( 5, 7 ) ) : 0;
				const from = month ? before[ month ] : dayOf( first( run ) );
				const to = month ? before[ month ] + length[ month ] : dayOf( last( run ) );
				let free = lanes.findIndex( ( end ) => end < from - 3 );
				if ( free < 0 ) {
					free = lanes.length;
					lanes.push( 0 );
				}
				lanes[ free ] = to;
				return free;
			} );
			const delay = ( index * 0.06 ).toFixed( 2 );
			const bars = course.runs
				.map( ( run, i ) => {
					const top = lanes.length > 1 ? `top:${ ( ( lane[ i ] + 0.5 ) / lanes.length ) * 100 }%;` : '';
					if ( run.month ) {
						const month = Number( run.month.slice( 5, 7 ) );
						return `<span class="lt-gantt__bar is-open" data-row="${ course.row.id }" style="--delay:${ delay }s;${ top }left:${ share( before[ month ] + 2 ) }%;width:${ share( length[ month ] - 4 ) }%">รุ่น ${ esc( run.batch ) } · TBC</span>`;
					}
					const from = dayOf( first( run ) );
					const to = dayOf( last( run ) );
					return `<span class="lt-gantt__bar${ date( last( run ) ) < today ? ' is-past' : '' }" data-row="${ course.row.id }" style="--delay:${ delay }s;${ top }left:calc(${ share( from ) }% - 4px);width:calc(${ share( to - from + 1 ) }% + 8px)" title="${ esc( run.name || course.title ) } รุ่นที่ ${ esc( run.batch ) }">${ to - from > 12 ? 'รุ่น ' + esc( run.batch ) : esc( run.batch ) }</span>`;
				} )
				.join( '' );
			html += `<div class="lt-gantt__name" style="--tone:${ esc( course.tone ) }"><i></i>${ esc( course.title ) }</div><div class="lt-gantt__track" style="--tone:${ esc( course.tone ) };min-height:${ lanes.length > 1 ? lanes.length * 30 + 8 : 46 }px">${ months }${ now }${ bars }</div>`;
		} );
		const chart = make( 'div', 'lt-gantt', html );
		holder.replaceChildren( chart );
		holder.classList.add( 'is-chart' );
		seen.observe( chart );
		chart.addEventListener( 'click', ( event ) => {
			const bar = event.target.closest( '[data-row]' );
			const row = bar && document.getElementById( bar.dataset.row );
			if ( row && ! row.hidden ) {
				row.scrollIntoView( { behavior: still ? 'auto' : 'smooth', block: 'center' } );
			}
		} );
	}
} )();
