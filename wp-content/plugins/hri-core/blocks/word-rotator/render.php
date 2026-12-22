<?php
/**
 * Words that roll past one after another (CSS only). The animation is timed for three words.
 *
 * @package hri-core
 */

defined( 'ABSPATH' ) || exit;

$words = array_slice( array_values( array_filter( array_map( 'trim', explode( ',', (string) $attributes['words'] ) ) ) ), 0, 3 );
if ( ! $words ) {
	return;
}
$rolls = 3 === count( $words );
$lines = '';
foreach ( $rolls ? array_merge( $words, array( $words[0] ) ) : $words as $index => $word ) {
	$lines .= '<span' . ( 3 === $index ? ' aria-hidden="true"' : '' ) . '>' . esc_html( $word ) . '</span>';
}
echo '<p ' . get_block_wrapper_attributes( array( 'class' => 'hri-rotator' . ( $rolls ? ' is-rolling' : '' ) ) ) . '>' . $lines . '</p>'; // phpcs:ignore WordPress.Security.EscapeOutput -- escaped above.
