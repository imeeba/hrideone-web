/**
 * Flip card: a click anywhere (except on a link) turns it; the hidden side is inert.
 */
document.querySelectorAll( '.hri-flip' ).forEach( ( card ) => {
	const button = card.querySelector( '.hri-flip__button' );
	const sides = [ ...card.querySelector( '.hri-flip__inner' ).children ];
	const turn = ( flipped ) => {
		card.classList.toggle( 'is-flipped', flipped );
		button.setAttribute( 'aria-pressed', String( flipped ) );
		sides.forEach( ( side, index ) => {
			side.inert = flipped ? index === 0 : index === 1;
		} );
	};
	turn( false );
	card.addEventListener( 'click', ( event ) => {
		if ( ! event.target.closest( 'a' ) ) {
			turn( ! card.classList.contains( 'is-flipped' ) );
		}
	} );
} );
