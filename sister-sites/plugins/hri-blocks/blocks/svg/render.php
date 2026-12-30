<?php
/**
 * An inline SVG picture. The markup is cleaned on output, so a pasted file cannot carry scripts.
 *
 * @package hri-blocks
 * @var array<string,mixed> $attributes
 */

defined( 'ABSPATH' ) || exit;

$svg = hri_svg_clean( (string) ( $attributes['code'] ?? '' ) );
if ( '' === $svg ) {
	return;
}
$label = trim( (string) ( $attributes['label'] ?? '' ) );
$class = trim( (string) ( $attributes['className'] ?? '' ) );
$tags  = new WP_HTML_Tag_Processor( $svg );
if ( $tags->next_tag( 'svg' ) ) {
	foreach ( preg_split( '/\s+/', $class, -1, PREG_SPLIT_NO_EMPTY ) as $name ) {
		$tags->add_class( $name );
	}
	if ( '' !== $label ) {
		$tags->set_attribute( 'role', 'img' );
		$tags->set_attribute( 'aria-label', $label );
	} elseif ( null === $tags->get_attribute( 'aria-label' ) ) {
		$tags->set_attribute( 'aria-hidden', 'true' );
	}
	$svg = $tags->get_updated_html();
}
echo $svg; // phpcs:ignore WordPress.Security.EscapeOutput -- cleaned by hri_svg_clean().
