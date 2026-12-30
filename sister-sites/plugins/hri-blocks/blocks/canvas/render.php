<?php
/**
 * A moving drawing. The theme's script draws the scene; without it the space stays empty.
 *
 * @package hri-blocks
 * @var array<string,mixed> $attributes
 */

defined( 'ABSPATH' ) || exit;

printf(
	'<div %1$s><canvas role="img" data-scene="%2$s" aria-label="%3$s"></canvas></div>',
	get_block_wrapper_attributes( array( 'class' => 'dk-canvas' ) ), // phpcs:ignore WordPress.Security.EscapeOutput -- core helper escapes.
	esc_attr( $attributes['scene'] ),
	esc_attr( $attributes['label'] )
);
