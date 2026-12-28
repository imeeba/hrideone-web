/**
 * The Round Table (component "rt" of the light template).
 *
 * - The parts of the page rise into view the first time they are scrolled to.
 * - The gallery becomes a row that moves one photo at a time, by itself and with two buttons; the photo in
 *   the middle is the one shown in full.
 * - Every link to #rt-ask opens the enquiry form as a dialog.
 */
( function () {
	var root = document.querySelector( '.lt' );
	if ( ! root || ! root.querySelector( '.lt-rt-menu' ) ) {
		return;
	}

	var still = window.matchMedia( '(prefers-reduced-motion: reduce)' ).matches;

	function all( selector, from ) {
		return Array.prototype.slice.call( ( from || root ).querySelectorAll( selector ) );
	}

	/* --- Parts rise into view ---------------------------------------------- */
	if ( ! still && 'IntersectionObserver' in window ) {
		var seen = new IntersectionObserver( function ( entries ) {
			entries.filter( function ( entry ) {
				return entry.isIntersecting;
			} ).sort( function ( a, b ) {
				return ( a.boundingClientRect.top - b.boundingClientRect.top ) || ( a.boundingClientRect.left - b.boundingClientRect.left );
			} ).forEach( function ( entry, index ) {
				var part = entry.target;
				part.style.transitionDelay = Math.min( index * 0.1, 0.4 ) + 's';
				part.classList.add( 'is-in' );
				setTimeout( function () {
					part.style.transitionDelay = '';
				}, 1600 );
				seen.unobserve( part );
			} );
		}, { rootMargin: '0px 0px -8% 0px', threshold: 0 } );
		// A row of cards rises card by card; everything else rises as it stands in its section.
		var rows = '.lt-rt-pain__traps, .lt-rt-how__steps, .lt-rt-sum, .lt-rt-framework__ways';
		all( 'section[class*="lt-rt-"]:not(.lt-rt-hero)' ).forEach( function ( section ) {
			var parts = [];
			Array.prototype.forEach.call( section.children, function ( child ) {
				if ( child.matches( rows ) ) {
					parts = parts.concat( all( '.hri-step', child ) );
				} else if ( ! child.matches( '.hri-course-runs, .wp-block-gallery, .lt-rt-gallery__bar' ) && child.getClientRects().length ) {
					parts.push( child );
				}
			} );
			parts.forEach( function ( part ) {
				part.classList.add( 'lt-rt-rise' );
				seen.observe( part );
			} );
		} );
	}

	/* --- Gallery ------------------------------------------------------------ */
	var track = root.querySelector( '.lt-rt-gallery .wp-block-gallery' );
	if ( track ) {
		var shots = all( 'figure', track );
		var count = shots.length;
		var copy = function ( shot ) {
			var twin = shot.cloneNode( true );
			twin.setAttribute( 'aria-hidden', 'true' );
			all( 'img', twin ).forEach( function ( img ) {
				img.alt = '';
			} );
			return twin;
		};
		// A copy of the row before and after it, so the row can go round without an end.
		shots.forEach( function ( shot ) {
			track.insertBefore( copy( shot ), shots[ 0 ] );
		} );
		shots.forEach( function ( shot ) {
			track.appendChild( copy( shot ) );
		} );
		var figures = all( 'figure', track );
		var bar = document.createElement( 'div' );
		bar.className = 'lt-rt-gallery__bar';
		bar.innerHTML = '<button type="button" class="lt-rt-gallery__prev" aria-label="รูปก่อนหน้า"></button>' +
			'<div class="lt-rt-gallery__dots" aria-hidden="true">' + new Array( count + 1 ).join( '<span></span>' ) + '</div>' +
			'<button type="button" class="lt-rt-gallery__next" aria-label="รูปถัดไป"></button>';
		track.parentNode.insertBefore( bar, track.nextSibling );
		var dots = all( 'span', bar );
		var at = count;
		var settle = 0;
		var timer = 0;
		var draw = function ( moving ) {
			track.classList.toggle( 'is-still', ! moving );
			track.style.setProperty( '--rt-at', at );
			figures.forEach( function ( figure, index ) {
				var away = Math.abs( index - at );
				figure.classList.toggle( 'is-on', away === 0 );
				figure.classList.toggle( 'is-near', away === 1 );
			} );
			dots.forEach( function ( dot, index ) {
				dot.classList.toggle( 'is-on', index === ( ( at % count ) + count ) % count );
			} );
		};
		var jump = function () {
			if ( at >= 2 * count ) {
				at -= count;
				draw( false );
				return true;
			}
			if ( at <= 0 ) {
				at += count;
				draw( false );
				return true;
			}
			return false;
		};
		var go = function ( step ) {
			clearTimeout( settle );
			if ( jump() ) {
				void track.offsetWidth;
			}
			at += step;
			draw( true );
			settle = setTimeout( jump, 750 );
		};
		var run = function () {
			clearInterval( timer );
			if ( ! still ) {
				timer = setInterval( function () {
					if ( ! document.hidden ) {
						go( 1 );
					}
				}, 3500 );
			}
		};
		track.classList.add( 'is-moving' );
		draw( false );
		run();
		bar.querySelector( '.lt-rt-gallery__prev' ).addEventListener( 'click', function () {
			go( -1 );
			run();
		} );
		bar.querySelector( '.lt-rt-gallery__next' ).addEventListener( 'click', function () {
			go( 1 );
			run();
		} );
	}

	/* --- Enquiry dialog ------------------------------------------------------ */
	var dialog = root.querySelector( '.lt-rt-form' );
	if ( dialog ) {
		var box = dialog.querySelector( '.lt-rt-form__box' );
		var close = document.createElement( 'button' );
		close.type = 'button';
		close.className = 'lt-rt-form__close';
		close.setAttribute( 'aria-label', 'ปิดฟอร์ม' );
		box.insertBefore( close, box.firstChild );
		dialog.setAttribute( 'role', 'dialog' );
		dialog.setAttribute( 'aria-modal', 'true' );
		var title = box.querySelector( 'h2' );
		if ( title ) {
			title.id = title.id || 'lt-rt-form-title';
			dialog.setAttribute( 'aria-labelledby', title.id );
		}
		var last = null;
		var inside = function () {
			return all( 'a, button, input:not([type=hidden]):not([tabindex="-1"]), textarea', dialog ).filter( function ( el ) {
				return el.offsetParent !== null;
			} );
		};
		var show = function ( opener ) {
			last = opener;
			dialog.classList.add( 'is-on' );
			document.documentElement.style.overflow = 'hidden';
			var first = dialog.querySelector( 'input:not([type=hidden]):not([tabindex="-1"]), textarea' ); // not the hidden spam trap
			if ( first ) {
				first.focus();
			}
		};
		var hide = function () {
			dialog.classList.remove( 'is-on' );
			document.documentElement.style.overflow = '';
			if ( last && last.focus ) {
				last.focus();
			}
		};
		document.addEventListener( 'click', function ( event ) {
			var opener = event.target.closest( 'a[href="#' + dialog.id + '"]' );
			if ( opener ) {
				event.preventDefault();
				show( opener );
			} else if ( event.target === dialog || event.target === close ) {
				hide();
			}
		} );
		document.addEventListener( 'keydown', function ( event ) {
			if ( ! dialog.classList.contains( 'is-on' ) ) {
				return;
			}
			if ( event.key === 'Escape' ) {
				hide();
				return;
			}
			if ( event.key === 'Tab' ) {
				var items = inside();
				var active = document.activeElement;
				if ( event.shiftKey && active === items[ 0 ] ) {
					event.preventDefault();
					items[ items.length - 1 ].focus();
				} else if ( ! event.shiftKey && active === items[ items.length - 1 ] ) {
					event.preventDefault();
					items[ 0 ].focus();
				}
			}
		} );
	}
}() );
