// Puts the player in the place of the cover picture.
document.querySelectorAll( '.dk-video a[data-video]' ).forEach( ( cover ) =>
	cover.addEventListener( 'click', ( event ) => {
		event.preventDefault();
		const player = document.createElement( 'iframe' );
		player.src = `https://www.youtube-nocookie.com/embed/${ cover.dataset.video }?autoplay=1&rel=0`;
		player.title = cover.getAttribute( 'aria-label' );
		player.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
		player.allowFullscreen = true;
		cover.replaceWith( player );
		player.focus();
	} )
);
