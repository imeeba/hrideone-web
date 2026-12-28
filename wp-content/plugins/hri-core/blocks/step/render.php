<?php
/**
 * One step of a numbered sequence (framework steps, stages of a cycle). The number is a CSS counter, so
 * steps renumber themselves when they are moved; the page stylesheet decides how a step looks.
 *
 * A step can carry an anchor, so a link elsewhere on the page can point at it.
 *
 * @package hri-core
 * @var array  $attributes
 * @var string $content
 */

defined( 'ABSPATH' ) || exit;

$hri_step = get_block_wrapper_attributes( array( 'class' => 'hri-step' ) );
if ( ! empty( $attributes['anchor'] ) && ! str_contains( $hri_step, ' id="' ) && ! str_starts_with( $hri_step, 'id="' ) ) {
	$hri_step = 'id="' . esc_attr( $attributes['anchor'] ) . '" ' . $hri_step;
}

printf(
	'<div %1$s>%2$s</div>',
	$hri_step, // phpcs:ignore WordPress.Security.EscapeOutput -- core helper escapes, the anchor is escaped above.
	$content // phpcs:ignore WordPress.Security.EscapeOutput -- rendered inner blocks.
);
