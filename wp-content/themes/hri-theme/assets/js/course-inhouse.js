/**
 * In-House course page (template "page-course-inhouse"): the small behaviours of the page.
 * Markup comes from core blocks; this file never builds content, it only reacts.
 */
( () => {
	const page = document.querySelector( 'main.crs' );
	if ( ! page ) {
		return;
	}
	const $ = ( selector, root = page ) => root.querySelector( selector );
	const $$ = ( selector, root = page ) => Array.from( root.querySelectorAll( selector ) );
	const icon = ( paths ) => `<svg class="crs-icon" viewBox="0 0 24 24" aria-hidden="true">${ paths }</svg>`;
	const ARROW = '<path d="M5 12h14"></path><path d="m12 5 7 7-7 7"></path>';

	/* Reveal on scroll. Cards and outcomes come in one after another. */
	const reveal = [
		'.crs-concept > .wp-block-group',
		'.crs-problems > .crs-kicker',
		'.crs-head',
		'.crs-card',
		'.crs-outcomes > .crs-kicker',
		'.crs-outcomes > h2',
		'.crs-outcomes > .crs-intro',
		'.crs-outcome',
		'.crs-ring',
		'.crs-reasons__body',
		'.crs-faq > .crs-kicker',
		'.crs-faq > h2',
		'.crs-faq__list',
		'.crs-cta > .wp-block-cover__inner-container',
		'.crs-related > h2',
	];
	const seen = new IntersectionObserver(
		( entries ) =>
			entries.forEach( ( entry ) => {
				if ( entry.isIntersecting ) {
					entry.target.classList.add( 'is-in' );
					seen.unobserve( entry.target );
				}
			} ),
		{ threshold: 0.18 }
	);
	$$( reveal.join( ',' ) ).forEach( ( node ) => {
		node.classList.add( 'is-reveal' );
		seen.observe( node );
	} );
	$$( '.crs-cards, .crs-outcomes__list' ).forEach( ( list ) =>
		Array.from( list.children ).forEach( ( node, index ) => {
			node.style.transitionDelay = index * 0.08 + 's';
		} )
	);
	$$( '.crs-viz, .crs-curve' ).forEach( ( drawing ) => seen.observe( drawing ) );
	$$( '.crs-viz .dr' ).forEach( ( line ) => {
		try {
			line.style.setProperty( '--L', Math.ceil( line.getTotalLength() + 2 ) );
		} catch ( error ) {} // eslint-disable-line no-empty -- a shape without a length keeps the default.
	} );
	$$( '.crs-curve .dot' ).forEach( ( dot, index ) => {
		dot.style.transitionDelay = 0.5 + index * 0.4 + 's';
	} );

	/* Concept text: clipped while it is longer than the box, with a "read on" button. */
	const clip = $( '.crs-clip' );
	if ( clip ) {
		const measure = () => {
			if ( clip.scrollHeight <= clip.clientHeight + 8 ) {
				clip.classList.add( 'is-open' );
				return;
			}
			const more = document.createElement( 'button' );
			more.type = 'button';
			more.className = 'crs-concept__more';
			more.innerHTML = 'อ่านต่อ' + icon( '<path d="M12 5v14"></path><path d="m19 12-7 7-7-7"></path>' );
			more.addEventListener( 'click', () => {
				clip.classList.add( 'is-open' );
				more.hidden = true;
			} );
			clip.after( more );
		};
		( document.fonts ? document.fonts.ready : Promise.resolve() ).then( measure );
	}

	/* Problems: the two buttons flip every card. */
	const problems = $( '.crs-problems' );
	const sides = $$( '.crs-toggle .wp-block-button__link' );
	if ( problems && sides.length === 2 ) {
		sides[ 0 ].parentNode.parentNode.setAttribute( 'role', 'tablist' );
		const flip = ( back ) => {
			problems.classList.toggle( 'is-flipped', back );
			sides.forEach( ( side, index ) => {
				side.parentNode.classList.toggle( 'is-on', ( index === 1 ) === back );
				side.setAttribute( 'aria-selected', String( ( index === 1 ) === back ) );
			} );
		};
		sides.forEach( ( side, index ) => {
			side.setAttribute( 'role', 'tab' );
			side.addEventListener( 'click', () => flip( index === 1 ) );
		} );
		flip( false );
	}

	/* Reasons: one item open at a time; the ring shows which. */
	const reasons = $$( '.crs-reason' );
	const ring = $( '.crs-ring' );
	if ( reasons.length ) {
		const segments = ring ? $$( '.sg', ring ) : [];
		let number = null;
		if ( ring ) {
			const center = document.createElement( 'div' );
			center.className = 'crs-ring__center';
			center.innerHTML = '<div><b></b><span></span></div>';
			center.querySelector( 'span' ).textContent = ( $( '.crs-reasons .crs-kicker' ) || {} ).textContent || '';
			number = center.querySelector( 'b' );
			ring.after( center );
			if ( ring.classList.contains( 'is-reveal' ) ) {
				center.classList.add( 'is-reveal' );
				new MutationObserver( () => center.classList.toggle( 'is-in', ring.classList.contains( 'is-in' ) ) ).observe( ring, { attributes: true, attributeFilter: [ 'class' ] } );
			}
		}
		const open = ( current ) => {
			reasons.forEach( ( reason, index ) => reason.classList.toggle( 'is-on', index === current ) );
			segments.forEach( ( segment, index ) => {
				segment.setAttribute( 'stroke', index === current ? '#13B4BC' : 'rgba(255,255,255,.14)' );
				segment.setAttribute( 'stroke-width', index === current ? 16 : 12 );
			} );
			if ( number ) {
				number.textContent = '0' + ( current + 1 );
			}
		};
		reasons.forEach( ( reason, index ) => {
			reason.tabIndex = 0;
			reason.addEventListener( 'click', () => open( index ) );
			reason.addEventListener( 'keydown', ( event ) => {
				if ( event.key === 'Enter' || event.key === ' ' ) {
					event.preventDefault();
					open( index );
				}
			} );
		} );
		segments.forEach( ( segment, index ) => segment.addEventListener( 'click', () => open( index ) ) );
		open( 0 );
	}

	/* Enquiry dialog: every button with the class crs-ask opens it. */
	const dialog = document.querySelector( '.crs-dialog' );
	const heroButton = $( '.crs-hero .wp-block-button__link' );
	if ( dialog ) {
		const box = dialog.querySelector( '.crs-dialog__box' );
		const close = document.createElement( 'button' );
		close.type = 'button';
		close.className = 'crs-dialog__close';
		close.setAttribute( 'aria-label', 'ปิด' );
		close.innerHTML = icon( '<path d="M18 6 6 18"></path><path d="m6 6 12 12"></path>' );
		box.prepend( close );
		dialog.setAttribute( 'role', 'dialog' );
		dialog.setAttribute( 'aria-modal', 'true' );
		dialog.setAttribute( 'aria-label', ( box.querySelector( 'h2' ) || {} ).textContent || '' );
		let last = null;
		const show = () => {
			last = document.activeElement;
			dialog.classList.add( 'is-on' );
			document.body.style.overflow = 'hidden';
			setTimeout( () => {
				const first = dialog.querySelector( 'input:not([type=hidden]):not([tabindex="-1"]),textarea' ); // not the hidden spam trap
				if ( first ) {
					first.focus();
				}
			}, 60 );
		};
		const hide = () => {
			dialog.classList.remove( 'is-on' );
			document.body.style.overflow = '';
			if ( last && last.focus ) {
				last.focus();
			}
		};
		dialog.addEventListener( 'click', ( event ) => {
			if ( event.target === dialog || event.target.closest( '.crs-dialog__close' ) ) {
				hide();
			}
		} );
		document.addEventListener( 'keydown', ( event ) => {
			if ( event.key === 'Escape' && dialog.classList.contains( 'is-on' ) ) {
				hide();
			}
		} );
		document.addEventListener( 'click', ( event ) => {
			if ( event.target.closest( '.crs-ask, .crs-fab' ) ) {
				event.preventDefault();
				show();
			}
		} );
	}

	/* Floating button: shown once the hero button is out of view, hidden while the closing call is on screen. */
	const closing = $( '.crs-cta' );
	if ( heroButton && closing ) {
		const fab = document.createElement( 'button' );
		fab.type = 'button';
		fab.className = 'crs-fab';
		fab.innerHTML = heroButton.textContent.trim() + ' <span aria-hidden="true">' + icon( ARROW ) + '</span>';
		document.body.appendChild( fab );
		const place = () => {
			const box = closing.getBoundingClientRect();
			fab.classList.toggle( 'is-on', heroButton.getBoundingClientRect().bottom < 0 && ! ( box.top < innerHeight && box.bottom > 0 ) );
		};
		addEventListener( 'scroll', place, { passive: true } );
		place();
	}
} )();
