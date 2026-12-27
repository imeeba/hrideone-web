/**
 * Sticky header: a slimmer bar with a shadow once the page is scrolled.
 * Mobile menu: sub-menus start folded; the arrow button opens one (core shows them all open).
 * Desktop: a sub-menu that holds groups becomes a two-column pane, with the links of the active group on the right.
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

	const arrow = '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>';
	header.querySelectorAll( '.wp-block-navigation__container > .has-child > .wp-block-navigation__submenu-container' ).forEach( ( panel ) => {
		const groups = [ ...panel.children ].filter( ( item ) => item.classList.contains( 'has-child' ) );
		const top = panel.parentElement.querySelector( ':scope > a' );
		if ( ! groups.length || ! top ) {
			return;
		}
		panel.classList.add( 'hri-pane' );
		const show = ( group ) => groups.forEach( ( item ) => item.classList.toggle( 'is-on', item === group ) );
		groups.forEach( ( group ) => {
			const list = group.querySelector( ':scope > .wp-block-navigation__submenu-container' );
			const link = group.querySelector( ':scope > a' );
			const title = document.createElement( 'li' );
			title.className = 'hri-pane-title';
			title.setAttribute( 'aria-hidden', 'true' );
			title.textContent = link.textContent.trim();
			list.prepend( title );
			const all = document.createElement( 'li' );
			all.className = 'hri-all';
			const allLink = document.createElement( 'a' );
			allLink.href = top.getAttribute( 'href' );
			allLink.textContent = 'ดูหลักสูตร ' + top.textContent.trim() + ' ทั้งหมด ';
			allLink.insertAdjacentHTML( 'beforeend', arrow );
			all.append( allLink );
			list.append( all );
			group.addEventListener( 'mouseenter', () => show( group ) );
			link.addEventListener( 'focus', () => show( group ) );
		} );
		show( groups[ 0 ] );
		panel.parentElement.addEventListener( 'mouseenter', () => show( groups[ 0 ] ) );
	} );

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
