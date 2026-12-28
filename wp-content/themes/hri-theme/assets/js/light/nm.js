/**
 * The New Manager (component "nm" of the light template).
 *
 * - Star Player / Multiplier: the two modes become buttons that redraw the picture beside them.
 * - The challenge: a card turns over on a click and shows the way out; its link leads to the seven days.
 * - Outcomes: a quarter of the square picks its card.
 * - LEADER, the seven days: a strip of letters and a bar of days mark the day in view and scroll to a day.
 *   The bar stays on screen under the page menu.
 * - Speakers: a click on a speaker shows the story below the row.
 * - The floating button shows once the opening's buttons are gone and hides over the closing band.
 * - On a phone the picture of the modes holds still while the page scrolls through its two steps, the cards
 *   turn as they pass and the outcomes are all listed under the square. Tapping then scrolls to the step.
 */
( function () {
	var root = document.querySelector( '.lt' );
	var menu = root && root.querySelector( '.lt-nm-menu' );
	if ( ! menu ) {
		return;
	}
	var phone = window.innerWidth <= 767;
	var still = window.matchMedia( '(prefers-reduced-motion: reduce)' ).matches;
	var watchers = [];

	function all( selector, from ) {
		return Array.prototype.slice.call( ( from || root ).querySelectorAll( selector ) );
	}

	function make( tag, name, text ) {
		var element = document.createElement( tag );
		if ( name ) {
			element.className = name;
		}
		if ( text ) {
			element.textContent = text;
		}
		if ( 'button' === tag ) {
			element.type = 'button';
		}
		return element;
	}

	/** Bottom edge of the page menu: where a part that stays on screen may start. */
	function under() {
		return ( parseFloat( getComputedStyle( menu ).top ) || 0 ) + menu.getBoundingClientRect().height;
	}

	// ---------- Star Player / Multiplier ----------

	var view = root.querySelector( '.lt-nm-shift__view' );
	var caption = view && view.querySelector( ':scope > p' );
	var names = [];
	var modes = all( '.lt-nm-shift__modes li' ).map( function ( item ) {
		var button = make( 'button', '', item.textContent );
		names.push( item.textContent.replace( /\s*Mode\s*$/i, '' ) );
		item.textContent = '';
		item.appendChild( button );
		return button;
	} );

	function mode( m ) {
		modes.forEach( function ( button, i ) {
			button.classList.toggle( 'is-on', i === m );
			button.setAttribute( 'aria-pressed', i === m ? 'true' : 'false' );
		} );
		if ( ! view ) {
			return;
		}
		view.classList.toggle( 'is-multiplier', m === 1 );
		if ( caption && view.dataset.captions ) {
			caption.textContent = view.dataset.captions.split( '|' )[ m ];
		}
		var core = view.querySelector( '#nmmb' );
		if ( core ) {
			core.setAttribute( 'r', m ? 18 : 26 );
		}
	}

	if ( view && caption ) {
		// The caption names the mode in view: the first name is in the page, the second is the other mode's.
		view.dataset.captions = caption.textContent + '|' + ( names[ 1 ] || caption.textContent );
	}
	mode( 0 );

	/**
	 * Holds a block still while the page scrolls through `count` steps (phone only).
	 *
	 * @param {Object} o block; count; on(k): show step k.
	 * @return {Object} The same object with go(k): scroll to step k.
	 */
	function pin( o ) {
		var wrap = null;
		var now = -1;
		var block = o.block;
		o.setup = function () {
			if ( wrap ) {
				wrap.parentNode.insertBefore( block, wrap );
				wrap.remove();
				block.style.position = block.style.top = block.style.zIndex = '';
				wrap = null;
			}
			now = -1;
			if ( ! block ) {
				return;
			}
			var top = under();
			var room = window.innerHeight - top;
			var height = block.getBoundingClientRect().height;
			wrap = make( 'div', 'lt-nm-pin' );
			block.parentNode.insertBefore( wrap, block );
			wrap.appendChild( block );
			o.step = Math.round( window.innerHeight * 0.55 );
			o.fits = ! still && height <= room - 12;
			if ( o.fits ) {
				wrap.style.height = Math.round( height + o.count * o.step ) + 'px';
				block.style.position = 'sticky';
				block.style.zIndex = '1';
				block.style.top = Math.round( top + Math.max( 0, ( room - height ) / 2 ) ) + 'px';
			}
		};
		o.update = function () {
			if ( ! wrap ) {
				return;
			}
			var box = wrap.getBoundingClientRect();
			var k = o.fits
				? Math.floor( ( parseFloat( block.style.top ) - box.top ) / o.step + 0.001 )
				: Math.floor( ( window.innerHeight * 0.55 - box.top ) / ( box.height / o.count ) );
			k = Math.max( 0, Math.min( o.count - 1, k ) );
			if ( k !== now ) {
				now = k;
				o.on( k );
			}
		};
		o.go = function ( k ) {
			if ( ! wrap ) {
				o.on( k );
				return;
			}
			var box = wrap.getBoundingClientRect();
			var y = o.fits
				? box.top + window.scrollY - parseFloat( block.style.top ) + k * o.step + o.step * 0.3
				: box.top + window.scrollY - window.innerHeight * 0.55 + ( k + 0.3 ) * box.height / o.count;
			window.scrollTo( { top: y, behavior: 'smooth' } );
		};
		watchers.push( o );
		return o;
	}

	if ( phone && view ) {
		var modePin = pin( { block: view, count: 2, on: mode } );
		modes.forEach( function ( button, i ) {
			button.addEventListener( 'click', function () {
				modePin.go( i );
			} );
		} );
	} else {
		modes.forEach( function ( button, i ) {
			button.addEventListener( 'click', function () {
				mode( i );
			} );
		} );
	}

	// ---------- The challenge ----------

	var pain = root.querySelector( '.lt-nm-pain' );
	var cards = all( '.lt-nm-card' );
	var leader = root.querySelector( '.lt-nm-leader' );

	if ( pain ) {
		pain.classList.add( 'is-live' );
		cards.forEach( function ( card ) {
			card.tabIndex = 0;
			card.setAttribute( 'role', 'button' );
			card.setAttribute( 'aria-pressed', 'false' );
			function turn() {
				card.setAttribute( 'aria-pressed', card.classList.toggle( 'is-on' ) ? 'true' : 'false' );
			}
			card.addEventListener( 'click', function ( event ) {
				if ( ! event.target.closest( 'a' ) ) {
					turn();
				}
			} );
			card.addEventListener( 'keydown', function ( event ) {
				if ( event.target === card && ( 'Enter' === event.key || ' ' === event.key ) ) {
					event.preventDefault();
					turn();
				}
			} );
		} );
		all( '.lt-nm-card__go a' ).forEach( function ( link ) {
			link.addEventListener( 'click', function ( event ) {
				if ( ! leader ) {
					return;
				}
				event.preventDefault();
				window.scrollTo( { top: leader.getBoundingClientRect().top + window.scrollY - 90, behavior: 'smooth' } );
			} );
		} );
		// Up to a tablet's width the cards turn by themselves as they pass.
		watchers.push( {
			setup: function () {},
			update: function () {
				if ( ! phone || window.innerWidth >= 1025 ) {
					return;
				}
				var line = window.innerHeight * 0.6;
				cards.forEach( function ( card ) {
					var on = card.getBoundingClientRect().top < line;
					card.classList.toggle( 'is-on', on );
					card.setAttribute( 'aria-pressed', on ? 'true' : 'false' );
				} );
			},
		} );
	}

	// ---------- Outcomes ----------

	var out = root.querySelector( '.lt-nm-out' );
	var outcomes = all( '.lt-nm-outcome' );
	var picks = all( '.lt-nm-out__picks li' );
	var seen = -1;

	function outcome( k ) {
		picks.forEach( function ( pick, i ) {
			pick.classList.toggle( 'is-on', i === k );
			pick.firstChild.setAttribute( 'aria-pressed', i === k ? 'true' : 'false' );
		} );
		outcomes.forEach( function ( card, i ) {
			card.classList.toggle( 'is-on', i === k );
		} );
	}

	if ( out && picks.length ) {
		picks.forEach( function ( pick, i ) {
			var button = make( 'button' );
			var name = make( 'span' );
			all( ':scope > strong', pick ).forEach( function ( number ) {
				button.appendChild( number );
			} );
			while ( pick.firstChild ) {
				name.appendChild( pick.firstChild );
			}
			button.appendChild( name );
			pick.appendChild( button );
			button.addEventListener( 'click', function () {
				if ( phone && outcomes[ i ] ) {
					window.scrollTo( { top: outcomes[ i ].getBoundingClientRect().top + window.scrollY - window.innerHeight * 0.45, behavior: 'smooth' } );
				} else {
					outcome( i );
				}
			} );
		} );
		out.classList.add( 'is-live' );
		outcome( 0 );
		if ( phone ) {
			// The square and its middle stay on screen together while the cards pass under them.
			var ring = make( 'div', 'lt-nm-out__ring' );
			var list = out.querySelector( '.lt-nm-out__picks' );
			var hub = out.querySelector( '.lt-nm-out__hub' );
			out.insertBefore( ring, list );
			ring.appendChild( list );
			if ( hub ) {
				ring.appendChild( hub );
			}
			out.classList.add( 'is-stack' );
			watchers.push( {
				setup: function () {
					var back = getComputedStyle( out ).backgroundColor;
					ring.style.top = under() + 'px';
					ring.style.backgroundColor = back;
					ring.style.boxShadow = '0 0 0 100vmax ' + back;
				},
				update: function () {
					var line = window.innerHeight * 0.5;
					var k = 0;
					outcomes.forEach( function ( card, i ) {
						if ( card.getBoundingClientRect().top <= line ) {
							k = i;
						}
					} );
					if ( k !== seen ) {
						seen = k;
						outcome( k );
					}
				},
			} );
		}
	}

	// ---------- LEADER, the seven days ----------

	var days = all( '.lt-nm-day' );
	var letters = [];
	var tabs = [];
	var bar = null;
	var rail = null;
	var day = -1;

	function showDay( k ) {
		[ letters, tabs ].forEach( function ( set ) {
			set.forEach( function ( button, i ) {
				button.classList.toggle( 'is-on', i === k );
				button.classList.toggle( 'is-done', i < k );
			} );
		} );
		var done = ( ( k + 1 ) / days.length * 100 ) + '%';
		rail.firstChild.style.width = done;
		bar.lastChild.firstChild.style.width = done;
	}

	function toDay( k ) {
		var y = days[ k ].getBoundingClientRect().top + window.scrollY - bar.getBoundingClientRect().height - under() - 12;
		window.scrollTo( { top: y, behavior: 'smooth' } );
	}

	if ( leader && days.length ) {
		var strip = make( 'div', 'lt-nm-leader__letters' );
		rail = make( 'div', 'lt-nm-leader__rail' );
		rail.appendChild( make( 'i' ) );
		bar = make( 'div', 'lt-nm-leader__days' );
		days.forEach( function ( card, i ) {
			// "DAY 1 · L": the day and its letter. The last day has no letter and gets a star.
			var label = ( card.querySelector( '.lt-nm-day__no' ) || card ).textContent.split( '·' );
			var title = card.querySelector( 'h3' );
			var name = label[ 0 ].trim() || 'DAY ' + ( i + 1 );
			var letter = make( 'button' );
			var sign = make( 'b', '', ( label[ 1 ] || '' ).trim() );
			if ( ! sign.textContent ) {
				sign.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M11.525 2.295a.53.53 0 0 1 .95 0l2.31 4.679a2.12 2.12 0 0 0 1.595 1.16l5.166.756a.53.53 0 0 1 .294.904l-3.736 3.638a2.12 2.12 0 0 0-.611 1.878l.882 5.14a.53.53 0 0 1-.771.56l-4.618-2.428a2.12 2.12 0 0 0-1.973 0L6.396 21.01a.53.53 0 0 1-.77-.56l.881-5.139a2.12 2.12 0 0 0-.611-1.879L2.16 9.795a.53.53 0 0 1 .294-.906l5.165-.755a2.12 2.12 0 0 0 1.597-1.16z"/></svg>';
			}
			letter.appendChild( make( 'i', '', name ) );
			letter.appendChild( sign );
			letter.appendChild( make( 'span', '', title ? title.textContent : '' ) );
			strip.appendChild( letter );
			letters.push( letter );
			var tab = make( 'button', '', name );
			bar.appendChild( tab );
			tabs.push( tab );
			[ letter, tab ].forEach( function ( button ) {
				button.addEventListener( 'click', function () {
					toDay( i );
				} );
			} );
		} );
		bar.appendChild( make( 'div' ) ).appendChild( make( 'i' ) );
		leader.insertBefore( strip, days[ 0 ] );
		leader.insertBefore( rail, days[ 0 ] );
		leader.insertBefore( bar, days[ 0 ] );
		watchers.push( {
			setup: function () {
				bar.style.top = under() + 'px';
			},
			update: function () {
				var line = bar.getBoundingClientRect().bottom + window.innerHeight * 0.3;
				var k = 0;
				days.forEach( function ( card, i ) {
					if ( card.getBoundingClientRect().top <= line ) {
						k = i;
					}
				} );
				if ( k !== day ) {
					day = k;
					showDay( k );
				}
			},
		} );
		// On a phone the bar scrolls sideways: keep the chosen day in view and drop the fade at the end.
		new MutationObserver( function () {
			var on = bar.querySelector( '.is-on' );
			if ( on && bar.scrollWidth > bar.clientWidth ) {
				bar.scrollTo( { left: on.offsetLeft - ( bar.clientWidth - on.offsetWidth ) / 2, behavior: 'smooth' } );
			}
		} ).observe( bar, { subtree: true, attributes: true, attributeFilter: [ 'class' ] } );
		bar.addEventListener( 'scroll', function () {
			bar.classList.toggle( 'is-end', bar.scrollLeft + bar.clientWidth >= bar.scrollWidth - 4 );
		}, { passive: true } );
		// A day's drawing draws itself again when the day comes into view.
		if ( ! still && 'IntersectionObserver' in window ) {
			var drawn = new IntersectionObserver( function ( entries ) {
				entries.forEach( function ( entry ) {
					if ( entry.isIntersecting ) {
						var drawing = entry.target.querySelector( '.lt-nm-day__sign svg' );
						if ( drawing ) {
							drawing.replaceWith( drawing.cloneNode( true ) );
						}
						drawn.unobserve( entry.target );
					}
				} );
			}, { threshold: 0.25 } );
			days.forEach( function ( card ) {
				drawn.observe( card );
			} );
		}
	}

	// ---------- Speakers ----------

	var team = root.querySelector( '.lt-nm-speakers' );
	var speakers = all( '.lt-nm-speaker' );

	if ( team && speakers.length ) {
		var bio = make( 'div', 'lt-nm-speakers__bio' );
		bio.setAttribute( 'aria-live', 'polite' );
		var who = bio.appendChild( make( 'div' ) );
		var person = who.appendChild( make( 'b' ) );
		var role = who.appendChild( make( 'i' ) );
		var story = bio.appendChild( make( 'p' ) );
		speakers[ speakers.length - 1 ].after( bio );
		var speaker = function ( k ) {
			speakers.forEach( function ( card, i ) {
				card.classList.toggle( 'is-on', i === k );
				card.setAttribute( 'aria-pressed', i === k ? 'true' : 'false' );
			} );
			var card = speakers[ k ];
			var title = card.querySelector( 'h3' );
			var job = card.querySelector( '.lt-nm-speaker__role' );
			var text = job && job.nextElementSibling;
			person.textContent = title ? title.textContent : '';
			role.textContent = job ? job.textContent : '';
			story.innerHTML = text ? text.innerHTML : '';
		};
		speakers.forEach( function ( card, i ) {
			card.tabIndex = 0;
			card.setAttribute( 'role', 'button' );
			card.addEventListener( 'click', function () {
				speaker( i );
			} );
			card.addEventListener( 'keydown', function ( event ) {
				if ( 'Enter' === event.key || ' ' === event.key ) {
					event.preventDefault();
					speaker( i );
				}
			} );
		} );
		team.classList.add( 'is-live' );
		speaker( 0 );
	}

	// ---------- Floating button and the menu's button ----------

	var fab = root.querySelector( '.lt-nm-fab' );
	var first = root.querySelector( '.lt-nm-hero .wp-block-buttons' );
	var closing = root.querySelector( '.lt-nm-closing' );
	watchers.push( {
		setup: function () {},
		update: function () {
			var past = first ? first.getBoundingClientRect().bottom < 0 : window.scrollY > window.innerHeight;
			var box = closing ? closing.getBoundingClientRect() : null;
			var end = !! box && box.top < window.innerHeight && box.bottom > 0;
			if ( fab ) {
				fab.classList.toggle( 'is-on', past && ! end );
			}
			menu.classList.toggle( 'is-end', end );
		},
	} );

	// ---------- One scroll listener for everything ----------

	var waiting = 0;

	function update() {
		waiting = 0;
		watchers.forEach( function ( watcher ) {
			watcher.update();
		} );
	}

	function start() {
		watchers.forEach( function ( watcher ) {
			watcher.setup();
		} );
		update();
	}

	window.addEventListener( 'scroll', function () {
		if ( ! waiting ) {
			waiting = window.requestAnimationFrame( update );
		}
	}, { passive: true } );

	var width = window.innerWidth;
	var timer = 0;
	window.addEventListener( 'resize', function () {
		clearTimeout( timer );
		timer = setTimeout( function () {
			if ( Math.abs( window.innerWidth - width ) < 2 && phone ) {
				return;
			}
			width = window.innerWidth;
			start();
		}, 250 );
	} );

	if ( document.readyState === 'complete' ) {
		setTimeout( start, 250 );
	} else {
		window.addEventListener( 'load', function () {
			setTimeout( start, 250 );
		} );
	}
} )();
