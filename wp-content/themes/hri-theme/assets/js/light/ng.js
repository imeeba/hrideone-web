/**
 * Negotiation Mastery (component "ng" of the light template).
 *
 * - Parts rise into place as they scroll into view.
 * - The quiz: the three answers become buttons; a click shows the result of that answer and fills its bars.
 * - Split the cake / grow the cake: two buttons switch the four cases and the result between the two ways.
 * - The early-bird line counts down to the end of the day written in the price card ("สมัครภายใน 25 ธ.ค. 2569")
 *   and goes away once that day is over.
 * - The floating buttons show once the opening is gone and hide over the closing band.
 * - Every link to #ng-ask opens the enquiry form as a dialog.
 */
( function () {
	var root = document.querySelector( '.lt' );
	var menu = root && root.querySelector( '.lt-ng-menu' );
	if ( ! menu ) {
		return;
	}
	var still = window.matchMedia( '(prefers-reduced-motion: reduce)' ).matches;

	function all( selector, from ) {
		return Array.prototype.slice.call( ( from || root ).querySelectorAll( selector ) );
	}

	function button( name, label ) {
		var element = document.createElement( 'button' );
		element.type = 'button';
		if ( name ) {
			element.className = name;
		}
		if ( label ) {
			element.setAttribute( 'aria-label', label );
		}
		return element;
	}

	/** Turn the items of a list into buttons that keep the words of the item. */
	function buttons( selector ) {
		return all( selector ).map( function ( item ) {
			var made = button();
			while ( item.firstChild ) {
				made.appendChild( item.firstChild );
			}
			made.setAttribute( 'aria-pressed', 'false' );
			item.appendChild( made );
			return made;
		} );
	}

	function press( list, chosen ) {
		list.forEach( function ( item ) {
			item.setAttribute( 'aria-pressed', item === chosen ? 'true' : 'false' );
		} );
	}

	// ---------- Rise into view ----------

	if ( ! still && 'IntersectionObserver' in window ) {
		var seen = new IntersectionObserver( function ( entries ) {
			entries.forEach( function ( entry ) {
				if ( entry.isIntersecting ) {
					entry.target.classList.add( 'is-in' );
					seen.unobserve( entry.target );
				}
			} );
		}, { rootMargin: '0px 0px -8% 0px' } );
		all( 'section[class*="lt-ng-"]:not(.lt-ng-hero) > *' ).forEach( function ( part ) {
			part.classList.add( 'is-rise' );
			seen.observe( part );
		} );
	}

	// ---------- The quiz ----------

	var quiz = root.querySelector( '.lt-ng-quiz' );
	if ( quiz ) {
		var results = all( '.lt-ng-result', quiz );
		var answers = buttons( '.lt-ng-quiz__options li' );
		quiz.classList.add( 'is-ready' );
		quiz.setAttribute( 'aria-live', 'polite' );
		answers.forEach( function ( answer, index ) {
			answer.addEventListener( 'click', function () {
				press( answers, answer );
				results.forEach( function ( result, at ) {
					result.classList.remove( 'is-on' );
					result.hidden = at !== index;
				} );
				// One frame later, so the bars grow from nothing.
				window.requestAnimationFrame( function () {
					window.requestAnimationFrame( function () {
						results[ index ].classList.add( 'is-on' );
					} );
				} );
				quiz.classList.add( 'is-answered' );
			} );
		} );
		results.forEach( function ( result ) {
			result.hidden = true;
		} );
	}

	// ---------- Split the cake / grow the cake ----------

	var cake = root.querySelector( '.lt-ng-cake' );
	if ( cake ) {
		var ways = buttons( '.lt-ng-cake__modes li' );
		var way = function ( index ) {
			press( ways, ways[ index ] );
			cake.classList.toggle( 'is-split', 0 === index );
			// The row that was hidden until now never met the screen: show it as arrived.
			all( '.lt-ng-cake__end', cake ).forEach( function ( row ) {
				row.classList.add( 'is-in' );
			} );
		};
		ways.forEach( function ( made, index ) {
			made.addEventListener( 'click', function () {
				way( index );
			} );
		} );
		if ( ways.length > 1 ) {
			way( 1 );
		}
	}

	// ---------- Early-bird countdown ----------

	var left = root.querySelector( '.lt-ng-price__left' );
	var until = root.querySelector( '.lt-ng-price__until' );
	var months = [ 'ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.' ];
	if ( left && until ) {
		var found = /(\d{1,2})\s*(\S+?)\s*(\d{4})/.exec( until.textContent );
		var month = found ? months.indexOf( found[ 2 ] ) : -1;
		var clock = left.querySelector( 'strong' );
		// The day ends at midnight in Bangkok (UTC+7), whatever the visitor's own clock says.
		var end = month < 0 ? 0 : Date.UTC( parseInt( found[ 3 ], 10 ) - 543, month, parseInt( found[ 1 ], 10 ) + 1, -7 );
		var two = function ( n ) {
			return ( n < 10 ? '0' : '' ) + n;
		};
		var tick = function () {
			var rest = end - Date.now();
			if ( rest <= 0 ) {
				left.hidden = true;
				return;
			}
			clock.textContent = Math.floor( rest / 864e5 ) + ' วัน ' + two( Math.floor( rest / 36e5 ) % 24 ) + ':' + two( Math.floor( rest / 6e4 ) % 60 ) + ' ชม.';
			window.setTimeout( tick, 30000 );
		};
		if ( clock ) {
			tick();
		}
	}

	// ---------- Floating buttons ----------

	var fabs = root.querySelector( '.lt-ng-fabs' );
	var hero = root.querySelector( '.lt-ng-hero' );
	var closing = root.querySelector( '.lt-ng-closing' );
	if ( fabs && hero ) {
		var place = function () {
			var past = hero.getBoundingClientRect().bottom < 0;
			var end = closing && closing.getBoundingClientRect().top < window.innerHeight;
			fabs.classList.toggle( 'is-on', past && ! end );
		};
		window.addEventListener( 'scroll', place, { passive: true } );
		window.addEventListener( 'resize', place );
		place();
	}

	// ---------- Enquiry dialog ----------

	var dialog = root.querySelector( '.lt-ng-form' );
	if ( dialog ) {
		var box = dialog.querySelector( '.lt-ng-form__box' );
		var close = button( 'lt-ng-form__close', 'ปิดฟอร์ม' );
		box.insertBefore( close, box.firstChild );
		dialog.setAttribute( 'role', 'dialog' );
		dialog.setAttribute( 'aria-modal', 'true' );
		var title = box.querySelector( 'h2' );
		if ( title ) {
			title.id = title.id || 'lt-ng-form-title';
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
			if ( 'Escape' === event.key ) {
				hide();
				return;
			}
			if ( 'Tab' === event.key ) {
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
