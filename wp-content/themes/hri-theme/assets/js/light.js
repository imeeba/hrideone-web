/**
 * Pages of the light design (template "page-light"): what reacts on them.
 *
 * - parts that rise into place when they come into view
 * - the course filter (kinds in a side list, a search box, the number of courses shown)
 * - the light that follows the pointer over a reason
 * - the list of clients, sixteen at first and the rest on request
 * - the questions, one open at a time
 * - the two contact buttons that stay on screen between the opening and the form
 *
 * The content is plain blocks; everything here is built from it, so the page reads the same without it.
 */
( () => {
	const page = document.querySelector( 'main.lt' );
	if ( ! page ) {
		return;
	}
	const $$ = ( selector, root = page ) => Array.from( root.querySelectorAll( selector ) );
	const make = ( tag, cls, text ) => {
		const el = document.createElement( tag );
		if ( cls ) {
			el.className = cls;
		}
		if ( text !== undefined ) {
			el.textContent = text;
		}
		return el;
	};
	page.classList.add( 'is-live' );

	/* ---------- Rise into view ---------- */
	const seen = new IntersectionObserver(
		( entries ) =>
			entries.forEach( ( entry ) => {
				if ( entry.isIntersecting ) {
					entry.target.classList.add( 'is-in' );
					seen.unobserve( entry.target );
				}
			} ),
		{ rootMargin: '0px 0px -8% 0px', threshold: 0.12 }
	);
	// A heading rises with the small line over it and the sentence under it.
	$$( '.lt-kicker' ).forEach( ( kicker ) => {
		const parts = [ kicker ];
		for ( let next = kicker.nextElementSibling; next && next.matches( 'h2, .lt-lead' ); next = next.nextElementSibling ) {
			parts.push( next );
		}
		parts.forEach( ( part ) => part.classList.add( 'lt-rise' ) );
		new IntersectionObserver(
			( entries, self ) => {
				if ( entries.some( ( entry ) => entry.isIntersecting ) ) {
					parts.forEach( ( part ) => part.classList.add( 'is-in' ) );
					self.disconnect();
				}
			},
			{ rootMargin: '0px 0px -8% 0px', threshold: 0.12 }
		).observe( kicker );
	} );
	$$( '.lt-logos, .lt-consult__side, .lt-consult .hri-lead' ).forEach( ( part ) => {
		part.classList.add( 'lt-rise' );
		seen.observe( part );
	} );
	$$( '.lt-reasons' ).forEach( ( section ) => {
		const cards = $$( '.lt-reason', section );
		cards.forEach( ( card, index ) => {
			card.style.setProperty( '--i', index % 8 );
			card.addEventListener( 'pointermove', ( event ) => {
				const box = card.getBoundingClientRect();
				card.style.setProperty( '--mx', event.clientX - box.left + 'px' );
				card.style.setProperty( '--my', event.clientY - box.top + 'px' );
			} );
		} );
		if ( cards.length ) {
			new IntersectionObserver(
				( entries, self ) => {
					if ( entries.some( ( entry ) => entry.isIntersecting ) ) {
						section.classList.add( 'is-in' );
						self.disconnect();
					}
				},
				{ rootMargin: '0px 0px -8% 0px', threshold: 0.12 }
			).observe( cards[ 0 ] );
		}
	} );
	$$( '.lt-tagline' ).forEach( ( part ) => seen.observe( part ) );

	/* ---------- Course filter ---------- */
	$$( '.lt-courses' ).forEach( ( section ) => {
		const list = section.querySelector( '.lt-courses__kinds' );
		const grid = section.querySelector( '.lt-courses__grid' );
		const cards = $$( '.lt-card', section );
		if ( ! list || ! grid || ! cards.length ) {
			return;
		}
		const kindOf = ( card ) => ( card.querySelector( 'figcaption em' ) || {} ).textContent || '';
		const wordsOf = ( card ) => ( card.textContent + ' ' + ( ( card.querySelector( 'img' ) || {} ).alt || '' ) ).toLowerCase();
		const count = {};
		cards.forEach( ( card ) => {
			count[ kindOf( card ) ] = ( count[ kindOf( card ) ] || 0 ) + 1;
			// The whole card leads to the course, as its picture and its name do.
			card.addEventListener( 'click', ( event ) => {
				const link = card.querySelector( 'a[href]' );
				if ( link && ! event.target.closest( 'a' ) ) {
					link.click();
				}
			} );
		} );

		const filter = make( 'div', 'lt-filter' );
		const search = make( 'div', 'lt-filter__search' );
		const input = make( 'input' );
		input.type = 'search';
		input.placeholder = 'ค้นหาหลักสูตร';
		input.setAttribute( 'aria-label', 'ค้นหาหลักสูตร' );
		input.autocomplete = 'off';
		search.append( input );
		const fold = make( 'details' );
		fold.open = matchMedia( '(min-width: 901px)' ).matches;
		fold.append( make( 'summary', '', 'ตัวกรองหมวดหลักสูตร' ) );
		const options = [];
		Array.from( list.children ).forEach( ( item ) => {
			const names = $$( 'li', item )
				.map( ( li ) => li.textContent.trim() )
				.filter( ( name ) => count[ name ] )
				.sort( ( a, b ) => count[ b ] - count[ a ] || a.localeCompare( b ) );
			if ( ! names.length ) {
				return;
			}
			const set = make( 'div', 'lt-filter__set' );
			set.append( make( 'p', '', item.firstChild.textContent.trim() ) );
			names.forEach( ( name ) => {
				const option = make( 'button', 'lt-filter__option' );
				option.type = 'button';
				option.dataset.kind = name;
				option.setAttribute( 'aria-pressed', 'false' );
				const box = make( 'span' );
				box.setAttribute( 'aria-hidden', 'true' );
				option.append( box, name, make( 'i', '', count[ name ] ) );
				set.append( option );
				options.push( option );
			} );
			fold.append( set );
		} );
		filter.append( search, fold );
		list.before( filter );

		const bar = make( 'div', 'lt-courses__bar' );
		const shown = make( 'p', 'lt-courses__count' );
		shown.setAttribute( 'aria-live', 'polite' );
		const clear = make( 'button', 'lt-courses__clear', 'ล้างตัวกรอง' );
		clear.type = 'button';
		clear.hidden = true;
		bar.append( shown, clear );
		grid.prepend( bar );
		section.classList.add( 'is-live' );

		let chosen = '';
		const apply = () => {
			const word = input.value.trim().toLowerCase();
			let total = 0;
			cards.forEach( ( card ) => {
				const ok = ( ! chosen || kindOf( card ) === chosen ) && ( ! word || wordsOf( card ).includes( word ) );
				card.hidden = ! ok;
				total += ok ? 1 : 0;
			} );
			options.forEach( ( option ) => option.setAttribute( 'aria-pressed', String( option.dataset.kind === chosen ) ) );
			shown.textContent = 'แสดง ';
			shown.append( make( 'b', '', total + ' หลักสูตร' ) );
			if ( chosen ) {
				const chip = make( 'button', 'lt-courses__chip', chosen + ' ✕' );
				chip.type = 'button';
				chip.setAttribute( 'aria-label', 'ล้างตัวกรอง ' + chosen );
				chip.addEventListener( 'click', () => {
					chosen = '';
					apply();
				} );
				shown.append( chip );
			}
			if ( word ) {
				const chip = make( 'button', 'lt-courses__chip', '“' + word + '” ✕' );
				chip.type = 'button';
				chip.addEventListener( 'click', () => {
					input.value = '';
					apply();
					input.focus();
				} );
				shown.append( chip );
			}
			clear.hidden = ! ( chosen || word );
		};
		options.forEach( ( option ) =>
			option.addEventListener( 'click', () => {
				chosen = chosen === option.dataset.kind ? '' : option.dataset.kind;
				apply();
			} )
		);
		clear.addEventListener( 'click', () => {
			chosen = '';
			input.value = '';
			apply();
		} );
		input.addEventListener( 'input', apply );
		apply();
	} );

	/* ---------- Clients: sixteen, then all ---------- */
	$$( '.lt-clients' ).forEach( ( section ) => {
		const logos = section.querySelector( '.lt-logos' );
		const button = section.querySelector( '.wp-block-button__link' );
		if ( ! logos || ! button ) {
			return;
		}
		const items = $$( '.wp-block-image', logos );
		items.forEach( ( item, index ) => item.style.setProperty( '--i', index ) );
		section.classList.add( 'is-live' );
		if ( items.length <= 16 ) {
			button.closest( '.wp-block-buttons' ).hidden = true;
			return;
		}
		const more = button.textContent.replace( /\d+/, items.length );
		button.textContent = more;
		button.setAttribute( 'aria-expanded', 'false' );
		button.addEventListener( 'click', ( event ) => {
			event.preventDefault();
			const open = button.getAttribute( 'aria-expanded' ) !== 'true';
			logos.classList.toggle( 'is-all', open );
			button.setAttribute( 'aria-expanded', String( open ) );
			button.textContent = open ? 'ย่อรายชื่อ' : more;
		} );
	} );

	/* ---------- Questions: one open at a time ---------- */
	$$( '.lt-faq' ).forEach( ( section ) => {
		const items = $$( 'details', section );
		items.forEach( ( item ) =>
			item.addEventListener( 'toggle', () => {
				if ( item.open ) {
					items.forEach( ( other ) => {
						if ( other !== item ) {
							other.open = false;
						}
					} );
				}
			} )
		);
	} );

	/* ---------- The contact buttons that stay on screen ---------- */
	const float = page.querySelector( '.lt-float' );
	if ( float ) {
		const form = float.closest( 'section' );
		const first = $$( 'a[href="#' + ( form && form.id ) + '"]' ).find( ( link ) => ! float.contains( link ) );
		const update = () => {
			const past = first ? first.getBoundingClientRect().bottom < 0 : scrollY > 600;
			const box = form.getBoundingClientRect();
			const atForm = box.top < innerHeight && box.bottom > 0;
			const menu = document.querySelector( '.hri-nav-toggle[aria-expanded="true"]' );
			float.classList.toggle( 'is-on', past && ! atForm && ! menu );
		};
		addEventListener( 'scroll', update, { passive: true } );
		addEventListener( 'resize', update );
		document.addEventListener( 'click', () => setTimeout( update, 50 ) );
		update();
	}
} )();
