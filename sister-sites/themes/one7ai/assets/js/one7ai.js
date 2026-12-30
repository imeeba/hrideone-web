/**
 * ONE7AI: the turning cards, the triangle and the lines behind the opening words.
 */
( ( { all, still, press, choose, stage } ) => {
	// Cards turn one by one, or together with the switch above them.
	const cards = all( '.dk-flip' );
	const sides = all( '.o7-problems .dk-switch button' );
	const turn = ( card, back ) => {
		card.classList.toggle( 'is-on', back );
		card.setAttribute( 'aria-pressed', back );
		const turned = cards.filter( ( one ) => one.classList.contains( 'is-on' ) ).length;
		sides.forEach( ( side, i ) => side.setAttribute( 'aria-pressed', turned === ( i ? cards.length : 0 ) ) );
	};
	cards.forEach( ( card ) => {
		card.setAttribute( 'aria-pressed', 'false' );
		press( card, () => turn( card, ! card.classList.contains( 'is-on' ) ) );
	} );
	sides.forEach( ( side, i ) => side.addEventListener( 'click', () => cards.forEach( ( card, k ) => setTimeout( () => turn( card, !! i ), still ? 0 : k * 80 ) ) ) );

	// The chosen solution lights its corner.
	const corners = all( '.o7-triangle .c' );
	const glow = document.querySelector( '.o7-triangle .glow' );
	const places = [ [ 40, 440 ], [ 250, 40 ], [ 460, 440 ] ];
	if ( glow ) {
		const pick = choose( all( '.o7-solutions .dk-option' ), ( place ) => {
			corners.forEach( ( corner, i ) => {
				const dot = corner.querySelector( 'circle' );
				dot.style.fill = i === place ? '#EE3524' : '#fff';
				dot.style.r = i === place ? '30px' : '20px';
			} );
			[ glow.style.cx, glow.style.cy ] = places[ place ].map( ( n ) => n + 'px' );
		} );
		corners.forEach( ( corner, i ) => corner.addEventListener( 'click', () => pick( i ) ) );
	}

	// Scattered data runs into the triangle and leaves it as three ordered lines.
	stage( document.querySelector( '[data-scene="lines"]' ), ( pen, W, H, t ) => {
		pen.clearRect( 0, 0, W, H );
		const small = W < 900;
		const s = small ? Math.min( W * 0.5, 230 ) : Math.min( W * 0.3, H * 0.56 );
		const cx = small ? W * 0.5 : W * 0.72;
		const cy = small ? H - 190 : H * 0.52;
		const h = s * 0.95;
		const count = small ? 16 : 34;
		// Faint behind the words, clear close to the triangle.
		const fade = ( colour, alpha ) => {
			const run = pen.createLinearGradient( 0, 0, cx, 0 );
			const at = ( v ) => `rgba(${ colour },${ v })`;
			const low = small ? alpha : alpha * 0.22;
			run.addColorStop( 0, at( low ) );
			run.addColorStop( 0.6, at( low ) );
			run.addColorStop( 0.82, at( alpha ) );
			return run;
		};
		const hot = fade( '255,98,80', 0.85 );
		const plain = fade( '255,255,255', 0.2 );
		for ( let i = 0; i < count; i++ ) {
			const u = i / ( count - 1 ) - 0.5;
			const end = cy + h * 0.18 + u * h * 0.42;
			const spread = small ? h * 1.1 : H * 1.05;
			pen.beginPath();
			for ( let k = 0; k <= 60; k++ ) {
				const a = k / 60;
				const x = a * ( cx - s * 0.12 );
				const e = ( 1 - a ) ** 1.4;
				const y = end + u * ( spread - h * 0.42 ) * e + Math.sin( a * 9 + t * ( 0.5 + ( i % 5 ) * 0.13 ) + i * 2.4 ) * 34 * e + Math.sin( a * 21 - t * 0.9 + i ) * 11 * e;
				pen[ k ? 'lineTo' : 'moveTo' ]( x, y );
			}
			pen.strokeStyle = i % 6 === 0 ? hot : plain;
			pen.lineWidth = i % 6 === 0 ? 1.6 : 1;
			pen.stroke();
		}
		pen.beginPath();
		pen.moveTo( cx, cy - h * 0.5 );
		pen.lineTo( cx + s * 0.5, cy + h * 0.5 );
		pen.lineTo( cx - s * 0.5, cy + h * 0.5 );
		pen.closePath();
		pen.fillStyle = '#0C0A0A';
		pen.fill();
		pen.lineJoin = 'round';
		pen.lineWidth = small ? 5 : 8;
		pen.strokeStyle = '#EE3524';
		pen.stroke();
		for ( let j = 0; j < 3; j++ ) {
			const y = cy + h * ( 0.02 + j * 0.17 );
			const from = cx + ( ( y - cy + h * 0.5 ) / h ) * s * 0.5 + 6;
			pen.strokeStyle = '#EE3524';
			pen.lineWidth = small ? 3 : 5;
			pen.beginPath();
			pen.moveTo( from, y );
			pen.lineTo( W, y );
			pen.stroke();
			pen.fillStyle = '#fff';
			for ( let q = 0; q < 3; q++ ) {
				const p = ( t * 0.16 + q / 3 + j * 0.12 ) % 1;
				pen.beginPath();
				pen.arc( from + ( W - from + 6 ) * p, y, small ? 4 : 7, 0, 7 );
				pen.fill();
			}
		}
	} );
} )( window.dk );
