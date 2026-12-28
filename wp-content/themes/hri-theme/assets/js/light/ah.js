/**
 * AHEAD: Cambridge (component "ah" of the light template).
 *
 * On a phone each agenda item opens by itself the first time it scrolls into
 * view, as on the live page. After that the reader opens and closes by hand.
 */
( function () {
	if ( window.innerWidth > 767 || ! ( 'IntersectionObserver' in window ) ) {
		return;
	}

	function start() {
		var items = document.querySelectorAll( '.lt-ah-agenda details' );
		if ( ! items.length ) {
			return;
		}
		var seen = new IntersectionObserver(
			function ( entries ) {
				entries.forEach( function ( entry ) {
					if ( entry.isIntersecting ) {
						entry.target.open = true;
						seen.unobserve( entry.target );
					}
				} );
			},
			{ rootMargin: '0px 0px -40% 0px' }
		);
		Array.prototype.forEach.call( items, function ( item ) {
			seen.observe( item );
		} );
	}

	if ( document.readyState === 'complete' ) {
		setTimeout( start, 300 );
	} else {
		window.addEventListener( 'load', function () {
			setTimeout( start, 300 );
		} );
	}
} )();
