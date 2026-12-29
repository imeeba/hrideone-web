/**
 * Oxygen Leadership (component "ox" of the light template).
 *
 * - Bubbles rise behind the opening and the price; parts rise into place as they scroll into view.
 * - Two kinds of leader: two buttons switch the photo and the four answers.
 * - The five leads: a tab for each shows its three behaviours.
 * - Words of learners take turns, two at a time; the photos of the class pass by as an endless row.
 * - The early-bird line counts down to the day written in the price card ("สมัครภายใน 9 ม.ค. 2570")
 *   and goes away once that day has come.
 * - The floating buttons show once the opening is gone and hide over the closing band.
 * - Every link to #ox-ask opens the enquiry form as a dialog.
 */
( function () {
	var root = document.querySelector( '.lt' );
	var menu = root && root.querySelector( '.lt-ox-menu' );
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
		all( 'section[class*="lt-ox-"]:not(.lt-ox-hero) > :not(.lt-ox-class__row)' ).forEach( function ( part ) {
			part.classList.add( 'is-rise' );
			seen.observe( part );
		} );
	}

	// ---------- Bubbles ----------

	/** Bubbles behind the words of a section: [ left %, size px, seconds, delay ]. Decoration only. */
	function bubbles( section, list ) {
		if ( still || ! section ) {
			return;
		}
		var layer = document.createElement( 'div' );
		layer.className = 'lt-ox-bubbles';
		layer.setAttribute( 'aria-hidden', 'true' );
		list.forEach( function ( b ) {
			var one = document.createElement( 'i' );
			one.style.cssText = 'left:' + b[ 0 ] + '%;width:' + b[ 1 ] + 'px;height:' + b[ 1 ] + 'px;animation-duration:' + b[ 2 ] + 's;animation-delay:' + b[ 3 ] + 's';
			layer.appendChild( one );
		} );
		section.insertBefore( layer, section.firstChild );
	}

	var hero = root.querySelector( '.lt-ox-hero' );
	bubbles( hero, [ [ 8, 26, 14, 0 ], [ 22, 14, 10, 3 ], [ 48, 38, 18, 1 ], [ 63, 18, 12, 5 ], [ 80, 30, 16, 2 ], [ 92, 12, 9, 6 ] ] );
	bubbles( root.querySelector( '.lt-ox-price' ), [ [ 8, 26, 13, 0 ], [ 88, 34, 16, 3 ] ] );

	// ---------- Two kinds of leader ----------

	var mode = root.querySelector( '.lt-ox-mode' );
	if ( mode ) {
		var ways = buttons( '.lt-ox-mode__ways li' );
		var way = function ( index ) {
			press( ways, ways[ index ] );
			mode.classList.toggle( 'is-toxic-on', 0 === index );
			all( 'figure', mode ).forEach( function ( photo ) {
				photo.classList.add( 'is-in' ); // the photo that was hidden never met the screen
			} );
		};
		ways.forEach( function ( made, index ) {
			made.addEventListener( 'click', function () {
				way( index );
			} );
		} );
		if ( ways.length > 1 ) {
			mode.classList.add( 'is-ready' );
			press( ways, ways[ 1 ] );
		}
	}

	// ---------- Fifteen behaviours, three for each lead ----------

	var lists = all( '.lt-ox-acts__list' );
	var tabs = buttons( '.lt-ox-acts__tabs li' );
	var act = function ( index ) {
		press( tabs, tabs[ index ] );
		lists.forEach( function ( list, at ) {
			list.hidden = at !== index;
		} );
	};
	tabs.forEach( function ( tab, index ) {
		tab.addEventListener( 'click', function () {
			act( index );
		} );
	} );
	if ( tabs.length && tabs.length === lists.length ) {
		act( 0 );
	}

	// ---------- Dots, and things that take turns ----------

	function dots( name, count, holder ) {
		var row = document.createElement( 'div' );
		row.className = 'lt-ox-dots ' + name;
		row.setAttribute( 'aria-hidden', 'true' );
		for ( var i = 0; i < count; i++ ) {
			row.appendChild( document.createElement( 'i' ) );
		}
		holder.appendChild( row );
		return Array.prototype.slice.call( row.children );
	}

	function light( list, index ) {
		list.forEach( function ( item, at ) {
			item.classList.toggle( 'is-on', at === index );
		} );
	}

	/** Runs step() every so often, except while the pointer or the keyboard is on the part, or the tab is hidden. */
	function turns( part, step, every ) {
		if ( still ) {
			return;
		}
		window.setInterval( function () {
			if ( ! document.hidden && ! part.matches( ':hover, :focus-within' ) ) {
				step();
			}
		}, every );
	}

	// ---------- Words of learners, two at a time ----------

	var words = root.querySelector( '.lt-ox-result__voices' );
	if ( words ) {
		var voices = all( '.lt-ox-voice', words );
		var marks = dots( 'lt-ox-result__dots', voices.length, words );
		var first = 0;
		var say = function () {
			voices.forEach( function ( voice, at ) {
				voice.classList.toggle( 'is-on', at === first || at === ( first + 1 ) % voices.length );
			} );
			light( marks, first );
		};
		words.classList.add( 'is-ready' );
		say();
		turns( words, function () {
			first = ( first + 1 ) % voices.length;
			say();
		}, 5000 );
	}

	// ---------- Photos of the class: an endless row ----------

	var room = root.querySelector( '.lt-ox-class' );
	var row = room && room.querySelector( '.lt-ox-class__row' );
	if ( row && row.children.length > 1 ) {
		var count = row.children.length;
		var photos = Array.prototype.slice.call( row.children );
		// One copy of the row before and one after, so there is always a photo on both sides.
		[ 0, 1 ].forEach( function ( after ) {
			photos.forEach( function ( photo ) {
				var copy = photo.cloneNode( true );
				copy.setAttribute( 'aria-hidden', 'true' );
				row.insertBefore( copy, after ? null : photos[ 0 ] );
			} );
		} );
		var steps = document.createElement( 'div' );
		var back = button( '', 'รูปก่อนหน้า' );
		var next = button( '', 'รูปถัดไป' );
		steps.className = 'lt-ox-class__steps';
		steps.appendChild( back );
		var points = dots( '', count, steps );
		steps.appendChild( next );
		room.appendChild( steps );

		var at = count;
		var settle = 0;
		var draw = function () {
			row.style.setProperty( '--at', at );
			Array.prototype.forEach.call( row.children, function ( photo, index ) {
				photo.classList.toggle( 'is-on', index === at );
				photo.classList.toggle( 'is-near', 1 === Math.abs( index - at ) );
			} );
			light( points, at % count );
		};
		var jump = function ( to ) {
			room.classList.add( 'is-still' );
			at = to;
			draw();
			void row.offsetWidth; // take the new place before movement is allowed again
			room.classList.remove( 'is-still' );
		};
		var go = function ( by ) {
			window.clearTimeout( settle );
			if ( at < count || at >= 2 * count ) {
				jump( count + at % count );
			}
			at += by;
			draw();
			settle = window.setTimeout( function () {
				if ( at < count || at >= 2 * count ) {
					jump( count + at % count );
				}
			}, 760 );
		};
		back.addEventListener( 'click', function () {
			go( -1 );
		} );
		next.addEventListener( 'click', function () {
			go( 1 );
		} );
		// "hold": stand at the first photo (used by the picture check, scripts/parity).
		room.addEventListener( 'hold', function () {
			window.clearTimeout( settle );
			jump( count );
		} );
		jump( count );
		turns( room, function () {
			go( 1 );
		}, 3500 );
	}

	// ---------- Early-bird countdown ----------

	var left = root.querySelector( '.lt-ox-price__left' );
	var until = root.querySelector( '.lt-ox-price__until' );
	var months = [ 'ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.' ];
	if ( left && until ) {
		var found = /(\d{1,2})\s*(\S+?)\s*(\d{4})/.exec( until.textContent );
		var month = found ? months.indexOf( found[ 2 ] ) : -1;
		var clock = left.querySelector( 'strong' );
		// As on the live page, the clock runs out as that day begins in Bangkok (UTC+7).
		var end = month < 0 ? 0 : Date.UTC( parseInt( found[ 3 ], 10 ) - 543, month, parseInt( found[ 1 ], 10 ), -7 );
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

	var fabs = root.querySelector( '.lt-ox-fabs' );
	var closing = root.querySelector( '.lt-ox-closing' );
	if ( fabs && hero ) {
		var place = function () {
			var past = hero.getBoundingClientRect().bottom < 60;
			var end = closing && closing.getBoundingClientRect().top < window.innerHeight * 0.9;
			fabs.classList.toggle( 'is-on', past && ! end );
		};
		window.addEventListener( 'scroll', place, { passive: true } );
		window.addEventListener( 'resize', place );
		place();
	}

	// ---------- Enquiry dialog ----------

	var dialog = root.querySelector( '.lt-ox-form' );
	if ( dialog ) {
		var box = dialog.querySelector( '.lt-ox-form__box' );
		var close = button( 'lt-ox-form__close', 'ปิดฟอร์ม' );
		box.insertBefore( close, box.firstChild );
		dialog.setAttribute( 'role', 'dialog' );
		dialog.setAttribute( 'aria-modal', 'true' );
		var title = box.querySelector( 'h2' );
		if ( title ) {
			title.id = title.id || 'lt-ox-form-title';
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
