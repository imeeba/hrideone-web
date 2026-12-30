/**
 * Sends the form without leaving the page. Without this file the form still works as a normal POST.
 */
document.querySelectorAll( '.dk-form' ).forEach( ( form ) => {
	const status = form.querySelector( '.dk-form__status' );
	const button = form.querySelector( '[type="submit"]' );
	form.addEventListener( 'submit', async ( event ) => {
		event.preventDefault();
		const body = new FormData( form );
		body.append( 'ajax', '1' );
		button.disabled = true;
		status.textContent = 'กำลังส่ง';
		try {
			// form.action would be the hidden field called "action".
			const answer = await ( await fetch( form.getAttribute( 'action' ), { method: 'POST', body } ) ).json();
			if ( answer.next ) {
				location.href = answer.next;
				return;
			}
			status.textContent = answer.message;
			if ( answer.ok ) {
				form.reset();
			}
		} catch ( error ) {
			status.textContent = 'ส่งไม่สำเร็จ กรุณาลองใหม่ หรือโทรหาเราได้ทันที';
		}
		button.disabled = false;
	} );
} );
