<?php
/**
 * Form submissions: checked against the form as it stands on the page, kept in wp-admin and e-mailed.
 *
 * - The recipients are an attribute of the form block; they are never sent to the visitor.
 * - A form on a page that is not published yet only saves the entry: no e-mail, no webhook.
 * - HRI_FORM_WEBHOOK (wp-config.php) names an address that gets a copy (TEN X: make.com).
 *
 * @package hri-blocks
 */

defined( 'ABSPATH' ) || exit;

add_action(
	'init',
	static function () {
		register_post_type(
			'hri_entry',
			array(
				'labels'              => array(
					'name'          => __( 'ผู้ติดต่อ', 'hri-blocks' ),
					'singular_name' => __( 'ผู้ติดต่อ', 'hri-blocks' ),
				),
				'public'              => false,
				'show_ui'             => true,
				'exclude_from_search' => true,
				'menu_icon'           => 'dashicons-email-alt',
				'menu_position'       => 25,
				// Personal data (PDPA): only Editors and Administrators see the entries.
				'capabilities'        => array(
					'create_posts' => 'do_not_allow',
					'edit_posts'   => 'edit_others_posts',
					'delete_posts' => 'delete_others_posts',
				),
				'map_meta_cap'        => true,
				'supports'            => array( 'title', 'editor' ),
				'show_in_rest'        => false,
				'rewrite'             => false,
			)
		);
	}
);

/**
 * The form block of a page, wherever it is nested.
 *
 * @param array<int,array<string,mixed>> $blocks
 * @return array<string,mixed>|null
 */
function hri_form_find( array $blocks ): ?array {
	foreach ( $blocks as $block ) {
		if ( 'hri/form' === $block['blockName'] ) {
			return $block['attrs'];
		}
		$inner = hri_form_find( $block['innerBlocks'] );
		if ( $inner ) {
			return $inner;
		}
	}
	return null;
}

/**
 * A Thai number (8–10 digits after the 0), or a foreign one written with + or 00. Invented US 555 numbers,
 * which the spam robot of December 2026 used every time, are refused.
 */
function hri_form_phone_ok( string $phone ): bool {
	$digits = (string) preg_replace( '/[^\d+]/', '', $phone );
	if ( preg_match( '/^(\+|00)?1?[2-9]\d{2}555\d{4}$/', $digits ) || preg_match( '/^0+$/', $digits ) ) {
		return false;
	}
	return (bool) preg_match( '/^(0[1-9]\d{7,8}|(\+|00)[1-9]\d{7,14})$/', $digits );
}

/**
 * Handles one submission.
 *
 * @param array<string,mixed> $input Raw request values (unslashed).
 * @return array{ok:bool,message:string,next?:string}
 */
function hri_form_process( array $input ): array {
	$fail = static fn( string $message ): array => array( 'ok' => false, 'message' => $message );
	$page = get_post( (int) ( $input['page'] ?? 0 ) );
	$form = $page && ( 'publish' === $page->post_status || current_user_can( 'edit_post', $page->ID ) ) ? hri_form_find( parse_blocks( $page->post_content ) ) : null;
	if ( ! $form ) {
		return $fail( __( 'ไม่พบฟอร์มนี้ กรุณาโหลดหน้าใหม่', 'hri-blocks' ) );
	}
	$done = array( 'ok' => true, 'message' => (string) ( $form['done'] ?? __( 'ได้รับข้อมูลแล้ว ทีมงานจะติดต่อกลับ', 'hri-blocks' ) ) );
	if ( '' !== trim( (string) ( $input['website_url'] ?? '' ) ) ) {
		return $done; // A robot filled the hidden field: answer "success" so it does not try again.
	}

	$lines = array();
	$reply = '';
	$who   = '';
	foreach ( (array) ( $form['fields'] ?? array() ) as $field ) {
		$raw   = $input[ $field['key'] ] ?? '';
		$value = is_array( $raw )
			? implode( ', ', array_intersect( array_map( 'strval', $raw ), (array) ( $field['options'] ?? array() ) ) )
			: mb_substr( trim( sanitize_text_field( (string) $raw ) ), 0, 200 );
		$label = trim( str_replace( '(จำเป็น)', '', (string) $field['label'] ) );
		if ( ! empty( $field['required'] ) && '' === $value ) {
			/* translators: %s: name of the field. */
			return $fail( sprintf( __( 'กรุณากรอก%s', 'hri-blocks' ), $label ) );
		}
		if ( '' !== $value && 'email' === ( $field['type'] ?? '' ) ) {
			if ( ! is_email( $value ) ) {
				return $fail( __( 'อีเมลไม่ถูกต้อง', 'hri-blocks' ) );
			}
			$reply = $value;
		}
		if ( '' !== $value && 'tel' === ( $field['type'] ?? '' ) && ! hri_form_phone_ok( $value ) ) {
			return $fail( __( 'เบอร์โทรไม่ถูกต้อง กรุณาใส่เบอร์ไทย หรือเบอร์ต่างประเทศที่ขึ้นต้นด้วย +', 'hri-blocks' ) );
		}
		if ( 'name' === $field['key'] ) {
			$who = $value;
		}
		$lines[ $label ] = $value;
	}

	// 5 submissions per 10 minutes per visitor.
	$key   = 'hri_form_' . md5( ( isset( $_SERVER['REMOTE_ADDR'] ) ? sanitize_text_field( wp_unslash( $_SERVER['REMOTE_ADDR'] ) ) : '' ) . wp_salt() );
	$count = (int) get_transient( $key );
	if ( $count >= 5 ) {
		return $fail( __( 'ส่งบ่อยเกินไป กรุณารอสักครู่แล้วลองใหม่', 'hri-blocks' ) );
	}
	set_transient( $key, $count + 1, 10 * MINUTE_IN_SECONDS );

	$text = '';
	foreach ( $lines as $label => $value ) {
		$text .= $label . ': ' . $value . "\n";
	}
	$live  = 'publish' === $page->post_status;
	$entry = wp_insert_post(
		wp_slash(
			array(
				'post_type'    => 'hri_entry',
				'post_status'  => 'private',
				'post_title'   => ( $live ? '' : '[ทดสอบ] ' ) . ( $who ? $who : $reply ),
				'post_content' => $text,
			)
		)
	);
	if ( ! $entry ) {
		return $fail( __( 'ระบบขัดข้อง กรุณาโทรหาเราหรือลองใหม่อีกครั้ง', 'hri-blocks' ) );
	}
	if ( $live ) {
		$to = array_filter( array_map( 'trim', explode( ',', (string) ( $form['to'] ?? '' ) ) ), 'is_email' );
		if ( $to ) {
			wp_mail( $to, sprintf( '[%s] %s', wp_specialchars_decode( get_bloginfo( 'name' ), ENT_QUOTES ), (string) ( $form['name'] ?? '' ) ), $text, $reply ? array( 'Reply-To: ' . $reply ) : array() );
		}
		if ( defined( 'HRI_FORM_WEBHOOK' ) && HRI_FORM_WEBHOOK ) {
			wp_remote_post( HRI_FORM_WEBHOOK, array( 'timeout' => 5, 'blocking' => false, 'body' => $lines ) );
		}
	}
	if ( ! empty( $form['next'] ) ) {
		$done['next'] = esc_url_raw( home_url( $form['next'] ) );
	}
	return $done;
}

/**
 * Entry point: admin-post.php. view.js asks for JSON (ajax=1); a plain post goes back to the page.
 */
function hri_form_receive(): void {
	$answer = hri_form_process( wp_unslash( $_POST ) ); // phpcs:ignore WordPress.Security.NonceVerification -- public form on cached pages; trap, phone rule and rate limit protect it.
	if ( ! empty( $_POST['ajax'] ) ) { // phpcs:ignore WordPress.Security.NonceVerification
		wp_send_json( $answer );
	}
	$back = wp_get_referer();
	wp_safe_redirect( $answer['next'] ?? add_query_arg( 'hri_form', $answer['ok'] ? 'ok' : 'error', $back ? $back : home_url( '/' ) ) . '#contact' );
	exit;
}
add_action( 'admin_post_nopriv_hri_form', 'hri_form_receive' );
add_action( 'admin_post_hri_form', 'hri_form_receive' );
