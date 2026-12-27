/**
 * Small behaviours of the pages carried over from the live design (template "page-v2"):
 * fade-in on scroll, counting numbers, the opening slider, "show all" lists and animated FAQ rows.
 * No library. Everything works without it as plain content.
 */
( function () {
	const root = document.querySelector( '.hri-v2' );
	if ( ! root ) {
		return;
	}
	const reduced = matchMedia( '(prefers-reduced-motion: reduce)' ).matches;
	const all = ( selector, scope ) => Array.from( ( scope || root ).querySelectorAll( selector ) );

	// Block markup cannot hold data attributes or <button> elements, so the pages carry them as classes
	// (d-name, d-name--value, hri-b). Put them back before anything else looks for them.
	all( '[class*="d-"]' ).forEach( ( el ) => {
		el.classList.forEach( ( name ) => {
			const m = /^d-([a-z0-9]+(?:-[a-z0-9]+)*?)(?:--([\w.:-]+))?$/.exec( name );
			if ( m && ( m[ 2 ] !== undefined || ! el.hasAttribute( 'data-' + m[ 1 ] ) ) ) {
				el.setAttribute( 'data-' + m[ 1 ], m[ 2 ] || '' );
			}
		} );
	} );
	all( '.hri-b' ).forEach( ( el ) => {
		const button = document.createElement( 'button' );
		button.type = 'button';
		Array.from( el.attributes ).forEach( ( a ) => button.setAttribute( a.name, a.value ) );
		button.append( ...el.childNodes );
		const label = button.textContent.trim();
		if ( button.querySelector( '.hri-i' ) && label.length < 3 && ! button.hasAttribute( 'aria-label' ) ) {
			button.setAttribute( 'aria-label', button.dataset.railPrev !== undefined ? 'เลื่อนซ้าย' : button.dataset.railNext !== undefined ? 'เลื่อนขวา' : 'ปุ่ม' );
		}
		button.disabled = el.classList.contains( 'hri-b--off' );
		el.replaceWith( button );
	} );

	// A button block without an address is a control of the page's own script: reachable by keyboard like one.
	all( 'main.hri-v2 a.wp-block-button__link:not([href])' ).forEach( ( el ) => {
		el.setAttribute( 'role', 'button' );
		el.tabIndex = 0;
		el.addEventListener( 'keydown', ( event ) => {
			if ( event.key === 'Enter' || event.key === ' ' ) {
				event.preventDefault();
				el.click();
			}
		} );
	} );

	all( '.hri-bx' ).forEach( ( el ) => {
		el.setAttribute( 'role', 'button' );
		el.tabIndex = 0;
		el.addEventListener( 'keydown', ( event ) => {
			if ( event.key === 'Enter' || event.key === ' ' ) {
				event.preventDefault();
				el.click();
			}
		} );
	} );

	// Enquiry dialog: anything with the class hri-ask opens it.
	const ask = root.querySelector( '.hri-dlg' );
	if ( ask ) {
		let opener = null;
		ask.setAttribute( 'role', 'dialog' );
		ask.setAttribute( 'aria-modal', 'true' );
		const close = () => {
			ask.classList.remove( 'on' );
			document.documentElement.style.overflow = '';
			if ( opener ) {
				opener.focus();
			}
		};
		document.addEventListener( 'click', ( event ) => {
			const trigger = event.target.closest( '.hri-ask' );
			if ( trigger ) {
				event.preventDefault();
				opener = trigger;
				ask.classList.add( 'on' );
				document.documentElement.style.overflow = 'hidden';
				const field = ask.querySelector( 'input:not([type=hidden]), textarea' );
				if ( field ) {
					field.focus();
				}
			} else if ( event.target === ask || event.target.closest( '.hri-dlg__x' ) ) {
				close();
			}
		} );
		document.addEventListener( 'keydown', ( event ) => {
			if ( event.key === 'Escape' && ask.classList.contains( 'on' ) ) {
				close();
			}
		} );
	}

	// Fade in on scroll, counting numbers.
	all( '[data-stagger]' ).forEach( ( group ) => Array.from( group.children ).forEach( ( child, i ) => child.style.setProperty( '--i', i % 8 ) ) );
	const count = ( el ) => {
		const target = el.querySelector( '.el-counter-number' ) || el;
		if ( el.dataset.done ) {
			return;
		}
		el.dataset.done = '1';
		const to = el.dataset.count ? +el.dataset.count : parseFloat( target.textContent.replace( /[^\d.]/g, '' ) );
		if ( reduced || ! isFinite( to ) ) {
			return;
		}
		const format = ( n ) => n.toLocaleString( 'en-US' );
		const start = performance.now();
		const step = ( now ) => {
			const p = Math.min( 1, ( now - start ) / 1400 );
			target.textContent = format( Math.round( to * ( 1 - Math.pow( 1 - p, 4 ) ) ) );
			if ( p < 1 ) {
				requestAnimationFrame( step );
			}
		};
		requestAnimationFrame( step );
	};
	const seen = new IntersectionObserver(
		( entries ) =>
			entries.forEach( ( entry ) => {
				if ( ! entry.isIntersecting ) {
					return;
				}
				const el = entry.target;
				el.classList.add( 'in' );
				seen.unobserve( el );
				all( '[data-clip]', el ).forEach( ( c ) => c.classList.add( 'in' ) );
				all( '[data-count]', el ).forEach( count );
			} ),
		{ rootMargin: '0px 0px -8% 0px', threshold: 0.12 }
	);
	all( '[data-r], .tagband, .wave, .phase, [data-line], .bulbmap' ).forEach( ( el ) => seen.observe( el ) );
	all( '[data-clip]' ).forEach( ( el ) => seen.observe( el.parentElement ) );
	all( '.bulbmap' ).forEach( ( el ) => new IntersectionObserver( ( e, o ) => e[ 0 ].isIntersecting && ( el.classList.add( 'bm-on' ), o.disconnect() ), { threshold: 0.3 } ).observe( el ) );
	const counting = new IntersectionObserver(
		( entries ) =>
			entries.forEach( ( entry ) => {
				if ( entry.isIntersecting ) {
					count( entry.target );
					counting.unobserve( entry.target );
				}
			} ),
		{ threshold: 0.6 }
	);
	all( '.js-count, [data-count]' ).forEach( ( el ) => counting.observe( el ) );

	// Parallax and "back to top".
	const moving = all( '[data-par]' );
	const toTop = root.querySelector( '[data-totop]' );
	if ( ( moving.length && ! reduced ) || toTop ) {
		let ticking = false;
		const onScroll = () => {
			if ( ! reduced ) {
				moving.forEach( ( el ) => ( el.style.transform = 'translate3d(0,' + scrollY * +el.dataset.par + 'px,0)' ) );
			}
			if ( toTop ) {
				toTop.classList.toggle( 'show', scrollY > innerHeight * 1.2 );
			}
			ticking = false;
		};
		addEventListener( 'scroll', () => ! ticking && ( ( ticking = true ), requestAnimationFrame( onScroll ) ), { passive: true } );
		onScroll();
	}

	// Rows that scroll sideways, with previous and next buttons.
	all( '[data-rail]' ).forEach( ( rail ) => {
		const section = rail.closest( 'section' ) || root;
		const by = ( d ) => rail.scrollBy( { left: d * rail.clientWidth * 0.8, behavior: reduced ? 'auto' : 'smooth' } );
		const prev = section.querySelector( '[data-rail-prev]' );
		const next = section.querySelector( '[data-rail-next]' );
		const update = () => {
			if ( prev ) {
				prev.disabled = rail.scrollLeft < 4;
			}
			if ( next ) {
				next.disabled = rail.scrollLeft + rail.clientWidth >= rail.scrollWidth - 4;
			}
		};
		if ( prev ) {
			prev.addEventListener( 'click', () => by( -1 ) );
		}
		if ( next ) {
			next.addEventListener( 'click', () => by( 1 ) );
		}
		rail.addEventListener( 'scroll', update, { passive: true } );
		addEventListener( 'resize', update );
		addEventListener( 'load', update );
		update();
		rail.addEventListener( 'keydown', ( e ) => {
			if ( e.key === 'ArrowRight' ) {
				by( 1 );
			}
			if ( e.key === 'ArrowLeft' ) {
				by( -1 );
			}
		} );
		let down = false;
		let moved = false;
		let startX = 0;
		let startLeft = 0;
		rail.addEventListener( 'pointerdown', ( e ) => {
			if ( e.pointerType !== 'mouse' ) {
				return;
			}
			down = true;
			moved = false;
			startX = e.clientX;
			startLeft = rail.scrollLeft;
			rail.classList.add( 'drag' );
		} );
		addEventListener( 'pointermove', ( e ) => {
			if ( ! down ) {
				return;
			}
			const dx = e.clientX - startX;
			if ( Math.abs( dx ) > 4 ) {
				moved = true;
			}
			rail.scrollLeft = startLeft - dx;
		} );
		addEventListener( 'pointerup', () => {
			down = false;
			rail.classList.remove( 'drag' );
		} );
		rail.addEventListener( 'click', ( e ) => moved && ( e.preventDefault(), ( moved = false ) ), true );
	} );

	// Light that follows the pointer on cards, and buttons that lean toward it.
	if ( ! reduced && matchMedia( '(hover:hover)' ).matches ) {
		all( '.spot' ).forEach( ( el ) =>
			el.addEventListener( 'pointermove', ( e ) => {
				const r = el.getBoundingClientRect();
				el.style.setProperty( '--mx', e.clientX - r.left + 'px' );
				el.style.setProperty( '--my', e.clientY - r.top + 'px' );
			} )
		);
		all( '.mag' ).forEach( ( el ) => {
			el.addEventListener( 'pointermove', ( e ) => {
				const r = el.getBoundingClientRect();
				el.style.transform = 'translate(' + ( e.clientX - r.left - r.width / 2 ) * 0.18 + 'px,' + ( e.clientY - r.top - r.height / 2 ) * 0.28 + 'px)';
			} );
			el.addEventListener( 'pointerleave', () => ( el.style.transform = '' ) );
		} );
	}

	// Opening slider.
	const icon = ( d ) => '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + ( d.charAt( 0 ) === '<' ? d : '<path d="' + d + '"/>' ) + '</svg>';
	all( '.hri-slider' ).forEach( ( slider ) => {
		const slides = all( '.swiper-slide', slider );
		if ( slides.length < 2 ) {
			slides.forEach( ( s ) => s.classList.add( 'swiper-slide-active' ) );
			return;
		}
		const hero = slider.closest( '.hri-hero' ) || slider;
		const speed = parseInt( ( slider.className.match( /hri-ms-(\d+)/ ) || [] )[ 1 ] || 5000, 10 );
		hero.style.setProperty( '--hri-ms', speed + 'ms' );
		hero.style.setProperty( '--hri-n', slides.length );
		const dots = document.createElement( 'div' );
		dots.className = 'swiper-pagination';
		const button = ( cls, label, html ) => {
			const b = document.createElement( 'button' );
			b.type = 'button';
			b.className = cls;
			b.setAttribute( 'aria-label', label );
			b.innerHTML = html;
			return b;
		};
		let current = -1;
		let timer = 0;
		let paused = reduced;
		const show = ( i ) => {
			current = ( i + slides.length ) % slides.length;
			slides.forEach( ( s, n ) => {
				s.classList.toggle( 'swiper-slide-active', n === current );
				s.inert = n !== current;
			} );
			Array.from( dots.children ).forEach( ( d, n ) => {
				d.classList.remove( 'swiper-pagination-bullet-active' );
				if ( n === current ) {
					void d.offsetWidth; // restart the progress line
					d.classList.add( 'swiper-pagination-bullet-active' );
					d.setAttribute( 'aria-current', 'true' );
				} else {
					d.removeAttribute( 'aria-current' );
				}
			} );
			clearTimeout( timer );
			if ( ! paused ) {
				timer = setTimeout( tick, speed );
			}
		};
		const tick = () => {
			if ( hero.classList.contains( 'hold' ) || document.hidden ) {
				timer = setTimeout( tick, 800 );
				return;
			}
			show( current + 1 );
		};
		slides.forEach( ( s, i ) => {
			const title = s.querySelector( '.el-slide-heading' );
			const dot = button( 'swiper-pagination-bullet', ( title ? title.textContent.trim() : 'สไลด์ ' + ( i + 1 ) ), '' );
			const label = document.createElement( 'span' );
			label.className = 'lbl';
			label.textContent = title ? title.textContent.trim() : '';
			dot.appendChild( label );
			dot.addEventListener( 'click', () => show( i ) );
			dots.appendChild( dot );
		} );
		const prev = button( 'el-swiper-button el-swiper-button-prev', 'สไลด์ก่อนหน้า', icon( 'm15 18-6-6 6-6' ) );
		const next = button( 'el-swiper-button el-swiper-button-next', 'สไลด์ถัดไป', icon( 'm9 18 6-6-6-6' ) );
		const pause = button( 'el-swiper-button hri-hero-pause', '', '' );
		const setPaused = ( p ) => {
			paused = p;
			pause.setAttribute( 'aria-label', p ? 'เล่นสไลด์ต่อ' : 'หยุดเลื่อนสไลด์' );
			pause.setAttribute( 'aria-pressed', p ? 'true' : 'false' );
			pause.innerHTML = p ? icon( '<path d="M5 5a2 2 0 0 1 3.008-1.728l11.997 6.998a2 2 0 0 1 .003 3.458l-12 7A2 2 0 0 1 5 19z"/>' ) : icon( '<rect x="14" y="3" width="5" height="18" rx="1"/><rect x="5" y="3" width="5" height="18" rx="1"/>' );
			clearTimeout( timer );
			if ( ! p ) {
				timer = setTimeout( tick, speed );
			}
		};
		prev.addEventListener( 'click', () => show( current - 1 ) );
		next.addEventListener( 'click', () => show( current + 1 ) );
		pause.addEventListener( 'click', () => setPaused( ! paused ) );
		hero.addEventListener( 'mouseenter', () => hero.classList.add( 'hold' ) );
		hero.addEventListener( 'mouseleave', () => hero.classList.remove( 'hold' ) );
		slider.append( dots, pause, prev, next );
		setPaused( paused );
		show( 0 );
	} );

	// "Show all" under the client logos.
	all( '.hlg' ).forEach( ( grid ) => {
		const items = all( '.gallery-item', grid );
		items.forEach( ( item, i ) => item.style.setProperty( '--i', i ) );
		const link = grid.parentElement.querySelector( '.hlg-more .wp-block-button__link' );
		if ( ! link ) {
			return;
		}
		if ( items.length <= 16 ) {
			link.hidden = true;
			return;
		}
		const more = link.textContent.replace( /\d+/, items.length );
		link.textContent = more;
		link.setAttribute( 'role', 'button' );
		link.setAttribute( 'tabindex', '0' );
		link.setAttribute( 'aria-expanded', 'false' );
		const toggle = ( event ) => {
			event.preventDefault();
			const open = link.getAttribute( 'aria-expanded' ) !== 'true';
			grid.classList.toggle( 'all', open );
			link.setAttribute( 'aria-expanded', open ? 'true' : 'false' );
			link.textContent = open ? 'ย่อรายชื่อ' : more;
		};
		link.addEventListener( 'click', toggle );
		link.addEventListener( 'keydown', ( event ) => {
			if ( event.key === 'Enter' || event.key === ' ' ) {
				toggle( event );
			}
		} );
	} );

	// FAQ rows open and close smoothly.
	if ( ! reduced ) {
		all( 'details' ).forEach( ( details ) => {
			const summary = details.querySelector( 'summary' );
			const body = summary && summary.nextElementSibling;
			if ( ! body ) {
				return;
			}
			summary.addEventListener( 'click', ( event ) => {
				event.preventDefault();
				if ( details.open ) {
					details.classList.remove( 'opened' );
					body.animate( [ { height: body.offsetHeight + 'px', opacity: 1 }, { height: '0px', opacity: 0 } ], { duration: 260, easing: 'cubic-bezier(.4,0,.2,1)' } ).onfinish = () => {
						details.open = false;
					};
				} else {
					details.open = true;
					details.classList.add( 'opened' );
					body.animate( [ { height: '0px', opacity: 0 }, { height: body.offsetHeight + 'px', opacity: 1 } ], { duration: 320, easing: 'cubic-bezier(.2,.8,.2,1)' } );
				}
			} );
		} );
	}
	// In-House course page: reveal on scroll, Key Problem / Business Outcomes switch, the reasons ring,
	// "read more", the enquiry dialog and the floating button.
	const course = document.getElementById( 'crsx' );
	if ( course ) {
		const show = new IntersectionObserver(
			( entries ) =>
				entries.forEach( ( entry ) => {
					if ( entry.isIntersecting ) {
						entry.target.classList.add( 'in' );
						show.unobserve( entry.target );
					}
				} ),
			{ threshold: 0.18 }
		);
		all( '.rv, .viz, .crv', course ).forEach( ( el ) => show.observe( el ) );
		all( '.viz .dr', course ).forEach( ( path ) => {
			try {
				path.style.setProperty( '--L', Math.ceil( path.getTotalLength() + 2 ) );
			} catch ( e ) {}
		} );

		const text = course.querySelector( '.cp .tx, .cp .clp' );
		const more = course.querySelector( '.cp .more' );
		if ( text && more ) {
			const open = () => {
				text.classList.remove( 'clp' );
				more.remove();
			};
			if ( text.scrollHeight <= text.clientHeight + 8 ) {
				open();
			} else {
				more.addEventListener( 'click', open );
			}
		}

		const problems = course.querySelector( '.pb' );
		const switches = all( '.tgl button', course );
		switches.forEach( ( button ) => {
			button.setAttribute( 'role', 'tab' );
			button.setAttribute( 'aria-selected', button.classList.contains( 'on' ) );
			button.addEventListener( 'click', () => {
				problems.classList.toggle( 'oc', button.dataset.m === 'oc' );
				switches.forEach( ( other ) => {
					other.classList.toggle( 'on', other === button );
					other.setAttribute( 'aria-selected', other === button );
				} );
			} );
		} );

		const reasons = all( '.rsl > *', course );
		const arcs = all( '.ring .sg', course );
		const number = course.querySelector( '.ring .rn' );
		const pick = ( k ) => {
			reasons.forEach( ( item, i ) => item.classList.toggle( 'on', i === k ) );
			arcs.forEach( ( arc, i ) => {
				arc.setAttribute( 'stroke', i === k ? '#13B4BC' : 'rgba(255,255,255,.14)' );
				arc.setAttribute( 'stroke-width', i === k ? 16 : 12 );
			} );
			if ( number ) {
				number.textContent = '0' + ( k + 1 );
			}
		};
		reasons.forEach( ( item, i ) => {
			item.tabIndex = 0;
			item.addEventListener( 'click', () => pick( i ) );
			item.addEventListener( 'keydown', ( event ) => {
				if ( event.key === 'Enter' || event.key === ' ' ) {
					event.preventDefault();
					pick( i );
				}
			} );
		} );
		arcs.forEach( ( arc, i ) => arc.addEventListener( 'click', () => pick( i ) ) );
		if ( reasons.length ) {
			pick( 0 );
		}

		const dialog = document.getElementById( 'crsm' );
		const float = document.getElementById( 'crsf' );
		if ( dialog ) {
			let last = null;
			dialog.setAttribute( 'role', 'dialog' );
			dialog.setAttribute( 'aria-modal', 'true' );
			const close = () => {
				dialog.classList.remove( 'on' );
				document.body.style.overflow = '';
				if ( last ) {
					last.focus();
				}
			};
			const closer = dialog.querySelector( '.x' );
			if ( closer ) {
				closer.setAttribute( 'aria-label', 'ปิด' );
			}
			dialog.addEventListener( 'click', ( event ) => {
				if ( event.target === dialog || event.target.closest( '.x' ) ) {
					close();
				}
			} );
			document.addEventListener( 'keydown', ( event ) => {
				if ( event.key === 'Escape' && dialog.classList.contains( 'on' ) ) {
					close();
				}
			} );
			document.addEventListener( 'click', ( event ) => {
				if ( event.target.closest( '.crs-o, #crsf' ) ) {
					event.preventDefault();
					last = document.activeElement;
					dialog.classList.add( 'on' );
					document.body.style.overflow = 'hidden';
					const field = dialog.querySelector( 'input:not([type=hidden]), textarea' );
					if ( field ) {
						setTimeout( () => field.focus(), 60 );
					}
				}
			} );
		}
		const first = course.querySelector( '.hero .btn' );
		const end = course.querySelector( '.cta' );
		if ( float && first && end ) {
			const place = () => {
				const box = end.getBoundingClientRect();
				float.classList.toggle( 'on', first.getBoundingClientRect().bottom < 0 && ! ( box.top < innerHeight && box.bottom > 0 ) );
			};
			addEventListener( 'scroll', place, { passive: true } );
			place();
		}
	}
	// Course list with a search box and topic filter (In-House).
	all( '.hri-search' ).forEach( ( line ) => {
		const box = document.createElement( 'div' );
		box.className = line.className.replace( /\bwp-block-paragraph\b/, '' ).trim();
		const icon = line.querySelector( '.hri-i' );
		const field = document.createElement( 'input' );
		field.type = 'search';
		field.autocomplete = 'off';
		field.placeholder = line.textContent.trim().replace( /^[•→]\s*/, '' );
		field.setAttribute( 'aria-label', field.placeholder );
		if ( icon ) {
			icon.textContent = '';
			box.append( icon );
		}
		box.append( field );
		line.replaceWith( box );
	} );
	const list = root.querySelector( '.fx-list' );
	const cards = all( '.cgridw .e-loop-item' );
	if ( list && cards.length ) {
		const groups = [ [ 'topic_self', 'Leadership · Self' ], [ 'topic_team', 'Leadership · Team' ], [ 'topic_business', 'Business' ] ];
		const names = {};
		let picked = null;
		all( '.fchips' ).forEach( ( chips, i ) => {
			if ( groups[ i ] ) {
				all( '.e-filter-item', chips ).forEach( ( chip ) => {
					names[ groups[ i ][ 0 ] + '-' + chip.dataset.filter ] = chip.textContent.trim();
				} );
			}
		} );
		const panel = root.querySelector( '.fx-d' );
		if ( panel && matchMedia( '(min-width:901px)' ).matches ) {
			panel.open = true;
		}
		const field = root.querySelector( '.fx-s input' );
		const topics = ( card ) => Array.from( card.classList ).filter( ( c ) => groups.some( ( g ) => c.indexOf( g[ 0 ] + '-' ) === 0 ) );
		const tag = ( cls, text, key ) => {
			const button = document.createElement( 'button' );
			button.type = 'button';
			button.className = cls;
			button.dataset[ key ] = '1';
			button.textContent = text + ' ✕';
			return button;
		};
		const apply = () => {
			const words = ( field ? field.value : '' ).trim().toLowerCase();
			let shown = 0;
			cards.forEach( ( card ) => {
				const ok = ( ! picked || card.classList.contains( picked ) ) && ( ! words || card.textContent.toLowerCase().indexOf( words ) > -1 );
				card.classList.toggle( 'fx-hide', ! ok );
				shown += ok ? 1 : 0;
			} );
			all( '.fx-o', list ).forEach( ( b ) => b.setAttribute( 'aria-pressed', b.dataset.slug === picked ) );
			const top = root.querySelector( '.fx-n' );
			if ( top ) {
				top.textContent = 'แสดง ';
				const strong = document.createElement( 'b' );
				strong.textContent = shown + ' หลักสูตร';
				top.append( strong );
				if ( picked ) {
					top.append( tag( 'fx-tag', names[ picked ] || picked, 'clear' ) );
				}
				if ( words ) {
					top.append( tag( 'fx-tag', '“' + words + '”', 'clearq' ) );
				}
			}
			const clear = root.querySelector( '.fx-clr' );
			if ( clear ) {
				clear.hidden = ! ( picked || words );
			}
			const empty = root.querySelector( '.fx-empty' );
			if ( empty ) {
				empty.classList.toggle( 'on', shown === 0 );
			}
		};
		const count = {};
		cards.forEach( ( card ) => topics( card ).forEach( ( k ) => ( count[ k ] = ( count[ k ] || 0 ) + 1 ) ) );
		list.textContent = '';
		groups.forEach( ( g ) => {
			const rows = Object.keys( count )
				.filter( ( k ) => k.indexOf( g[ 0 ] + '-' ) === 0 )
				.map( ( k ) => ( { k, name: names[ k ] || k.slice( g[ 0 ].length + 1 ), n: count[ k ] } ) )
				.sort( ( a, b ) => b.n - a.n || a.name.localeCompare( b.name ) );
			if ( ! rows.length ) {
				return;
			}
			const group = document.createElement( 'div' );
			group.className = 'fx-g';
			const title = document.createElement( 'p' );
			title.className = 'fx-gt';
			title.textContent = g[ 1 ];
			group.append( title );
			rows.forEach( ( row ) => {
				const button = document.createElement( 'button' );
				button.type = 'button';
				button.className = 'fx-o';
				button.dataset.slug = row.k;
				button.setAttribute( 'aria-pressed', 'false' );
				const mark = document.createElement( 'span' );
				mark.className = 'bx';
				mark.setAttribute( 'aria-hidden', 'true' );
				const n = document.createElement( 'i' );
				n.textContent = row.n;
				button.append( mark, row.name, n );
				group.append( button );
			} );
			list.append( group );
		} );
		root.addEventListener( 'click', ( event ) => {
			const option = event.target.closest( '.fx-o' );
			if ( option ) {
				event.preventDefault();
				picked = picked === option.dataset.slug ? null : option.dataset.slug;
				apply();
			} else if ( event.target.closest( '[data-clear]' ) ) {
				picked = null;
				apply();
			} else if ( event.target.closest( '.fx-clr' ) ) {
				picked = null;
				if ( field ) {
					field.value = '';
				}
				apply();
			} else if ( event.target.closest( '[data-clearq]' ) && field ) {
				field.value = '';
				apply();
				field.focus();
			}
		} );
		if ( field ) {
			field.addEventListener( 'input', apply );
		}
		apply();
	}

	// Light text (weight 300) reads at 400 on pages of this design. Their content carries that mark already;
	// rows and forms drawn after load (filters, enquiry form, lists built by a page script) get it here.
	// A page with no such mark is one of the pages that keep light text.
	function steady() {
		if ( ! document.querySelector( 'main.hri-v2 .hri-w4' ) ) {
			return;
		}
		document.querySelectorAll( 'main.hri-v2 *:not(.hri-w4):not([data-hf])' ).forEach( function ( el ) {
			if ( 'I' === el.tagName || el.closest( 'svg' ) ) {
				return;
			}
			var own = '';
			for ( var c = el.firstChild; c; c = c.nextSibling ) {
				if ( 3 === c.nodeType ) {
					own += c.nodeValue;
				}
			}
			if ( ! own.trim() ) {
				return;
			}
			el.setAttribute( 'data-hf', '1' );
			if ( parseInt( getComputedStyle( el ).fontWeight, 10 ) <= 300 ) {
				el.classList.add( 'hri-w4' );
			}
		} );
	}
	steady();
	document.addEventListener( 'DOMContentLoaded', steady );
	addEventListener( 'load', steady );
	setTimeout( steady, 1500 );
}() );
