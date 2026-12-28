/**
 * The Next Director (component "nd" of the light template).
 *
 * - Manager / Director: the two modes become buttons that redraw the picture beside them.
 * - The challenge: one item is open at a time and its picture shows; pointing at an item or clicking it picks it.
 * - Outcomes: a node of the ring picks its card.
 * - The six days: a bar of days stays on screen under the page menu, marks the day in view and scrolls to a day.
 * - The floating button shows once the opening's buttons are gone and hides over the closing band.
 * - On a phone the picture of the modes and the list of challenges hold still while the page scrolls through
 *   their steps, and the outcomes are all listed under the ring. Tapping then scrolls to the step.
 */
( function () {
	var root = document.querySelector( '.lt' );
	var menu = root && root.querySelector( '.lt-nd-menu' );
	if ( ! menu ) {
		return;
	}

	var phone = window.innerWidth <= 767;
	var still = window.matchMedia( '(prefers-reduced-motion: reduce)' ).matches;
	var watchers = [];

	function all( selector, from ) {
		return Array.prototype.slice.call( ( from || root ).querySelectorAll( selector ) );
	}

	/** Bottom edge of the page menu: where a part that stays on screen may start. */
	function under() {
		return ( parseFloat( getComputedStyle( menu ).top ) || 0 ) + menu.getBoundingClientRect().height;
	}

	/**
	 * Holds a block still while the page scrolls through `count` steps (phone only).
	 *
	 * @param {Object} o pick(): the block; count; on(k): show step k.
	 * @return {Object} The same object with go(k): scroll to step k.
	 */
	function pin( o ) {
		var wrap = null;
		var block = null;
		var now = -1;

		o.setup = function () {
			if ( wrap ) {
				wrap.parentNode.insertBefore( block, wrap );
				wrap.remove();
				block.style.position = block.style.top = block.style.zIndex = '';
				wrap = null;
			}
			now = -1;
			block = o.pick();
			if ( ! block ) {
				return;
			}
			var top = under();
			var room = window.innerHeight - top;
			var height = block.getBoundingClientRect().height;
			wrap = document.createElement( 'div' );
			wrap.className = 'lt-nd-pin';
			// The wrapper takes the block's place in its parent's grid.
			wrap.style.gridColumn = getComputedStyle( block ).gridColumnStart + ' / ' + getComputedStyle( block ).gridColumnEnd;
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

	// ---------- Manager / Director ----------
	var view = root.querySelector( '.lt-nd-shift__view' );
	var modes = all( '.lt-nd-shift__modes li' ).map( function ( item ) {
		var button = document.createElement( 'button' );
		button.type = 'button';
		button.textContent = item.textContent;
		item.textContent = '';
		item.appendChild( button );
		return button;
	} );

	function mode( m ) {
		modes.forEach( function ( button, i ) {
			button.classList.toggle( 'is-on', i === m );
			button.setAttribute( 'aria-pressed', i === m ? 'true' : 'false' );
		} );
		if ( view ) {
			view.classList.toggle( 'is-director', m === 1 );
		}
	}
	mode( 0 );

	// ---------- The challenge ----------
	var pain = root.querySelector( '.lt-nd-pain' );
	var pains = all( '.lt-nd-pain details' );
	var shots = all( '.lt-nd-pain__views figure' );

	function challenge( k ) {
		pains.forEach( function ( item, i ) {
			item.classList.toggle( 'is-on', i === k );
		} );
		shots.forEach( function ( shot, i ) {
			shot.classList.toggle( 'is-on', i === k );
		} );
	}

	if ( pain ) {
		pain.classList.add( 'is-live' );
		pains.forEach( function ( item ) {
			// Open for the browser, so a search in the page finds the text; the styles fold what is not chosen.
			item.open = true;
			item.removeAttribute( 'name' );
		} );
		challenge( 0 );
	}

	// ---------- Outcomes ----------
	var out = root.querySelector( '.lt-nd-out' );
	var ring = root.querySelector( '.lt-nd-ring' );
	var cards = all( '.lt-nd-outcome' );
	var nodes = ring ? all( '.nd', ring ) : [];
	var spokes = ring ? all( '.sp', ring ) : [];

	function outcome( k ) {
		nodes.forEach( function ( node, i ) {
			node.classList.toggle( 'on', i === k );
		} );
		spokes.forEach( function ( spoke, i ) {
			spoke.classList.toggle( 'on', i === k );
		} );
		cards.forEach( function ( card, i ) {
			card.classList.toggle( 'is-on', i === k );
		} );
	}

	if ( out ) {
		out.classList.add( 'is-live' );
		outcome( 0 );
	}

	// ---------- The six days ----------
	var journey = root.querySelector( '.lt-nd-journey' );
	var stairs = root.querySelector( '.lt-nd-stairs' );
	var days = all( '.lt-nd-day' );
	var steps = stairs ? all( '.st', stairs ) : [];
	var gold = stairs && stairs.querySelector( '.gold' );
	var length = gold ? gold.getTotalLength() : 0;
	var bar = null;
	var tabs = [];
	var day = -1;

	if ( gold ) {
		gold.style.strokeDasharray = length;
	}

	function showDay( k ) {
		steps.forEach( function ( step, i ) {
			step.classList.toggle( 'on', i === k );
			step.classList.toggle( 'done', i < k );
		} );
		if ( gold ) {
			gold.style.transition = 'stroke-dashoffset 1.2s';
			gold.style.strokeDashoffset = length * ( 1 - ( k * 200 + 160 ) / ( days.length * 200 ) );
		}
		tabs.forEach( function ( tab, i ) {
			tab.classList.toggle( 'is-on', i === k );
			tab.classList.toggle( 'is-done', i < k );
		} );
		if ( bar ) {
			bar.style.setProperty( '--done', ( ( k + 1 ) / days.length * 100 ) + '%' );
		}
	}

	function toDay( k ) {
		var y = days[ k ].getBoundingClientRect().top + window.scrollY - bar.getBoundingClientRect().height - ( parseFloat( bar.style.top ) || 0 ) - 12;
		window.scrollTo( { top: y, behavior: 'smooth' } );
	}

	if ( journey && days.length ) {
		bar = document.createElement( 'div' );
		bar.className = 'lt-nd-days';
		days.forEach( function ( unused, i ) {
			var tab = document.createElement( 'button' );
			tab.type = 'button';
			tab.textContent = 'DAY ' + ( i + 1 );
			tab.addEventListener( 'click', function () {
				toDay( i );
			} );
			bar.appendChild( tab );
			tabs.push( tab );
		} );
		bar.appendChild( document.createElement( 'i' ) );
		journey.insertBefore( bar, days[ 0 ] );
		steps.forEach( function ( step, i ) {
			step.addEventListener( 'click', function () {
				toDay( i );
			} );
		} );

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
	}

	// ---------- Wiring: a click picks on a wide screen, scrolls to the step on a phone ----------
	if ( phone ) {
		var modePin = pin( { count: 2, pick: function () {
			return view;
		}, on: mode } );
		modes.forEach( function ( button, i ) {
			button.addEventListener( 'click', function () {
				modePin.go( i );
			} );
		} );

		var list = null;
		var painPin = pin( { count: pains.length, pick: function () {
			if ( ! list && pains.length ) {
				// The items hold still together: they get a box of their own for the length of the visit.
				list = document.createElement( 'div' );
				list.className = 'lt-nd-pain__list';
				pain.insertBefore( list, pains[ 0 ] );
				pains.forEach( function ( item ) {
					list.appendChild( item );
				} );
			}
			return list;
		}, on: challenge } );
		pains.forEach( function ( item, i ) {
			item.querySelector( 'summary' ).addEventListener( 'click', function ( event ) {
				event.preventDefault();
				painPin.go( i );
			} );
		} );

		if ( ring && cards.length ) {
			var seen = -1;
			watchers.push( {
				setup: function () {
					var back = getComputedStyle( root ).backgroundColor;
					ring.style.position = 'sticky';
					ring.style.zIndex = '2';
					ring.style.alignSelf = 'start';
					ring.style.top = under() + 'px';
					ring.style.width = '60%';
					ring.style.marginLeft = ring.style.marginRight = 'auto';
					ring.style.backgroundColor = back;
					ring.style.boxShadow = '0 0 0 100vmax ' + back;
					ring.style.clipPath = 'inset(-2px -100vmax -16px -100vmax)';
				},
				update: function () {
					var line = window.innerHeight * 0.5;
					var k = 0;
					cards.forEach( function ( card, i ) {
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
			nodes.forEach( function ( node, i ) {
				node.addEventListener( 'click', function () {
					window.scrollTo( { top: cards[ i ].getBoundingClientRect().top + window.scrollY - window.innerHeight * 0.45, behavior: 'smooth' } );
				} );
			} );
		}
	} else {
		modes.forEach( function ( button, i ) {
			button.addEventListener( 'click', function () {
				mode( i );
			} );
		} );
		pains.forEach( function ( item, i ) {
			item.addEventListener( 'mouseenter', function () {
				challenge( i );
			} );
			item.querySelector( 'summary' ).addEventListener( 'click', function ( event ) {
				event.preventDefault();
				challenge( i );
			} );
		} );
		nodes.forEach( function ( node, i ) {
			node.addEventListener( 'mouseenter', function () {
				outcome( i );
			} );
			node.addEventListener( 'click', function () {
				outcome( i );
			} );
		} );
	}

	// ---------- Floating button and the menu's button ----------
	var fab = root.querySelector( '.lt-nd-fab' );
	var first = root.querySelector( '.lt-nd-hero .wp-block-buttons' );
	var band = root.querySelector( '.lt-nd-band' );
	watchers.push( {
		setup: function () {},
		update: function () {
			var past = first ? first.getBoundingClientRect().bottom < 0 : window.scrollY > window.innerHeight;
			var box = band ? band.getBoundingClientRect() : null;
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
	// ---------- Parts rise into place when they come into view ----------
	if ( ! still && 'IntersectionObserver' in window ) {
		var seenParts = new IntersectionObserver( function ( entries ) {
			entries.forEach( function ( entry ) {
				if ( entry.isIntersecting ) {
					entry.target.classList.add( 'is-in' );
					seenParts.unobserve( entry.target );
				}
			} );
		}, { threshold: 0.15 } );
		all( '.lt-nd-shift, .lt-nd-pain, .lt-nd-out, .lt-nd-quote, .lt-nd-journey, .lt-nd-speaker, .lt-nd-price, .lt-nd-faq, .lt-nd-band' ).forEach( function ( section ) {
			all( ':scope > *', section ).forEach( function ( part ) {
				// The challenge list and its pictures are simply there, as on live; so is the bar of days.
				if ( part.matches( 'details, .lt-nd-pain__views, .lt-nd-days, .hri-course-runs' ) || ! part.getClientRects().length ) {
					return;
				}
				part.classList.add( 'lt-nd-rise' );
				seenParts.observe( part );
			} );
		} );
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
