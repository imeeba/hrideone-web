/**
 * Pages of the light design (template "page-light"): what reacts on them.
 *
 * - parts that rise into place when they come into view
 * - the course filter (kinds in a side list, a search box, the number of courses shown)
 * - the light that follows the pointer over a reason
 * - the list of clients, sixteen at first and the rest on request
 * - the questions, one open at a time
 * - the two contact buttons that stay on screen between the opening and the form
 * - Home: the slides and what steers them, the drawing of the services, the figures that count up, the row of pictures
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
		if ( kicker.parentElement.matches( '.lt-about' ) ) {
			return; // these rise as one, see below
		}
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

	/* ---------- Home: the slides ---------- */
	$$( '.lt-slider' ).forEach( ( slider ) => {
		const slides = $$( '.lt-slide', slider );
		if ( slides.length < 2 ) {
			return;
		}
		const DELAY = 6500;
		const icon = ( drawing ) => '<svg viewBox="0 0 24 24" aria-hidden="true">' + drawing + '</svg>';
		const PAUSE = icon( '<rect x="14" y="3" width="5" height="18" rx="1"/><rect x="5" y="3" width="5" height="18" rx="1"/>' );
		const PLAY = icon( '<path d="M5 5a2 2 0 0 1 3.008-1.728l11.997 6.998a2 2 0 0 1 .003 3.458l-12 7A2 2 0 0 1 5 19z"/>' );
		const button = ( cls, label, drawing ) => {
			const el = make( 'button', cls );
			el.type = 'button';
			el.setAttribute( 'aria-label', label );
			el.innerHTML = drawing;
			return el;
		};
		let current = 0;
		let timer = 0;
		let stopped = matchMedia( '(prefers-reduced-motion: reduce)' ).matches;

		const dots = make( 'div', 'lt-slider__dots' );
		const names = slides.map( ( slide, index ) => {
			const title = slide.querySelector( 'h2' );
			const dot = make( 'button', 'lt-slider__dot' );
			const name = title ? title.textContent.trim() : String( index + 1 );
			dot.type = 'button';
			dot.setAttribute( 'aria-label', name ); // the words are hidden on a small screen
			dot.append( make( 'span', '', name ) );
			dot.addEventListener( 'click', () => show( index, true ) );
			dots.append( dot );
			return dot;
		} );
		const pause = button( 'lt-slider__pause', '', '' );
		const prev = button( 'lt-slider__prev', 'สไลด์ก่อนหน้า', icon( '<path d="m15 18-6-6 6-6"/>' ) );
		const next = button( 'lt-slider__next', 'สไลด์ถัดไป', icon( '<path d="m9 18 6-6-6-6"/>' ) );

		const plan = () => {
			clearTimeout( timer );
			if ( ! stopped ) {
				timer = setTimeout( () => show( current + 1 ), DELAY );
			}
		};
		const stop = ( state ) => {
			stopped = state;
			pause.setAttribute( 'aria-label', stopped ? 'เล่นสไลด์ต่อ' : 'หยุดเลื่อนสไลด์' );
			pause.setAttribute( 'aria-pressed', stopped ? 'true' : 'false' );
			pause.innerHTML = stopped ? PLAY : PAUSE;
			plan();
		};
		// A slide chosen by hand stays: the slides move on by themselves again when the button says so.
		function show( index, byHand ) {
			current = ( index + slides.length ) % slides.length;
			slides.forEach( ( slide, i ) => {
				slide.classList.toggle( 'is-active', i === current );
				slide.inert = i !== current;
			} );
			names.forEach( ( dot, i ) => ( i === current ? dot.setAttribute( 'aria-current', 'true' ) : dot.removeAttribute( 'aria-current' ) ) );
			if ( byHand && ! stopped ) {
				stop( true );
			} else {
				plan();
			}
		}
		pause.addEventListener( 'click', () => stop( ! stopped ) );
		prev.addEventListener( 'click', () => show( current - 1, true ) );
		next.addEventListener( 'click', () => show( current + 1, true ) );
		slider.addEventListener( 'mouseenter', () => slider.classList.add( 'is-held' ) );
		slider.addEventListener( 'mouseleave', () => slider.classList.remove( 'is-held' ) );
		slides.forEach( ( slide ) => {
			// The whole slide leads where its button leads.
			const text = slide.querySelector( '.wp-block-cover__inner-container' );
			const link = slide.querySelector( 'a.wp-block-button__link' );
			if ( text && link ) {
				text.addEventListener( 'click', ( event ) => {
					if ( ! event.target.closest( 'a' ) ) {
						link.click();
					}
				} );
			}
		} );
		// A finger drawn across the slides moves them.
		let from = null;
		slider.addEventListener( 'pointerdown', ( event ) => {
			from = event.pointerType === 'mouse' ? null : event.clientX;
		} );
		slider.addEventListener( 'pointerup', ( event ) => {
			if ( from !== null && Math.abs( event.clientX - from ) > 40 ) {
				show( current + ( event.clientX < from ? 1 : -1 ), true );
			}
			from = null;
		} );
		slider.style.setProperty( '--n', slides.length );
		slider.style.setProperty( '--ms', DELAY + 'ms' );
		slider.append( dots, pause, prev, next );
		slider.classList.add( 'is-live' );
		stop( stopped );
		show( 0 );
	} );

	/* ---------- Home: what draws itself or counts when it comes into view ---------- */
	$$( '.lt-intro, .lt-highlights, .lt-posts' ).forEach( ( part ) => seen.observe( part ) );
	$$( '.lt-message > *, .lt-stats, .lt-about > *' ).forEach( ( part ) => {
		if ( ! part.matches( 'svg' ) ) {
			part.classList.add( 'lt-rise' ); // a drawing draws itself instead
		}
		seen.observe( part );
	} );
	$$( '.lt-highlight' ).forEach( ( card, index ) => {
		card.style.setProperty( '--i', index );
		card.addEventListener( 'pointermove', ( event ) => {
			const box = card.getBoundingClientRect();
			card.style.setProperty( '--mx', event.clientX - box.left + 'px' );
			card.style.setProperty( '--my', event.clientY - box.top + 'px' );
		} );
	} );
	$$( '.lt-posts .wp-block-post' ).forEach( ( card, index ) => {
		card.style.setProperty( '--i', index );
		// A picture wider than its frame is fitted by its height.
		const picture = card.querySelector( '.wp-block-post-featured-image img' );
		const fit = () => picture.classList.toggle( 'is-wide', picture.naturalWidth / picture.naturalHeight > 1.5001 );
		if ( picture && picture.complete && picture.naturalWidth ) {
			fit();
		} else if ( picture ) {
			picture.addEventListener( 'load', fit );
		}
	} );
	$$( '.lt-services' ).forEach( ( section ) => {
		new IntersectionObserver(
			( entries, self ) => {
				if ( entries.some( ( entry ) => entry.isIntersecting ) ) {
					section.classList.add( 'is-in' );
					self.disconnect();
				}
			},
			{ threshold: 0.3 }
		).observe( section.querySelector( '.lt-services__bulb' ) || section );
	} );
	// A figure counts up to its number once.
	if ( ! matchMedia( '(prefers-reduced-motion: reduce)' ).matches ) {
		$$( '.lt-stat strong' ).forEach( ( figure ) => {
			const found = figure.textContent.match( /^(\D*)([\d,]+)(.*)$/ );
			if ( ! found ) {
				return;
			}
			const goal = parseInt( found[ 2 ].replace( /,/g, '' ), 10 );
			const write = ( value ) => {
				figure.textContent = found[ 1 ] + Math.round( value ).toLocaleString( 'en-US' ) + found[ 3 ];
			};
			new IntersectionObserver(
				( entries, self ) => {
					if ( ! entries.some( ( entry ) => entry.isIntersecting ) ) {
						return;
					}
					self.disconnect();
					const start = performance.now();
					const step = ( now ) => {
						const part = Math.min( 1, ( now - start ) / 1400 );
						write( goal * ( 1 - Math.pow( 1 - part, 4 ) ) );
						if ( part < 1 ) {
							requestAnimationFrame( step );
						}
					};
					write( 0 );
					requestAnimationFrame( step );
				},
				{ threshold: 0.2 }
			).observe( figure );
		} );
	}

	/* ---------- Home: the row of pictures ---------- */
	$$( '.lt-gallery' ).forEach( ( section ) => {
		const rail = section.querySelector( '.lt-rail' );
		const title = section.querySelector( 'h2' );
		if ( ! rail || ! title ) {
			return;
		}
		const icon = ( drawing ) => '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + drawing + '"/></svg>';
		const ctl = make( 'div', 'lt-gallery__ctl' );
		const prev = make( 'button', 'lt-gallery__prev' );
		const next = make( 'button', 'lt-gallery__next' );
		prev.type = next.type = 'button';
		prev.setAttribute( 'aria-label', 'เลื่อนซ้าย' );
		next.setAttribute( 'aria-label', 'เลื่อนขวา' );
		prev.innerHTML = icon( 'm15 18-6-6 6-6' );
		next.innerHTML = icon( 'm9 18 6-6-6-6' );
		ctl.append( prev, next );
		title.after( ctl );
		const stride = () => rail.clientWidth * 0.8;
		const update = () => {
			prev.disabled = rail.scrollLeft < 4;
			next.disabled = rail.scrollLeft + rail.clientWidth >= rail.scrollWidth - 4;
		};
		prev.addEventListener( 'click', () => rail.scrollBy( { left: -stride(), behavior: 'smooth' } ) );
		next.addEventListener( 'click', () => rail.scrollBy( { left: stride(), behavior: 'smooth' } ) );
		rail.addEventListener( 'scroll', update, { passive: true } );
		addEventListener( 'resize', update );
		addEventListener( 'load', update );
		update();
		// The row can be pulled along with the mouse.
		let grip = null;
		rail.addEventListener( 'pointerdown', ( event ) => {
			if ( event.pointerType === 'mouse' ) {
				grip = { x: event.clientX, left: rail.scrollLeft };
			}
		} );
		addEventListener( 'pointermove', ( event ) => {
			if ( grip && Math.abs( event.clientX - grip.x ) > 4 ) {
				rail.classList.add( 'is-dragged' );
				rail.scrollLeft = grip.left - ( event.clientX - grip.x );
			}
		} );
		addEventListener( 'pointerup', () => {
			grip = null;
			rail.classList.remove( 'is-dragged' );
		} );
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

	// The notice: the list of its parts is drawn from the headings, follows the reading and a bar shows how far it is.
	const legal = document.querySelector( '.lt-legal' );
	const contents = legal && legal.querySelector( '.lt-legal__contents' );
	if ( contents ) {
		const parts = [ ...legal.querySelectorAll( '.lt-legal__part' ) ];
		const list = document.createElement( 'nav' );
		list.setAttribute( 'aria-label', contents.textContent.trim() );
		parts.forEach( ( part, at ) => {
			const link = document.createElement( 'a' );
			const number = document.createElement( 'span' );
			const name = document.createElement( 'span' );
			if ( ! part.id ) {
				part.id = 'part-' + ( at + 1 );
			}
			link.href = '#' + part.id;
			number.textContent = String( at + 1 ).padStart( 2, '0' );
			name.textContent = ( part.querySelector( 'h2' ) || part ).textContent.trim();
			link.append( number, name );
			list.append( link );
		} );
		contents.append( list );
		const links = [ ...list.children ];
		const bar = document.createElement( 'div' );
		bar.className = 'lt-legal__bar';
		document.body.append( bar );
		let now = -1;
		const follow = () => {
			const header = document.querySelector( 'header.wp-block-template-part, header' );
			const under = header ? Math.max( 0, header.getBoundingClientRect().bottom ) : 0;
			legal.style.setProperty( '--legal-top', ( innerWidth > 900 ? under + 24 : under ) + 'px' );
			let at = 0;
			parts.forEach( ( part, i ) => {
				if ( part.getBoundingClientRect().top < innerHeight * 0.4 ) {
					at = i;
				}
			} );
			if ( at !== now ) {
				now = at;
				links.forEach( ( link, i ) => {
					link.classList.toggle( 'is-current', i === at );
					if ( i === at ) {
						link.setAttribute( 'aria-current', 'true' );
					} else {
						link.removeAttribute( 'aria-current' );
					}
				} );
				if ( innerWidth <= 900 && links[ at ] ) {
					list.scrollTo( { left: links[ at ].offsetLeft - 20, behavior: 'smooth' } );
				}
			}
			const box = legal.getBoundingClientRect();
			bar.style.width = Math.max( 0, Math.min( 1, -box.top / Math.max( 1, box.height - innerHeight ) ) ) * 100 + '%';
		};
		addEventListener( 'scroll', follow, { passive: true } );
		addEventListener( 'resize', follow );
		follow();
	}
} )();
