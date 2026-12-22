/**
 * Course menu: marks the section on screen, and hides its register button while the closing section
 * (which has the same button) is visible.
 */
( () => {
	const nav = document.querySelector( '.hri-coursenav' );
	if ( ! nav || ! ( 'IntersectionObserver' in window ) ) {
		return;
	}
	const links = [ ...nav.querySelectorAll( '.hri-coursenav__link' ) ];
	const spy = new IntersectionObserver(
		( entries ) => {
			entries.forEach( ( entry ) => {
				const link = links.find( ( item ) => item.hash === `#${ entry.target.id }` );
				if ( entry.isIntersecting ) {
					link.setAttribute( 'aria-current', 'true' );
				} else {
					link.removeAttribute( 'aria-current' );
				}
			} );
		},
		{ rootMargin: '-40% 0px -55% 0px' }
	);
	links.forEach( ( link ) => {
		const section = document.getElementById( link.hash.slice( 1 ) );
		if ( section ) {
			spy.observe( section );
		}
	} );

	const closing = document.querySelector( '.is-style-closing' );
	const button = nav.querySelector( '.hri-coursenav__button' );
	if ( closing && button ) {
		new IntersectionObserver( ( [ entry ] ) => {
			button.classList.toggle( 'is-hidden', entry.isIntersecting );
			button.inert = entry.isIntersecting;
		} ).observe( closing );
	}
} )();
