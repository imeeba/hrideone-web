<?php
/**
 * Flip card: the first inner block is the front, the second the back.
 *
 * @package hri-core
 */

defined( 'ABSPATH' ) || exit;

printf(
	'<div %1$s><div class="hri-flip__inner">%2$s</div><button type="button" class="hri-flip__button" aria-pressed="false"><span>%3$s</span> <span aria-hidden="true">↻</span></button></div>',
	get_block_wrapper_attributes( array( 'class' => 'hri-flip' ) ), // phpcs:ignore WordPress.Security.EscapeOutput -- core helper escapes.
	$content, // phpcs:ignore WordPress.Security.EscapeOutput -- rendered inner blocks.
	esc_html( $attributes['buttonLabel'] )
);
