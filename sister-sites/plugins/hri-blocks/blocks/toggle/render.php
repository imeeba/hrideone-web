<?php
/**
 * The button that opens the menu on small screens; the theme's script does the opening.
 *
 * @package hri-blocks
 * @var array<string,mixed> $attributes
 */

defined( 'ABSPATH' ) || exit;

printf(
	'<button type="button" aria-expanded="false" aria-label="%2$s" %1$s></button>',
	get_block_wrapper_attributes( array( 'class' => 'dk-toggle' ) ), // phpcs:ignore WordPress.Security.EscapeOutput -- core helper escapes.
	esc_attr( $attributes['label'] )
);
