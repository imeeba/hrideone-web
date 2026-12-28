/**
 * Strategy pages (template "page-strategy"): the small behaviours of the page.
 * Markup comes from core blocks; this file adds only what reacts (stage buttons, progress marks) and never content.
 */
( () => {
	const page = document.querySelector( 'main.ts' );
	if ( ! page ) {
		return;
	}
	const $ = ( selector, root = page ) => root.querySelector( selector );
	const $$ = ( selector, root = page ) => Array.from( root.querySelectorAll( selector ) );
	const calm = matchMedia( '(prefers-reduced-motion: reduce)' ).matches;
	const phone = () => innerWidth < 768;
	const make = ( tag, className, html = '' ) => {
		const node = document.createElement( tag );
		node.className = className;
		node.innerHTML = html;
		return node;
	};
	const onScroll = ( run ) => {
		let frame = 0;
		const queue = () => {
			if ( ! frame ) {
				frame = requestAnimationFrame( () => {
					frame = 0;
					run();
				} );
			}
		};
		addEventListener( 'scroll', queue, { passive: true } );
		addEventListener( 'resize', queue );
		run();
	};
	page.classList.add( 'is-live' );

	/* The site header slides away on the way down and returns on the way up; the scope menu sticks under it. */
	const header = document.querySelector( 'header.wp-block-template-part' );
	const adminBar = () => {
		const bar = document.getElementById( 'wpadminbar' );
		return bar && getComputedStyle( bar ).position === 'fixed' ? bar.offsetHeight : 0;
	};
	const measure = () => {
		let top = adminBar();
		if ( header && ! document.body.classList.contains( 'hri-hdhide' ) ) {
			const style = getComputedStyle( header );
			if ( style.display !== 'none' && ( style.position === 'sticky' || style.position === 'fixed' ) ) {
				top = ( parseFloat( style.top ) || 0 ) + header.offsetHeight;
			}
		}
		document.documentElement.style.setProperty( '--hh', top + 'px' );
	};
	document.body.classList.add( 'hri-pagenav' );
	let lastY = scrollY;
	addEventListener(
		'scroll',
		() => {
			const y = scrollY;
			if ( Math.abs( y - lastY ) < 6 ) {
				return;
			}
			const menuOpen = header && header.querySelector( '.is-menu-open, [aria-expanded="true"]' );
			document.body.classList.toggle( 'hri-hdhide', y > lastY && y > 320 && ! menuOpen );
			lastY = y;
			measure();
		},
		{ passive: true }
	);
	addEventListener( 'resize', measure );
	addEventListener( 'load', measure );
	measure();

	/* The scope menu marks the page it is on. */
	$$( '.ts-ring .is-current a, .ts-sibling.is-current a' ).forEach( ( link ) => link.setAttribute( 'aria-current', 'page' ) );

	/* The opening picture drifts a little; the same picture stays behind it, so its edges never show the bare colour. */
	const hero = $( '.ts-hero' );
	const backdrop = hero && $( '.wp-block-cover__image-background', hero );
	if ( backdrop ) {
		hero.style.backgroundImage = backdrop.style.backgroundImage;
	}

	/* Floating contact button (wide screens) and contact bar (phones): shown once the hero is scrolled past. */
	const contact = Array.from( document.querySelectorAll( '.ts-fab, .ts-bar' ) );
	onScroll( () => {
		const past = ! hero || hero.getBoundingClientRect().bottom < 80;
		contact.forEach( ( node ) => node.classList.toggle( 'is-in', past ) );
	} );

	/* The closing line comes in when it is reached. */
	const seen = new IntersectionObserver(
		( entries ) =>
			entries.forEach( ( entry ) => {
				if ( entry.isIntersecting ) {
					entry.target.classList.add( 'is-in' );
					seen.unobserve( entry.target );
				}
			} ),
		{ threshold: 0.15 }
	);
	$$( '.ts-close > *' ).forEach( ( node ) => seen.observe( node ) );

	/*
	 * A block that stays in view on a phone while the reader scrolls through its stages (the live site's "pin"):
	 * the block is wrapped in a tall box and sticks under the scope menu; every part of the scroll is one stage.
	 */
	const pin = ( { parts, count, show, under = null, always = false } ) => {
		let wrap = null;
		let block = null;
		let step = 0;
		let fits = false;
		let current = -1;
		const undo = () => {
			if ( wrap ) {
				parts.forEach( ( part ) => wrap.parentNode.insertBefore( part, wrap ) );
				wrap.remove();
				wrap = null;
			}
		};
		const setup = () => {
			undo();
			current = -1;
			fits = false;
			if ( ! phone() ) {
				return;
			}
			const menu = $( '.ts-stick' );
			// The menu's resting place, not where its slide under the header happens to be right now.
			const top = parseFloat( getComputedStyle( document.documentElement ).getPropertyValue( '--hh' ) ) || 0;
			const offset = under ? under() : menu ? top + menu.getBoundingClientRect().height : 0;
			wrap = make( 'div', 'ts-pin' );
			block = make( 'div', 'ts-pin__block' );
			parts[ 0 ].parentNode.insertBefore( wrap, parts[ 0 ] );
			wrap.appendChild( block );
			parts.forEach( ( part ) => block.appendChild( part ) );
			const room = innerHeight - offset;
			const height = block.getBoundingClientRect().height;
			step = Math.round( innerHeight * 0.55 );
			fits = ! calm && height <= room - 12;
			if ( fits ) {
				wrap.style.height = Math.round( height + count * step ) + 'px';
				block.style.position = 'sticky';
				block.style.zIndex = '1';
				block.style.top = Math.round( offset + Math.max( 0, ( room - height ) / 2 ) ) + 'px';
			}
		};
		const update = () => {
			if ( ! wrap || ! ( fits || always ) ) {
				return;
			}
			const box = wrap.getBoundingClientRect();
			// A block too tall to stay in view is not held: its stages follow the scroll through its own height.
			const turn = fits ? ( parseFloat( block.style.top ) - box.top ) / step + 0.001 : ( innerHeight * 0.55 - box.top ) / ( box.height / count );
			const stage = Math.max( 0, Math.min( count - 1, Math.floor( turn ) ) );
			if ( stage !== current ) {
				current = stage;
				show( stage );
			}
		};
		let width = innerWidth;
		let timer = 0;
		addEventListener( 'resize', () => {
			clearTimeout( timer );
			timer = setTimeout( () => {
				if ( Math.abs( innerWidth - width ) < 2 && phone() ) {
					return;
				}
				width = innerWidth;
				setup();
				update();
			}, 250 );
		} );
		return {
			start() {
				setup();
				onScroll( update );
			},
		};
	};

	/* Culture: five stages on a ring. A stage button shows its card; on a phone the stages follow the scroll. */
	const cycle = $( '.ts-cycle' );
	if ( cycle ) {
		const ring = $( '.ts-cycle__ring', cycle );
		const steps = $$( '.ts-cycle__step', cycle );
		const arcs = $$( '.ts-cycle__arcs circle', cycle ).slice( 0, steps.length );
		const nodes = steps.map( ( step, index ) => {
			const number = String( index + 1 ).padStart( 2, '0' );
			const angle = ( -90 + ( index * 360 ) / steps.length ) * ( Math.PI / 180 );
			const node = make( 'button', 'ts-cycle__node', `<span>${ number }</span><b></b>` );
			node.type = 'button';
			node.lastChild.textContent = $( 'h3', step ).textContent;
			node.style.left = 50 + 40 * Math.cos( angle ) + '%';
			node.style.top = 50 + 40 * Math.sin( angle ) + '%';
			ring.appendChild( node );
			step.dataset.n = number;
			step.appendChild( make( 'div', 'ts-cycle__bar', steps.map( ( _, i ) => `<i${ i <= index ? ' class="is-on"' : '' }></i>` ).join( '' ) ) ).setAttribute( 'aria-hidden', 'true' );
			return node;
		} );
		const show = ( stage ) => {
			nodes.forEach( ( node, index ) => {
				node.classList.toggle( 'is-done', index < stage );
				node.classList.toggle( 'is-on', index === stage );
				node.setAttribute( 'aria-pressed', index === stage ? 'true' : 'false' );
			} );
			steps.forEach( ( step, index ) => step.classList.toggle( 'is-on', index === stage ) );
			arcs.forEach( ( arc, index ) => {
				const lit = index < stage;
				arc.setAttribute( 'stroke', lit ? 'url(#cg)' : 'rgba(255,255,255,.12)' );
				arc.setAttribute( 'stroke-width', lit ? 0.9 : 0.5 );
				arc.style.filter = lit ? 'drop-shadow(0 0 1.5px #13B4BC)' : '';
			} );
		};
		nodes.forEach( ( node, index ) => node.addEventListener( 'click', () => show( index ) ) );
		cycle.classList.add( 'is-live' );
		show( 0 );
		// A stage chosen by hand stays until the scroll reaches another one, as on the live site.
		const pinned = pin( { parts: [ ring, $( '.ts-cycle__steps', cycle ) ], count: steps.length, show } );
		const begin = () => setTimeout( () => pinned.start(), 300 );
		if ( document.readyState === 'complete' ) {
			begin();
		} else {
			addEventListener( 'load', begin );
		}
	}
	/* How far a block has come up the screen: 0 as it enters near the bottom, 1 half a screen later. */
	const progress = ( node ) => ( calm ? 1 : Math.max( 0, Math.min( 1, ( innerHeight * 0.85 - node.getBoundingClientRect().top ) / ( innerHeight * 0.5 ) ) ) );

	/* Business: the line beside the three steps fills with the scroll, and the ring counts ninety days. */
	const path = $( '.ts-path' );
	if ( path ) {
		const steps = $( '.ts-path__steps', path );
		const cards = $$( '.ts-path__step', path );
		const dots = $$( '.ts-path__dots circle', path );
		const count = $( '.ts-path__count strong', path );
		const days = dots.length;
		let shown = -1;
		path.classList.add( 'is-live' );
		const draw = () => {
			const q = progress( steps );
			path.style.setProperty( '--p', q );
			cards.forEach( ( card, index ) => card.classList.toggle( 'is-on', q >= index / cards.length ) );
			const day = Math.round( days * Math.min( 1, q * 1.15 ) );
			if ( day === shown ) {
				return;
			}
			shown = day;
			count.textContent = day;
			dots.forEach( ( dot, index ) => {
				const third = days / 3;
				dot.setAttribute( 'fill', index < day ? ( index < third ? '#13B4BC' : index < 2 * third ? '#8fe3e6' : '#E8C268' ) : 'rgba(255,255,255,.14)' );
				dot.style.filter = index === day - 1 ? 'drop-shadow(0 0 8px #E8C268)' : '';
			} );
		};
		onScroll( draw );
		addEventListener( 'resize', draw );
		draw();
	}

	/* Technology: the line through the seven stops fills with the scroll; sparks run along it and waste falls off. */
	const flow = $( '.ts-flow' );
	if ( flow ) {
		const rail = $( '.ts-flow__rail', flow );
		const stops = $$( '.ts-flow__node', flow );
		const line = make( 'div', 'ts-flow__line', '<i></i>' );
		line.setAttribute( 'aria-hidden', 'true' );
		[ 0, 1.1, 2.2, 3.3 ].forEach( ( delay ) => {
			line.appendChild( make( 'span', 'ts-flow__spark' ) ).style.animationDelay = delay + 's';
		} );
		[ 8, 14, 21, 27, 33, 39 ].forEach( ( left, index ) => {
			const waste = line.appendChild( make( 'span', 'ts-flow__waste' ) );
			waste.style.left = left + '%';
			waste.style.animationDelay = index * 0.5 + 's';
		} );
		rail.insertBefore( line, rail.firstChild );
		flow.classList.add( 'is-live' );
		onScroll( () => {
			const q = progress( rail );
			flow.style.setProperty( '--p', q );
			stops.forEach( ( stop, index ) => stop.classList.toggle( 'is-on', q >= index / 6.2 ) );
		} );
	}

	/* People: the picture follows the chosen line of the problems list; left alone, the list moves on by itself. */
	const problems = $( '.ts-problems' );
	if ( problems ) {
		const pictures = $$( '.ts-problems__picture', problems );
		const lines = $$( '.ts-problems__list li', problems );
		const bar = $( '.ts-problems__pictures', problems ).appendChild( make( 'span', 'ts-problems__progress', '<i></i>' ) ).firstChild;
		const every = 4000;
		let current = 0;
		let chosen = false;
		let visible = false;
		let since = 0;
		const show = ( index ) => {
			current = index;
			pictures.forEach( ( picture, i ) => picture.classList.toggle( 'is-on', i === index ) );
			lines.forEach( ( line, i ) => line.classList.toggle( 'is-on', i === index ) );
			since = performance.now();
		};
		const choose = ( index ) => {
			chosen = true;
			show( index );
			bar.style.width = '0';
		};
		lines.forEach( ( line, index ) => {
			line.tabIndex = 0;
			line.addEventListener( 'mouseenter', () => choose( index ) );
			line.addEventListener( 'click', () => choose( index ) );
			line.addEventListener( 'keydown', ( event ) => {
				if ( event.key === 'Enter' || event.key === ' ' ) {
					event.preventDefault();
					choose( index );
				}
			} );
		} );
		problems.classList.add( 'is-live' );
		show( 0 );
		new IntersectionObserver( ( entries ) => {
			visible = entries[ 0 ].isIntersecting;
			if ( visible ) {
				since = performance.now();
			}
		} ).observe( problems );
		const tick = ( now ) => {
			if ( visible && ! chosen && ! calm ) {
				let part = ( now - since ) / every;
				if ( part >= 1 ) {
					show( ( current + 1 ) % lines.length );
					part = 0;
				}
				bar.style.width = part * 100 + '%';
			}
			requestAnimationFrame( tick );
		};
		requestAnimationFrame( tick );
		const pinned = pin( { parts: [ problems ], count: lines.length, show: choose } );
		const begin = () => setTimeout( () => pinned.start(), 300 );
		if ( document.readyState === 'complete' ) {
			begin();
		} else {
			addEventListener( 'load', begin );
		}
	}

	/* People: four symptoms drift towards the one cause as the stage comes up the screen; a line joins each to it. */
	const converge = $( '.ts-converge' );
	if ( converge ) {
		const stage = $( '.ts-converge__stage', converge );
		const symptoms = $$( '.ts-converge__symptom', stage );
		const ns = 'http://www.w3.org/2000/svg';
		const drawing = document.createElementNS( ns, 'svg' );
		drawing.setAttribute( 'class', 'ts-converge__lines' );
		drawing.setAttribute( 'viewBox', '0 0 100 100' );
		drawing.setAttribute( 'preserveAspectRatio', 'none' );
		drawing.setAttribute( 'aria-hidden', 'true' );
		drawing.innerHTML = '<defs><linearGradient id="ts-converge-line" x1="0" x2="1"><stop offset="0" stop-color="#3ad2dd"/><stop offset="1" stop-color="#077e60"/></linearGradient></defs>';
		const joins = symptoms.map( () => drawing.appendChild( document.createElementNS( ns, 'path' ) ) );
		stage.insertBefore( drawing, stage.firstChild );
		const from = () => ( phone() ? [ [ 28, 6 ], [ 72, 20 ], [ 28, 80 ], [ 72, 94 ] ] : [ [ 14, 16 ], [ 86, 20 ], [ 12, 82 ], [ 88, 80 ] ] );
		const to = () => ( phone() ? [ [ 26, 12 ], [ 74, 12 ], [ 26, 88 ], [ 74, 88 ] ] : [ [ 27, 24 ], [ 73, 24 ], [ 27, 76 ], [ 73, 76 ] ] );
		const place = ( p ) => {
			converge.style.setProperty( '--p', p );
			const width = stage.clientWidth;
			const height = stage.clientHeight;
			const a = from();
			const b = to();
			const radius = ( phone() ? 95 : 130 ) * ( 0.72 + 0.28 * p ) + 4;
			symptoms.forEach( ( symptom, index ) => {
				const x = a[ index ][ 0 ] + ( b[ index ][ 0 ] - a[ index ][ 0 ] ) * p;
				const y = a[ index ][ 1 ] + ( b[ index ][ 1 ] - a[ index ][ 1 ] ) * p;
				symptom.style.left = x + '%';
				symptom.style.top = y + '%';
				const dx = ( x / 100 ) * width - width / 2;
				const dy = ( y / 100 ) * height - height / 2;
				const far = Math.hypot( dx, dy ) || 1;
				const endX = ( ( width / 2 + ( dx / far ) * radius ) / width ) * 100;
				const endY = ( ( height / 2 + ( dy / far ) * radius ) / height ) * 100;
				const join = joins[ index ];
				join.setAttribute( 'd', 'M' + x + ' ' + y + ' Q ' + ( x + endX ) / 2 + ' ' + y + ' ' + endX + ' ' + endY );
				const length = join.getTotalLength();
				join.style.strokeDasharray = length + ' ' + length;
				join.style.strokeDashoffset = length * ( 1 - Math.min( 1, p * 1.2 ) );
				join.style.opacity = 0.3 + 0.7 * p;
			} );
		};
		let last = -1;
		const follow = () => {
			let p = 1;
			if ( ! calm ) {
				const box = stage.getBoundingClientRect();
				const start = innerHeight * 0.85;
				const end = innerHeight * 0.5 - box.height / 2;
				p = Math.max( 0, Math.min( 1, ( start - box.top ) / ( start - end ) ) );
				p = p * p * ( 3 - 2 * p );
			}
			if ( Math.abs( p - last ) > 0.002 ) {
				last = p;
				place( p );
			}
		};
		addEventListener( 'resize', () => {
			last = -1;
		} );
		onScroll( follow );
	}

	/* People: the dots of the index start in the middle and move to their scores when the chart is seen. */
	const index = $( '.ts-index' );
	if ( index ) {
		const dots = [];
		$$( 'svg.ts-index__track', index ).forEach( ( drawing ) => {
			const track = make( 'div', 'ts-index__track' );
			track.setAttribute( 'aria-hidden', 'true' );
			Array.from( drawing.querySelectorAll( 'circle' ) ).forEach( ( circle ) => {
				const dot = track.appendChild( make( 'span', 'ts-index__dot' ) );
				dot.style.color = circle.getAttribute( 'fill' );
				dot.style.left = '50%';
				dots.push( [ dot, circle.getAttribute( 'cx' ) ] );
			} );
			drawing.replaceWith( track );
		} );
		const score = () => dots.forEach( ( [ dot, left ] ) => ( dot.style.left = left ) );
		const watch = new IntersectionObserver(
			( entries ) => {
				if ( entries.some( ( entry ) => entry.isIntersecting ) ) {
					score();
					watch.disconnect();
				}
			},
			{ threshold: 0.35 }
		);
		watch.observe( index );
	}

	/* ----- Transformation Solutions (template "page-grand") ----- */

	/* Pieces of its sections rise into place when they are reached, one after the other. */
	const rising = $$(
		'.ts-stats > *, .ts-quote > :not(.ts-chips), .ts-diagram > *, .ts-pillar, .ts-partners > .ts-kicker, .ts-partners > h2'
	);
	rising.forEach( ( node ) => {
		node.classList.add( 'ts-rise' );
		node.style.setProperty( '--d', Math.min( Array.from( node.parentElement.children ).indexOf( node ), 6 ) );
	} );

	/* Japanese Concept: here the turn is counted among pieces of one kind (cards, rows, columns of text). */
	$$( '.ts-thesis > *, .ts-ways > .ts-kicker, .ts-way, .ts-programs > *' ).forEach( ( node ) => {
		let turn = 0;
		for ( let before = node.previousElementSibling; before && before.tagName === node.tagName && before.className === node.className; before = before.previousElementSibling ) {
			turn++;
		}
		node.classList.add( 'ts-rise' );
		node.style.setProperty( '--d', node.tagName === 'H2' ? 1 : turn );
		rising.push( node );
	} );

	/* A figure counts up to its number the first time it is seen. */
	const countUp = ( node ) => {
		const text = node.firstChild;
		const parts = text && text.nodeType === 3 && text.nodeValue.match( /^(\D*)(\d+)(.*)$/ );
		if ( ! parts || calm ) {
			return;
		}
		const to = Number( parts[ 2 ] );
		const from = to > 1000 ? to - 60 : 0;
		let start = 0;
		const frame = ( now ) => {
			start = start || now;
			const done = Math.min( 1, ( now - start ) / 1600 );
			text.nodeValue = parts[ 1 ] + Math.round( from + ( to - from ) * ( 1 - Math.pow( 1 - done, 3 ) ) ) + parts[ 3 ];
			if ( done < 1 ) {
				requestAnimationFrame( frame );
			}
		};
		text.nodeValue = parts[ 1 ] + from + parts[ 3 ];
		requestAnimationFrame( frame );
	};

	/* The drawing lights its four scopes in turn: quickly once, then slowly for as long as the page is open. */
	const lightUp = ( drawing ) => {
		const nodes = $$( '.ts-diagram__node', drawing );
		if ( calm ) {
			nodes.forEach( ( node ) => node.classList.add( 'is-on' ) );
			return;
		}
		let turn = 0;
		const step = () => {
			nodes.forEach( ( node, index ) => node.classList.toggle( 'is-on', index === turn % nodes.length ) );
			turn++;
			setTimeout( step, turn < nodes.length ? 700 : 2400 );
		};
		step();
	};

	const reached = new IntersectionObserver(
		( entries ) =>
			entries.forEach( ( entry ) => {
				if ( ! entry.isIntersecting ) {
					return;
				}
				const node = entry.target;
				node.classList.add( 'is-in' );
				if ( node.classList.contains( 'ts-stat' ) ) {
					countUp( node );
				}
				if ( node.classList.contains( 'ts-diagram__drawing' ) ) {
					lightUp( node );
				}
				reached.unobserve( node );
			} ),
		{ threshold: 0.18, rootMargin: '0px 0px -6% 0px' }
	);
	rising.forEach( ( node ) => reached.observe( node ) );

	/* Partner logos pass by in one endless row: the row is repeated until it is long enough to loop. */
	$$( '.ts-logos' ).forEach( ( gallery ) => {
		const logos = $$( 'figure', gallery );
		if ( ! logos.length ) {
			return;
		}
		const track = make( 'div', 'ts-logos__track' );
		let copies = Math.max( 2, Math.ceil( 48 / logos.length ) );
		copies += copies % 2;
		for ( let copy = 0; copy < copies; copy++ ) {
			logos.forEach( ( logo ) => {
				const node = copy ? logo.cloneNode( true ) : logo;
				const picture = $( 'img', node );
				if ( picture ) {
					picture.loading = 'eager';
					picture.removeAttribute( 'srcset' );
					picture.removeAttribute( 'sizes' );
					if ( copy ) {
						picture.alt = '';
					}
				}
				if ( copy ) {
					node.setAttribute( 'aria-hidden', 'true' );
				}
				track.appendChild( node );
			} );
		}
		gallery.appendChild( track );
		gallery.classList.add( 'is-live' );
	} );

	/*
	 * DO WA KEI (the executive journey page). Its sections: cards with two sides, one question, a bowl with four
	 * seams, a path with three stops, three parts, and an apply button that floats.
	 */
	const gate = $( '.ts-gate' );
	// Live's own measure for a block it pins on a phone: the header's height (80px at most) and the admin bar.
	const underHeader = () => {
		const bar = document.getElementById( 'wpadminbar' );
		return Math.min( header ? header.getBoundingClientRect().height : 0, 80 ) + ( bar ? bar.offsetHeight : 0 );
	};
	const pressable = ( node, role, run ) => {
		node.setAttribute( 'role', role );
		node.tabIndex = 0;
		node.addEventListener( 'click', run );
		node.addEventListener( 'keydown', ( event ) => {
			if ( event.key === 'Enter' || event.key === ' ' ) {
				event.preventDefault();
				run();
			}
		} );
	};
	const pinWhenLoaded = ( options ) => {
		const pinned = pin( { under: underHeader, always: true, ...options } );
		const begin = () => setTimeout( () => pinned.start(), 300 );
		if ( document.readyState === 'complete' ) {
			begin();
		} else {
			addEventListener( 'load', begin );
		}
	};

	/* The switch turns every card to its other side. On a phone one card shows at a time and the scroll turns it. */
	const ask = $( '.ts-ask' );
	const backs = $$( '.ts-turn__back' );
	if ( ask ) {
		const modes = $$( '.ts-ask__modes .wp-block-button__link', ask );
		const holder = $( '.ts-ask__cards', ask );
		const cards = $$( '.ts-turn', ask );
		const dots = make( 'div', 'ts-ask__dots', cards.map( () => '<i></i>' ).join( '' ) );
		dots.setAttribute( 'aria-hidden', 'true' );
		holder.parentNode.insertBefore( dots, holder );
		const far = ( on ) => {
			ask.classList.toggle( 'is-far', on );
			modes.forEach( ( mode, index ) => mode.setAttribute( 'aria-pressed', String( ( index === 1 ) === on ) ) );
			cards.forEach( ( card ) => {
				card.firstElementChild.inert = on;
				card.lastElementChild.inert = ! on;
			} );
		};
		const bring = ( turn ) => {
			cards.forEach( ( card, index ) => card.classList.toggle( 'is-now', index === turn ) );
			Array.from( dots.children ).forEach( ( dot, index ) => dot.classList.toggle( 'is-on', index === turn ) );
		};
		modes.forEach( ( mode, index ) => mode.addEventListener( 'click', () => far( index === 1 ) ) );
		far( false );
		bring( 0 );
		pinWhenLoaded( {
			parts: [ $( '.ts-ask__modes', ask ), dots, holder ],
			count: cards.length * 2,
			show: ( stage ) => {
				far( stage % 2 === 1 );
				bring( Math.floor( stage / 2 ) );
			},
		} );
	}

	/* One question: the answer chosen names the dimension to begin with, read from the back of its card. */
	const check = $( '.ts-check' );
	if ( check && backs.length ) {
		const list = $( '.ts-check__options', check );
		const options = $$( 'li', list );
		const result = $( '.ts-check__result', check );
		const title = $( 'h3', result );
		const line = make( 'p', 'ts-check__line' );
		const text = make( 'p', 'ts-check__text' );
		const meter = make( 'div', 'ts-check__meter', backs.map( () => '<i></i>' ).join( '' ) );
		meter.setAttribute( 'aria-hidden', 'true' );
		title.after( line, text, meter );
		list.setAttribute( 'role', 'radiogroup' );
		result.setAttribute( 'aria-live', 'polite' );
		options.forEach( ( option, choice ) => {
			option.setAttribute( 'aria-checked', 'false' );
			pressable( option, 'radio', () => {
				const back = backs[ choice ];
				if ( ! back ) {
					return;
				}
				const read = ( selector ) => ( $( selector, back ) || {} ).textContent || '';
				const place = parseInt( read( '.ts-turn__number' ), 10 ) - 1;
				options.forEach( ( other, index ) => {
					other.classList.toggle( 'is-on', index === choice );
					other.setAttribute( 'aria-checked', String( index === choice ) );
				} );
				title.textContent = read( 'h4' );
				line.textContent = read( '.ts-turn__line' );
				text.textContent = read( 'p:not(.ts-turn__number, .ts-turn__line)' );
				Array.from( meter.children ).forEach( ( mark, index ) => mark.classList.toggle( 'is-on', index === place ) );
				result.classList.add( 'is-picked' );
			} );
		} );
	}

	/* The bowl: a dimension opened mends one seam with gold. Until one is opened by hand the scroll opens them in turn. */
	const bowl = $( '.ts-bowl' );
	if ( bowl ) {
		const stage = $( '.ts-bowl__stage', bowl );
		const dims = $$( '.ts-dim', bowl );
		const seams = $$( '.ts-bowl__gold', bowl );
		const tally = $( '.ts-bowl__count', bowl );
		const word = tally ? tally.textContent.split( '·' )[ 0 ].trim() : '';
		let done = [];
		let byHand = false;
		/*
		 * The live site lets a card rise under the pointer only when the card is a tall one as the page loads
		 * (its line of text takes two rows), and never on a phone. The same cards rise here.
		 */
		const rise = () => {
			if ( ! phone() ) {
				dims.forEach( ( dim ) => dim.classList.toggle( 'is-card', dim.getBoundingClientRect().height >= 120 ) );
			}
		};
		if ( document.readyState === 'complete' ) {
			rise();
		} else {
			addEventListener( 'load', rise );
		}
		const draw = ( last ) => {
			seams.forEach( ( seam, index ) => seam.classList.toggle( 'is-on', done.includes( index ) ) );
			dims.forEach( ( dim, index ) => {
				dim.classList.toggle( 'is-on', index === last );
				dim.setAttribute( 'aria-expanded', String( index === last ) );
			} );
			if ( tally ) {
				tally.textContent = word + ' · ' + ( done.length === dims.length ? 'COMPLETE' : done.length + '/' + dims.length );
			}
		};
		const open = ( index ) => {
			byHand = true;
			if ( ! done.includes( index ) ) {
				done.push( index );
			}
			draw( index );
		};
		dims.forEach( ( dim, index ) => pressable( dim, 'button', () => open( index ) ) );
		draw( -1 );
		onScroll( () => {
			if ( byHand ) {
				return;
			}
			const box = stage.getBoundingClientRect();
			const through = calm ? 1 : ( innerHeight * 0.75 - box.top ) / ( box.height * 0.9 );
			const reachedCount = Math.max( 0, Math.min( dims.length, Math.floor( through * dims.length + 0.001 ) ) );
			if ( reachedCount !== done.length ) {
				done = dims.map( ( _, index ) => index ).slice( 0, reachedCount );
				draw( reachedCount ? reachedCount - 1 : -1 );
			}
		} );
		pinWhenLoaded( { parts: [ stage ], count: dims.length, show: open } );
	}

	/* The path draws itself as it comes up the screen, and each stop lights when the line reaches it. */
	const journey = $( '.ts-journey' );
	if ( journey ) {
		const path = $( '.ts-journey__path', journey );
		const stops = $$( '.ts-journey__stop', journey );
		const marks = stops.length === 3 ? [ 0.3, 0.62, 0.98 ] : stops.map( ( _, index ) => ( index + 1 ) / stops.length - 0.02 );
		if ( path ) {
			onScroll( () => {
				const box = path.getBoundingClientRect();
				const through = calm ? 1 : Math.max( 0, Math.min( 1, ( innerHeight * 0.85 - box.top ) / ( innerHeight * 0.6 ) ) );
				path.style.setProperty( '--po', 1100 * ( 1 - through ) );
				stops.forEach( ( stop, index ) => stop.classList.toggle( 'is-on', through >= marks[ index ] ) );
			} );
		}

		/* A drawing is sketched line by line when it is shown. */
		const sketch = ( drawing ) => {
			if ( calm ) {
				return;
			}
			$$( 'path, circle, ellipse', drawing ).forEach( ( shape ) => {
				if ( getComputedStyle( shape ).stroke === 'none' || shape.closest( '[stroke-dasharray]' ) ) {
					return;
				}
				let length = 0;
				try {
					length = shape.getTotalLength();
				} catch ( error ) {
					length = 0;
				}
				if ( ! length ) {
					return;
				}
				shape.style.transition = 'none';
				shape.style.strokeDasharray = length;
				shape.style.strokeDashoffset = length;
				shape.getBoundingClientRect();
				shape.style.transition = 'stroke-dashoffset 1.6s cubic-bezier(.4,0,.2,1)';
				shape.style.strokeDashoffset = 0;
				setTimeout( () => {
					shape.style.strokeDasharray = '';
					shape.style.strokeDashoffset = '';
				}, 1700 );
			} );
		};
		const shown = new IntersectionObserver(
			( entries ) =>
				entries.forEach( ( entry ) => {
					if ( entry.isIntersecting ) {
						const drawing = $( '.ts-leg__drawing.is-on', entry.target );
						if ( drawing ) {
							sketch( drawing );
						}
						shown.unobserve( entry.target );
					}
				} ),
			{ threshold: 0.35 }
		);

		/* A part: the line chosen (a click, or the pointer over it) shows its drawing and its name. */
		$$( '.ts-leg', journey ).forEach( ( leg ) => {
			const scene = $( '.ts-leg__scene', leg );
			const drawings = $$( '.ts-leg__drawing', leg );
			const names = $$( '.ts-leg__name', leg );
			const lines = $$( 'li', leg );
			const dots = make( 'div', 'ts-leg__dots', drawings.map( () => '<i></i>' ).join( '' ) );
			dots.setAttribute( 'aria-hidden', 'true' );
			( $( '.wp-block-cover__inner-container', scene ) || scene ).appendChild( dots );
			const choose = ( turn ) => {
				drawings.forEach( ( drawing, index ) => {
					drawing.classList.toggle( 'is-on', index === turn );
					if ( index === turn ) {
						sketch( drawing );
					}
				} );
				names.forEach( ( name, index ) => name.classList.toggle( 'is-on', index === turn ) );
				Array.from( dots.children ).forEach( ( dot, index ) => dot.classList.toggle( 'is-on', index === turn ) );
				lines.forEach( ( line, index ) => {
					line.classList.toggle( 'is-on', index === turn );
					line.setAttribute( 'aria-pressed', String( index === turn ) );
				} );
			};
			lines.forEach( ( line, index ) => {
				pressable( line, 'button', () => choose( index ) );
				line.addEventListener( 'mouseenter', () => {
					if ( matchMedia( '(hover: hover)' ).matches ) {
						choose( index );
					}
				} );
			} );
			choose( 0 );
			shown.observe( scene );
			pinWhenLoaded( { parts: [ leg ], count: lines.length, show: choose } );
		} );
	}

	/* The apply button floats once the opening is passed, and steps aside while the apply section is on screen. */
	const dock = $( '.ts-dock' );
	if ( dock && gate ) {
		const first = $( '.wp-block-button__link', gate ) || gate;
		const apply = document.getElementById( 'apply' );
		onScroll( () => {
			const box = apply ? apply.getBoundingClientRect() : null;
			const near = !! box && box.top < innerHeight && box.bottom > 0;
			const past = phone() ? first.getBoundingClientRect().bottom < 0 : gate.getBoundingClientRect().bottom < 80;
			dock.classList.toggle( 'is-in', past && ! near );
		} );
	}
	/*
	 * A catalog: every area that holds a course gets a tab, and its card among the areas chooses the same tab.
	 * The script counts each shelf, so the letter and number over an area, the number in a tab and the tag on
	 * every picture follow the courses that are in the page.
	 */
	$$( '.ts-catalog' ).forEach( ( catalog ) => {
		const areas = $$( '.ts-area', catalog );
		const shelves = $$( '.ts-shelf', catalog );
		const courses = $( '.ts-catalog__courses', catalog );
		if ( ! areas.length || ! courses ) {
			return;
		}
		const letter = ( index ) => ( areas.length > 1 ? String.fromCharCode( 65 + index ) + ' · ' : '' );
		const name = ( area ) => ( $( 'h3, h4', area ) || area ).textContent.trim();
		const held = ( index ) => ( shelves[ index ] ? $$( '.ts-course', shelves[ index ] ) : [] );
		const live = [];
		areas.forEach( ( area, index ) => {
			const cards = held( index );
			area.dataset.count = letter( index ) + ( cards.length ? cards.length + ' ' : '' ) + 'หลักสูตร';
			area.classList.toggle( 'is-empty', ! cards.length );
			cards.forEach( ( card ) => {
				const link = $( 'a', card );
				if ( link && ! $( '.ts-course__tag', link ) ) {
					link.appendChild( make( 'span', 'ts-course__tag', letter( index ) + name( area ) ) );
				}
			} );
			if ( cards.length ) {
				live.push( index );
			}
		} );
		const bar = make( 'div', 'ts-tabs' );
		bar.setAttribute( 'role', 'tablist' );
		const tabs = [];
		const choose = ( chosen ) => {
			tabs.forEach( ( [ tab, index ] ) => tab.setAttribute( 'aria-selected', String( index === chosen ) ) );
			catalog.classList.toggle( 'is-chosen', chosen >= 0 );
			areas.forEach( ( area, index ) => area.classList.toggle( 'is-on', index === chosen ) );
			shelves.forEach( ( shelf, index ) => shelf.classList.toggle( 'is-away', ( chosen >= 0 && index !== chosen ) || ! held( index ).length ) );
		};
		const tab = ( label, number, index ) => {
			const button = make( 'button', '', label + ' <i>' + number + '</i>' );
			button.type = 'button';
			button.setAttribute( 'role', 'tab' );
			button.addEventListener( 'click', () => choose( index ) );
			bar.appendChild( button );
			tabs.push( [ button, index ] );
		};
		if ( live.length > 1 ) {
			tab( 'ทั้งหมด', live.reduce( ( sum, index ) => sum + held( index ).length, 0 ), -1 );
		}
		live.forEach( ( index ) => {
			tab( name( areas[ index ] ), held( index ).length, index );
			pressable( areas[ index ], 'button', () => choose( index ) );
		} );
		bar.appendChild( make( 'span', 'ts-tabs__tip', 'เลือกด้านที่สนใจ' ) );
		courses.parentNode.insertBefore( bar, courses );
		choose( live.length > 1 ? -1 : live[ 0 ] );

		/* A link to an area chooses it and brings its tabs under the header; a link to an empty area is put away. */
		const go = ( area, smooth ) => {
			choose( areas.indexOf( area ) );
			scrollTo( { top: bar.getBoundingClientRect().top + scrollY - 140, behavior: smooth && ! calm ? 'smooth' : 'auto' } );
		};
		areas.forEach( ( area ) => {
			if ( ! area.id ) {
				return;
			}
			$$( 'a[href="#' + area.id + '"]' ).forEach( ( link ) => {
				if ( area.classList.contains( 'is-empty' ) ) {
					( link.closest( '.wp-block-button' ) || link ).hidden = true;
					return;
				}
				link.classList.add( 'ts-down' );
				link.addEventListener( 'click', ( event ) => {
					event.preventDefault();
					go( area, true );
				} );
			} );
		} );
		const fromAddress = () => {
			const area = location.hash.length > 1 && document.getElementById( location.hash.slice( 1 ) );
			if ( area && areas.includes( area ) && ! area.classList.contains( 'is-empty' ) ) {
				choose( areas.indexOf( area ) );
				setTimeout( () => go( area, false ), 60 );
			}
		};
		addEventListener( 'hashchange', fromAddress );
		fromAddress();
	} );

	if ( gate ) {
		$$( 'a[href^="#"]' ).forEach( ( link ) =>
			link.addEventListener( 'click', ( event ) => {
				const target = ! event.defaultPrevented && link.getAttribute( 'href' ).length > 1 && document.querySelector( link.getAttribute( 'href' ) );
				if ( target ) {
					event.preventDefault();
					target.scrollIntoView( { behavior: calm ? 'auto' : 'smooth' } );
				}
			} )
		);
	}
} )();
