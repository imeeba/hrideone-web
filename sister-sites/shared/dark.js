/**
 * Shared behaviour of ONE7AI and TEN X. Edit sister-sites/shared/dark.js, then run sister-sites/scripts/build.sh.
 * window.dk holds the helpers a site's own script uses.
 */
window.dk = ( () => {
	const all = ( selector, root = document ) => [ ...root.querySelectorAll( selector ) ];
	const still = matchMedia( '(prefers-reduced-motion:reduce)' ).matches;
	document.documentElement.classList.add( 'dk-js' );

	// Blocks rise once, when an eighth of them is on screen; "dk-seen" tells the site's script.
	const seen = new IntersectionObserver( ( entries ) => entries.forEach( ( { isIntersecting, target } ) => {
		if ( isIntersecting ) {
			target.classList.add( 'is-in' );
			target.dispatchEvent( new Event( 'dk-seen' ) );
			seen.unobserve( target );
		}
	} ), { threshold: 0.12 } );
	all( '.dk-rise' ).forEach( ( block ) => seen.observe( block ) );

	// The floating button shows after the first button has scrolled away and until the contact section.
	const first = document.querySelector( '[class*="-hero"] .dk-buttons' );
	const last = document.getElementById( 'contact' );
	const float = document.querySelector( '.dk-float' );
	if ( first && last && float ) {
		const place = () => float.classList.toggle( 'is-on', first.getBoundingClientRect().bottom < 0 && last.getBoundingClientRect().top > innerHeight * 0.75 );
		addEventListener( 'scroll', place, { passive: true } );
		place();
	}

	// A block that acts as a button for mouse, touch and keyboard.
	const press = ( block, act ) => {
		block.setAttribute( 'role', 'button' );
		block.tabIndex = 0;
		block.addEventListener( 'click', act );
		block.addEventListener( 'keydown', ( event ) => {
			if ( event.target === block && ( event.key === 'Enter' || event.key === ' ' ) ) {
				event.preventDefault();
				act();
			}
		} );
	};

	// A list of options where one is always chosen; show( place, option ) changes the picture beside it.
	const choose = ( options, show, start = 0, state = 'aria-expanded' ) => {
		const pick = ( place ) => {
			options.forEach( ( option, i ) => {
				option.classList.toggle( 'is-on', i === place );
				option.setAttribute( state, i === place );
			} );
			show( place, options[ place ] );
		};
		options.forEach( ( option, i ) => press( option, () => pick( i ) ) );
		if ( options.length ) {
			pick( start );
		}
		return pick;
	};

	// Draws on a canvas, and keeps moving only while it is on screen.
	const stage = ( canvas, draw ) => {
		if ( ! canvas ) {
			return;
		}
		const pen = canvas.getContext( '2d' );
		let on = false;
		let time = 0;
		let width;
		let height;
		const size = () => {
			width = canvas.clientWidth;
			height = canvas.clientHeight;
			if ( ! width ) {
				return;
			}
			const dense = Math.min( 2, devicePixelRatio );
			canvas.width = width * dense;
			canvas.height = height * dense;
			pen.setTransform( dense, 0, 0, dense, 0, 0 );
			draw( pen, width, height, time );
		};
		const loop = () => {
			if ( ! on ) {
				return;
			}
			time += 1 / 60;
			if ( width ) {
				draw( pen, width, height, time );
			}
			requestAnimationFrame( loop );
		};
		new IntersectionObserver( ( [ entry ] ) => {
			const was = on;
			on = entry.isIntersecting && ! still;
			if ( on && ! was ) {
				loop();
			}
		} ).observe( canvas );
		addEventListener( 'resize', size );
		size();
	};

	return { all, still, seen, press, choose, stage };
} )();
