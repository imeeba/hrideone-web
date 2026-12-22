/**
 * Sticky header: a slimmer bar with a shadow once the page is scrolled.
 * Mobile menu: sub-menus start folded; the arrow button opens one (core shows them all open).
 */
( () => {
	const header = document.querySelector( 'header.wp-block-template-part' );
	if ( ! header ) {
		return;
	}
	let queued = false;
	const update = () => {
		queued = false;
		header.classList.toggle( 'is-scrolled', window.scrollY > 40 );
	};
	window.addEventListener(
		'scroll',
		() => {
			if ( ! queued ) {
				queued = true;
				requestAnimationFrame( update );
			}
		},
		{ passive: true }
	);
	update();

	const fold = ( item, folded ) => {
		item.classList.toggle( 'is-folded', folded );
		item.classList.toggle( 'is-unfolded', ! folded );
		item.querySelector( ':scope > .wp-block-navigation__submenu-icon' )?.setAttribute( 'aria-expanded', String( ! folded ) );
	};
	header.addEventListener(
		'click',
		( event ) => {
			if ( event.target.closest( '.wp-block-navigation__responsive-container-open' ) ) {
				// After core has marked every sub-menu as open.
				setTimeout( () => header.querySelectorAll( '.is-menu-open .has-child' ).forEach( ( item ) => fold( item, true ) ), 60 );
				return;
			}
			const arrow = event.target.closest( '.is-menu-open .wp-block-navigation__submenu-icon' );
			if ( arrow ) {
				event.preventDefault();
				event.stopPropagation();
				fold( arrow.parentElement, ! arrow.parentElement.classList.contains( 'is-folded' ) );
			}
		},
		true
	);
} )();
