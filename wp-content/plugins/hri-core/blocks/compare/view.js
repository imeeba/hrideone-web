/**
 * Comparison: the switch changes the diagram between state A and state B.
 */
document.querySelectorAll( '.hri-compare' ).forEach( ( root ) => {
	const options = [ ...root.querySelectorAll( '.hri-compare__option' ) ];
	options.forEach( ( option, index ) => {
		option.addEventListener( 'click', () => {
			root.classList.toggle( 'is-second', index === 1 );
			options.forEach( ( other ) => other.setAttribute( 'aria-pressed', String( other === option ) ) );
		} );
	} );
} );
