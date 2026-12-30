<?php
/**
 * A YouTube video as its cover picture. The player is loaded only after a press on it (view.js).
 *
 * @package hri-blocks
 * @var array<string,mixed> $attributes
 */

defined( 'ABSPATH' ) || exit;

if ( ! preg_match( '#(?:youtu\.be/|[?&]v=|/embed/|/shorts/)([\w-]{11})#', $attributes['url'], $hri_found ) ) {
	return;
}
printf(
	'<div %1$s><a href="%2$s" data-video="%3$s" aria-label="%4$s"><img src="%5$s" alt="" width="480" height="360" loading="lazy" decoding="async"></a></div>',
	get_block_wrapper_attributes( array( 'class' => 'dk-video' ) ), // phpcs:ignore WordPress.Security.EscapeOutput -- core helper escapes.
	esc_url( $attributes['url'] ),
	esc_attr( $hri_found[1] ),
	/* translators: %s: name of the video. */
	esc_attr( trim( sprintf( __( 'เล่นวิดีโอ %s', 'hri-blocks' ), $attributes['label'] ) ) ),
	esc_url( "https://i.ytimg.com/vi/{$hri_found[1]}/hqdefault.jpg" )
);
