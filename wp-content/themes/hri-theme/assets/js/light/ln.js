/**
 * Lean Transformation in 7 Weeks (component "ln" of the light template).
 *
 * - The parts of the page rise into view the first time they are scrolled to.
 * - "Pain": the five business cards become tabs and one picture of a job that plays in three steps (all
 *   its steps, the ones that add nothing marked, what is left), with a button that holds it. The four
 *   waste drawings get the chosen business' sentences.
 * - The clip covers and the photos each become a row that moves one item at a time; the item in the
 *   middle is the one shown in full. The photos also move by themselves.
 * - The price card gets a seat counter that works out the total and the price per person.
 * - Every link to #ln-ask opens the enquiry form as a dialog.
 */
( function () {
	var root = document.querySelector( '.lt' );
	if ( ! root || ! root.querySelector( '.lt-ln-menu' ) ) {
		return;
	}

	var still = window.matchMedia( '(prefers-reduced-motion: reduce)' ).matches;

	function all( selector, from ) {
		return Array.prototype.slice.call( ( from || root ).querySelectorAll( selector ) );
	}

	function make( tag, name, text ) {
		var el = document.createElement( tag );
		if ( name ) {
			el.className = name;
		}
		if ( text !== undefined ) {
			el.textContent = text;
		}
		return el;
	}

	function button( name, label ) {
		var el = make( 'button', name );
		el.type = 'button';
		if ( label ) {
			el.setAttribute( 'aria-label', label );
		}
		return el;
	}

	/* --- "Pain": one job, played in three steps ------------------------------ */
	var jobsBox = root.querySelector( '.lt-ln-jobs' );
	var jobs = all( '.lt-ln-job', jobsBox || root ).map( function ( card ) {
		var read = function ( selector ) {
			var el = card.querySelector( selector );
			return el ? el.textContent.trim() : '';
		};
		return {
			name: read( '.lt-ln-job__name' ),
			task: read( '.lt-ln-job__task' ),
			steps: all( '.lt-ln-job__steps li', card ).map( function ( li ) {
				var mark = li.querySelector( 'em' );
				var text = li.cloneNode( true );
				all( 'em', text ).forEach( function ( em ) {
					em.remove();
				} );
				return { text: text.textContent.trim(), mark: mark ? mark.textContent.trim() : '' };
			} ),
			waste: all( '.lt-ln-job__waste li', card ).map( function ( li ) {
				return li.textContent.trim();
			} ),
		};
	} );
	if ( jobsBox && jobs.length ) {
		var captions = all( '.lt-ln-jobs__captions li', jobsBox ).map( function ( li ) {
			return li.textContent.trim();
		} );
		var noteText = jobsBox.querySelector( '.lt-ln-jobs__note' );
		var wastes = all( '.lt-ln-waste' ).map( function ( card ) {
			return card.appendChild( make( 'p' ) );
		} );
		var chosen = 0;
		var phase = still ? 1 : 0;
		var playing = ! still;
		var tick = 0;

		var tabs = make( 'div', 'lt-ln-pain__tabs' );
		tabs.setAttribute( 'role', 'group' );
		tabs.setAttribute( 'aria-label', 'เลือกธุรกิจของคุณ' );
		jobs.forEach( function ( job, index ) {
			var tab = button( '' );
			tab.textContent = job.name;
			tab.addEventListener( 'click', function () {
				chosen = index;
				phase = playing ? 0 : 1;
				build();
				if ( playing ) {
					wait();
				}
			} );
			tabs.appendChild( tab );
		} );
		var body = root.querySelector( '.lt-ln-pain__body' );
		body.parentNode.insertBefore( tabs, body );

		var view = make( 'div', 'lt-ln-view' );
		var head = view.appendChild( make( 'div', 'lt-ln-view__head' ) );
		var words = head.appendChild( make( 'div' ) );
		var caption = words.appendChild( make( 'p', 'lt-ln-view__caption' ) );
		var task = words.appendChild( make( 'p', 'lt-ln-view__task' ) );
		var count = head.appendChild( make( 'p', 'lt-ln-view__count' ) );
		var figure = count.appendChild( make( 'strong' ) );
		count.appendChild( document.createTextNode( ' ขั้นตอน' ) );
		var rows = view.appendChild( make( 'ol', 'lt-ln-view__rows' ) );
		var foot = view.appendChild( make( 'div', 'lt-ln-view__foot' ) );
		foot.appendChild( make( 'span', '', noteText ? noteText.textContent.trim() : '' ) );
		var play = foot.appendChild( button( 'lt-ln-pain__play' ) );
		caption.setAttribute( 'aria-live', 'polite' );

		// What changes from step to step is a class on the picture; the styles do the rest.
		var draw = function () {
			var job = jobs[ chosen ];
			view.setAttribute( 'data-step', phase );
			caption.textContent = captions[ phase ] || '';
			figure.textContent = phase === 2 ? job.steps.filter( function ( step ) {
				return ! step.mark;
			} ).length : job.steps.length;
			play.textContent = playing ? 'หยุดภาพ' : 'เล่นภาพ';
			play.setAttribute( 'aria-pressed', playing ? 'false' : 'true' );
		};
		var build = function () {
			var job = jobs[ chosen ];
			all( 'button', tabs ).forEach( function ( tab, index ) {
				tab.setAttribute( 'aria-pressed', index === chosen ? 'true' : 'false' );
			} );
			task.textContent = job.task;
			rows.textContent = '';
			job.steps.forEach( function ( step ) {
				var row = rows.appendChild( make( 'li', step.mark ? 'is-waste' : '' ) );
				row.appendChild( make( 'span', 'lt-ln-view__text', step.text ) );
				if ( step.mark ) {
					row.appendChild( make( 'em', '', step.mark ) );
				}
			} );
			wastes.forEach( function ( p, index ) {
				p.textContent = job.waste[ index ] || '';
			} );
			draw();
		};
		var wait = function () {
			clearTimeout( tick );
			tick = setTimeout( function () {
				if ( ! playing ) {
					return;
				}
				phase = ( phase + 1 ) % 3;
				draw();
				wait();
			}, [ 1800, 2200, 3800 ][ phase ] );
		};
		play.addEventListener( 'click', function () {
			playing = ! playing;
			draw();
			if ( playing ) {
				wait();
			} else {
				clearTimeout( tick );
			}
		} );
		jobsBox.classList.add( 'is-live' );
		jobsBox.appendChild( view );
		build();
		if ( playing ) {
			wait();
		}
	}

	/* --- Moving rows (clips, photos) ----------------------------------------- */
	function row( track, options ) {
		var shots = all( 'figure', track );
		var size = shots.length;
		if ( ! size ) {
			return;
		}
		var copy = function ( shot ) {
			var twin = shot.cloneNode( true );
			twin.setAttribute( 'aria-hidden', 'true' );
			all( 'img', twin ).forEach( function ( img ) {
				img.alt = '';
			} );
			all( 'a', twin ).forEach( function ( link ) {
				link.tabIndex = -1;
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
		var at = size + ( options.start || 0 );
		var settle = 0;
		var draw = function ( moving ) {
			track.classList.toggle( 'is-still', ! moving );
			track.style.setProperty( '--ln-at', at );
			figures.forEach( function ( item, index ) {
				var away = Math.abs( index - at );
				item.classList.toggle( 'is-on', away === 0 );
				item.classList.toggle( 'is-near', away === 1 );
			} );
			if ( options.shown ) {
				options.shown( shots[ ( ( at % size ) + size ) % size ] );
			}
		};
		var jump = function () {
			if ( at >= 2 * size ) {
				at -= size;
				draw( false );
				return true;
			}
			if ( at < size && ( options.early || at <= 0 ) ) {
				at += size;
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
		var bar = make( 'div', options.name + '__bar' );
		var prev = bar.appendChild( button( options.name + '__prev', options.prev ) );
		if ( options.label ) {
			bar.appendChild( options.label );
		}
		var next = bar.appendChild( button( options.name + '__next', options.next ) );
		track.parentNode.insertBefore( bar, track.nextSibling );
		prev.addEventListener( 'click', function () {
			go( -1 );
		} );
		next.addEventListener( 'click', function () {
			go( 1 );
		} );
		// A cover beside the middle one brings itself to the middle instead of opening its clip.
		track.addEventListener( 'click', function ( event ) {
			var item = event.target.closest( 'figure' );
			var index = figures.indexOf( item );
			if ( item && index !== at && event.target.closest( 'a' ) ) {
				event.preventDefault();
				go( index - at );
			}
		} );
		track.classList.add( 'is-moving' );
		draw( false );
		if ( options.every && ! still ) {
			setInterval( function () {
				if ( ! document.hidden ) {
					go( 1 );
				}
			}, options.every );
		}
	}

	var clips = root.querySelector( '.lt-ln-reviews .lt-ln-clips' );
	if ( clips ) {
		var from = root.querySelector( '.lt-ln-reviews__from' );
		var label = make( 'div', 'lt-ln-reviews__who' );
		var who = label.appendChild( make( 'strong' ) );
		label.setAttribute( 'aria-live', 'polite' );
		if ( from ) {
			label.appendChild( from );
		}
		row( clips, {
			name: 'lt-ln-reviews',
			prev: 'คลิปก่อนหน้า',
			next: 'คลิปถัดไป',
			label: label,
			start: 2,
			early: true,
			shown: function ( shot ) {
				var name = shot.querySelector( 'figcaption' );
				who.textContent = name ? name.textContent.trim() : '';
			},
		} );
	}
	var photos = root.querySelector( '.lt-ln-gallery .wp-block-gallery' );
	if ( photos ) {
		row( photos, { name: 'lt-ln-gallery', prev: 'รูปก่อนหน้า', next: 'รูปถัดไป', every: 3500 } );
	}

	/* --- Seat counter --------------------------------------------------------- */
	var seatsLine = root.querySelector( '.lt-ln-price__seats' );
	var amount = root.querySelector( '.lt-ln-price__amount strong' );
	var rule = root.querySelector( '.lt-ln-price__rule' );
	if ( seatsLine && amount && rule ) {
		var number = function ( text ) {
			return parseInt( text.replace( /,/g, '' ), 10 );
		};
		// The rule under the price reads "<price> for <n> people, each one more <price>": its numbers set the sum.
		var each = rule.querySelector( 'strong' );
		var rest = rule.cloneNode( true );
		all( 'strong', rest ).forEach( function ( el ) {
			el.remove();
		} );
		var found = ( rest.textContent.match( /\d[\d,]*/g ) || [] ).map( number );
		var base = number( amount.textContent );
		var included = found[ 1 ] || 2;
		var extra = found[ found.length - 1 ] || 0;
		var seats = included;
		var box = seatsLine.appendChild( make( 'span', 'lt-ln-price__count' ) );
		var less = box.appendChild( button( 'lt-ln-price__less', 'ลดจำนวนผู้เรียน' ) );
		var shown = box.appendChild( make( 'strong' ) );
		var more = box.appendChild( button( 'lt-ln-price__more', 'เพิ่มจำนวนผู้เรียน' ) );
		less.textContent = '−';
		more.textContent = '+';
		amount.setAttribute( 'aria-live', 'polite' );
		var sum = function () {
			var total = base + ( seats - included ) * extra;
			shown.textContent = seats;
			amount.textContent = total.toLocaleString( 'en-US' );
			if ( each ) {
				each.textContent = each.textContent.replace( /\d[\d,]*/, Math.round( total / seats ).toLocaleString( 'en-US' ) );
			}
		};
		less.addEventListener( 'click', function () {
			seats = Math.max( included, seats - 1 );
			sum();
		} );
		more.addEventListener( 'click', function () {
			seats = Math.min( 10, seats + 1 );
			sum();
		} );
		sum();
	}

	/* --- Parts rise into view ------------------------------------------------ */
	if ( ! still && 'IntersectionObserver' in window ) {
		var seen = new IntersectionObserver( function ( entries ) {
			entries.filter( function ( entry ) {
				return entry.isIntersecting;
			} ).sort( function ( a, b ) {
				return ( a.boundingClientRect.top - b.boundingClientRect.top ) || ( a.boundingClientRect.left - b.boundingClientRect.left );
			} ).forEach( function ( entry, index ) {
				var part = entry.target;
				part.style.transitionDelay = Math.min( index * 0.12, 0.48 ) + 's';
				part.classList.add( 'is-in' );
				setTimeout( function () {
					part.style.transitionDelay = '';
				}, 1600 );
				seen.unobserve( part );
			} );
		}, { rootMargin: '0px 0px -8% 0px', threshold: 0 } );
		// Cards rise one by one; everything else rises as it stands in its section.
		var apart = '.lt-ln-pain__body, .lt-ln-wastes, .lt-ln-phase, .lt-ln-framework';
		var parts = [];
		var gather = function ( box ) {
			Array.prototype.forEach.call( box.children, function ( child ) {
				if ( child.matches( apart ) ) {
					gather( child );
				} else if ( ! child.matches( 'svg, .hri-course-runs, .is-moving, .lt-ln-gallery__bar' ) && child.getClientRects().length ) {
					parts.push( child );
				}
			} );
		};
		all( 'section[class*="lt-ln-"]:not(.lt-ln-hero)' ).forEach( gather );
		parts.forEach( function ( part ) {
			part.classList.add( 'lt-ln-rise' );
			seen.observe( part );
		} );
	}

	/* --- Enquiry dialog ------------------------------------------------------ */
	var dialog = root.querySelector( '.lt-ln-form' );
	if ( dialog ) {
		var formBox = dialog.querySelector( '.lt-ln-form__box' );
		var close = button( 'lt-ln-form__close', 'ปิดฟอร์ม' );
		formBox.insertBefore( close, formBox.firstChild );
		dialog.setAttribute( 'role', 'dialog' );
		dialog.setAttribute( 'aria-modal', 'true' );
		var title = formBox.querySelector( 'h2' );
		if ( title ) {
			title.id = title.id || 'lt-ln-form-title';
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

	/*
	 * The page menu sticks right under the site header: tell the styles how tall
	 * that header is (it is 65px on a desktop and changes with the screen).
	 */
	var head = document.querySelector( 'header.wp-block-template-part' );
	if ( head && root ) {
		var fit = function () {
			var pinned = /sticky|fixed/.test( window.getComputedStyle( head ).position );
			root.style.setProperty( '--ln-head', ( pinned ? head.offsetHeight : 0 ) + 'px' );
		};
		fit();
		window.addEventListener( 'resize', fit );
	}
}() );
