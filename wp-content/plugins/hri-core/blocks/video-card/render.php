<?php
/**
 * Poster of a YouTube video; opens YouTube in a new tab, so no player code loads on the page.
 *
 * @package hri-core
 */

defined( 'ABSPATH' ) || exit;

$url = (string) $attributes['url'];
if ( ! preg_match( '#(?:youtu\.be/|/shorts/|/embed/|[?&]v=)([\w-]{11})#', $url, $match ) ) {
	return;
}
$label = '' !== $attributes['label'] ? $attributes['label'] : __( 'วิดีโอจากผู้เรียน', 'hri-core' );
$image = hri_block_image( $attributes, 'medium_large' );
if ( '' === $image ) {
	$image = sprintf( '<img src="%s" alt="" width="1280" height="720" loading="lazy" decoding="async">', esc_url( "https://i.ytimg.com/vi/{$match[1]}/hq720.jpg" ) );
}

printf(
	'<a %1$s href="%2$s" target="_blank" rel="noopener" aria-label="%3$s">%4$s<span class="hri-video__play" aria-hidden="true"></span></a>',
	get_block_wrapper_attributes( array( 'class' => 'hri-video' ) ), // phpcs:ignore WordPress.Security.EscapeOutput -- core helper escapes.
	esc_url( $url ),
	/* translators: %s: video title */
	esc_attr( sprintf( __( 'ดูวิดีโอ: %s (เปิดในแท็บใหม่)', 'hri-core' ), $label ) ),
	$image // phpcs:ignore WordPress.Security.EscapeOutput -- escaped above.
);
