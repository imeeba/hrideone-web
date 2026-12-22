<?php
/**
 * Two ways of working, one diagram: text on the left (inner blocks), a switch and an animated team
 * diagram on the right.
 *
 * @package hri-core
 */

defined( 'ABSPATH' ) || exit;

$options = array( $attributes['labelA'], $attributes['labelB'] );
$switch  = '';
foreach ( $options as $index => $label ) {
	$switch .= sprintf(
		'<button type="button" class="hri-compare__option" aria-pressed="%1$s">%2$s</button>',
		0 === $index ? 'true' : 'false',
		esc_html( $label )
	);
}

printf(
	'<div %1$s><div class="hri-compare__text">%2$s<div class="hri-compare__switch" role="group" aria-label="%3$s">%4$s</div></div><div class="hri-compare__art" aria-live="polite"><p class="hri-compare__title"><span class="is-a">%5$s</span><span class="is-b">%6$s</span></p>%7$s<span class="hri-compare__times" aria-hidden="true">×</span><p class="hri-compare__caption"><span class="is-a">%8$s</span><span class="is-b">%9$s</span></p></div></div>',
	get_block_wrapper_attributes( array( 'class' => 'hri-compare' ) ), // phpcs:ignore WordPress.Security.EscapeOutput -- core helper escapes.
	$content, // phpcs:ignore WordPress.Security.EscapeOutput -- rendered inner blocks.
	esc_attr__( 'เลือกแบบที่ต้องการดู', 'hri-core' ),
	$switch, // phpcs:ignore WordPress.Security.EscapeOutput -- escaped above.
	esc_html( $attributes['labelA'] ),
	esc_html( $attributes['labelB'] ),
	hri_art( 'team-multiplier' ), // phpcs:ignore WordPress.Security.EscapeOutput -- fixed SVG file.
	esc_html( $attributes['captionA'] ),
	esc_html( $attributes['captionB'] )
);
