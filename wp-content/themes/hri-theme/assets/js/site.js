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
			const m = /^d-([a-z0-9]+(?:-[a-z0-9]+)*?)(?:--([\w-]+))?$/.exec( name );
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
	const icon = ( d ) => '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' + d + '"/></svg>';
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
			pause.innerHTML = p ? icon( 'M6 4v16l13-8z' ) : icon( 'M8 5v14M16 5v14' );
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
}() );
