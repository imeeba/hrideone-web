<?php
/**
 * Buttons in a row; the page script says what each one shows. The first is pressed at the start.
 * Kind "arrows": two round buttons that move a strip of pictures.
 *
 * @package hri-blocks
 * @var array<string,mixed> $attributes
 */

defined( 'ABSPATH' ) || exit;

$hri_arrows = 'arrows' === $attributes['kind'];
$hri_out    = '';
foreach ( array_values( (array) $attributes['labels'] ) as $hri_i => $hri_label ) {
	$hri_out .= $hri_arrows
		? sprintf( '<button type="button" aria-label="%s"></button>', esc_attr( $hri_label ) )
		: sprintf( '<button type="button" aria-pressed="%s">%s</button>', $hri_i ? 'false' : 'true', esc_html( $hri_label ) );
}
printf(
	'<div %1$s>%2$s</div>',
	get_block_wrapper_attributes( array( 'class' => $hri_arrows ? 'dk-arrows' : 'dk-switch' ) ), // phpcs:ignore WordPress.Security.EscapeOutput -- core helper escapes.
	$hri_out // phpcs:ignore WordPress.Security.EscapeOutput -- escaped above.
);
