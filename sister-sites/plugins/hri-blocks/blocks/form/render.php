<?php
/**
 * The form. A field is { key, label, type, required, wide, options }; the submission is handled in inc/form.php.
 *
 * @package hri-blocks
 * @var array<string,mixed> $attributes
 * @var WP_Block            $block
 */

defined( 'ABSPATH' ) || exit;

$hri_state = isset( $_GET['hri_form'] ) ? sanitize_key( wp_unslash( $_GET['hri_form'] ) ) : ''; // phpcs:ignore WordPress.Security.NonceVerification -- shows a message only.
$hri_id    = (int) ( $block->context['postId'] ?? get_the_ID() );
$hri_rows  = '';
$hri_auto  = array( 'name' => 'name', 'email' => 'email', 'phone' => 'tel', 'company' => 'organization', 'position' => 'organization-title' );

foreach ( (array) $attributes['fields'] as $hri_field ) {
	$hri_key  = sanitize_key( $hri_field['key'] ?? '' );
	$hri_type = in_array( $hri_field['type'] ?? '', array( 'text', 'email', 'tel', 'choices' ), true ) ? $hri_field['type'] : 'text';
	$hri_name = 'hri-f-' . $hri_key;
	$hri_must = ! empty( $hri_field['required'] );
	if ( 'choices' === $hri_type ) {
		$hri_input = '';
		foreach ( (array) ( $hri_field['options'] ?? array() ) as $hri_i => $hri_option ) {
			$hri_input .= sprintf( '<span><input type="checkbox" id="%1$s-%2$d" name="%3$s[]" value="%4$s"><label for="%1$s-%2$d">%5$s</label></span>', esc_attr( $hri_name ), $hri_i, esc_attr( $hri_key ), esc_attr( $hri_option ), esc_html( $hri_option ) );
		}
		$hri_rows .= sprintf( '<fieldset class="dk-form__field is-wide"><legend>%s</legend><div class="dk-form__choices">%s</div></fieldset>', esc_html( $hri_field['label'] ?? '' ), $hri_input );
		continue;
	}
	$hri_rows .= sprintf(
		'<div class="dk-form__field%5$s"><label for="%1$s">%2$s</label><input type="%3$s" id="%1$s" name="%4$s"%6$s%7$s></div>',
		esc_attr( $hri_name ),
		esc_html( $hri_field['label'] ?? '' ),
		esc_attr( $hri_type ),
		esc_attr( $hri_key ),
		empty( $hri_field['wide'] ) ? '' : ' is-wide',
		$hri_must ? ' required' : '',
		isset( $hri_auto[ $hri_key ] ) ? ' autocomplete="' . esc_attr( $hri_auto[ $hri_key ] ) . '"' : ''
	);
}

$hri_text = array(
	'ok'    => $attributes['done'],
	'error' => __( 'ส่งไม่สำเร็จ กรุณาตรวจข้อมูลแล้วลองใหม่ หรือโทรหาเราได้ทันที', 'hri-blocks' ),
)[ $hri_state ] ?? '';

printf(
	'<form %1$s method="post" action="%2$s" aria-label="%3$s"><input type="hidden" name="action" value="hri_form"><input type="hidden" name="page" value="%4$d">%5$s<div class="dk-form__trap" aria-hidden="true"><label>Website<input type="text" name="website_url" tabindex="-1" autocomplete="off"></label></div><div class="dk-form__send wp-block-button"><button type="submit" class="wp-block-button__link wp-element-button">%6$s</button></div><p class="dk-form__status" role="status">%7$s</p></form>',
	get_block_wrapper_attributes( array( 'class' => 'dk-form' ) ), // phpcs:ignore WordPress.Security.EscapeOutput -- core helper escapes.
	esc_url( admin_url( 'admin-post.php' ) ),
	esc_attr( $attributes['name'] ),
	$hri_id, // phpcs:ignore WordPress.Security.EscapeOutput -- integer.
	$hri_rows, // phpcs:ignore WordPress.Security.EscapeOutput -- escaped above.
	esc_html( $attributes['button'] ),
	esc_html( $hri_text )
);
