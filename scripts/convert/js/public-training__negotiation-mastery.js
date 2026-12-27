// The enquiry window of this page: every "สอบถามโปรโมชั่น" button opens it, the floating button and the
// phone bar hide while it is open (the form inside is the site's own lead form).
var modal = document.getElementById( 'nmModal' );
if ( ! modal ) {
	return;
}
var fab = document.querySelector( '.nm-fab' ), bar = document.getElementById( 'nmBar' );
function off( el, hide ) {
	if ( el ) {
		el.hidden = hide;
		el.classList.toggle( 'hri-off', hide );
	}
}
function closed() {
	return modal.classList.contains( 'hri-off' );
}
function sync() {
	off( fab, ! closed() );
	off( bar, ! closed() );
}
function open( event ) {
	if ( event ) {
		event.preventDefault();
	}
	off( modal, false );
	sync();
	setTimeout( function () {
		var first = modal.querySelector( 'input:not([type=hidden])' );
		if ( first ) {
			first.focus();
		}
	}, 50 );
}
function close( event ) {
	if ( event ) {
		event.preventDefault();
	}
	off( modal, true );
	sync();
}
[].forEach.call( document.querySelectorAll( '.d-nm-open, [data-nm-open]' ), function ( b ) {
	b.addEventListener( 'click', open );
} );
[].forEach.call( document.querySelectorAll( '.d-nm-close, [data-nm-close]' ), function ( b ) {
	b.addEventListener( 'click', close );
} );
modal.addEventListener( 'click', function ( event ) {
	if ( event.target === modal ) {
		close();
	}
} );
document.addEventListener( 'keydown', function ( event ) {
	if ( event.key === 'Escape' && ! closed() ) {
		close();
	}
} );
sync();
