<?php
/**
 * A page of another site shown inside this one (the readiness survey).
 *
 * @package hri-blocks
 * @var array<string,mixed> $attributes
 */

defined( 'ABSPATH' ) || exit;

if ( ! str_starts_with( $attributes['url'], 'https://' ) ) {
	return;
}
printf(
	'<div %1$s><iframe src="%2$s" title="%3$s" loading="lazy"></iframe></div>',
	get_block_wrapper_attributes( array( 'class' => 'dk-frame' ) ), // phpcs:ignore WordPress.Security.EscapeOutput -- core helper escapes.
	esc_url( $attributes['url'] ),
	esc_attr( $attributes['label'] )
);
