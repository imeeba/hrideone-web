/**
 * Tabs: click, arrow keys, and links to a panel (#slug) from elsewhere on the page.
 * On phones the journey and quadrant layouts show every panel, so a button scrolls to its panel.
 */
( () => {
	const phone = window.matchMedia( '(max-width: 767px)' );

	document.querySelectorAll( '.hri-tabs' ).forEach( ( root ) => {
		const buttons = [ ...root.querySelectorAll( '[role="tab"]' ) ];
		const panels = buttons.map( ( button ) => document.getElementById( button.getAttribute( 'aria-controls' ) ) );
		const list = root.querySelector( '.hri-tabs__list' );
		const rail = root.querySelector( '.hri-tabs__rail span' );
		const isListed = () => phone.matches && ! root.classList.contains( 'is-people' );

		const select = ( index ) => {
			buttons.forEach( ( button, i ) => {
				const active = i === index;
				button.classList.toggle( 'is-active', active );
				button.classList.toggle( 'is-done', i < index );
				button.setAttribute( 'aria-selected', String( active ) );
				button.tabIndex = active ? 0 : -1;
				panels[ i ].classList.toggle( 'is-active', active );
			} );
			if ( rail ) {
				rail.style.inlineSize = `${ ( ( index + 1 ) / buttons.length ) * 100 }%`;
			}
		};

		const open = ( index ) => {
			root.classList.add( 'is-used' );
			select( index );
			if ( isListed() ) {
				panels[ index ].scrollIntoView( { block: 'start' } );
			}
		};

		buttons.forEach( ( button, index ) => {
			button.addEventListener( 'click', () => open( index ) );
			button.addEventListener( 'keydown', ( event ) => {
				const last = buttons.length - 1;
				const target = {
					ArrowRight: index === last ? 0 : index + 1,
					ArrowDown: index === last ? 0 : index + 1,
					ArrowLeft: index === 0 ? last : index - 1,
					ArrowUp: index === 0 ? last : index - 1,
					Home: 0,
					End: last,
				}[ event.key ];
				if ( target !== undefined ) {
					event.preventDefault();
					select( target );
					buttons[ target ].focus();
				}
			} );
		} );

		const fromLink = ( hash ) => {
			const index = panels.findIndex( ( panel ) => panel.id === decodeURIComponent( hash.slice( 1 ) ) );
			if ( index < 0 ) {
				return false;
			}
			select( index );
			( isListed() ? panels[ index ] : list ).scrollIntoView( { block: 'start' } );
			return true;
		};
		document.addEventListener( 'click', ( event ) => {
			const link = event.target.closest( 'a[href^="#"]' );
			if ( link && link.hash.length > 1 && fromLink( link.hash ) ) {
				event.preventDefault();
			}
		} );
		if ( window.location.hash.length > 1 ) {
			fromLink( window.location.hash );
		}

		// Phones: the button of the panel on screen is highlighted while the visitor scrolls.
		if ( 'IntersectionObserver' in window && ! root.classList.contains( 'is-people' ) ) {
			const observer = new IntersectionObserver(
				( entries ) => {
					if ( ! isListed() ) {
						return;
					}
					entries.filter( ( entry ) => entry.isIntersecting ).forEach( ( entry ) => select( panels.indexOf( entry.target ) ) );
				},
				{ rootMargin: '-45% 0px -50% 0px' }
			);
			panels.forEach( ( panel ) => observer.observe( panel ) );
		}
	} );
} )();
