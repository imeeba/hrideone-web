<?php
/**
 * HRI Logo block. The SVG files live in the theme (hri-theme/assets/images/logo/); without them
 * the site title is shown instead.
 *
 * @package hri-core
 */

defined( 'ABSPATH' ) || exit;

$variants = array(
	'color'      => array( 'logo.svg', 1836, 426 ),
	'white'      => array( 'logo-white.svg', 1836, 426 ),
	'mark'       => array( 'mark.svg', 459, 425.7 ),
	'mark-white' => array( 'mark-white.svg', 459, 425.7 ),
);
$variant = $variants[ $attributes['variant'] ?? 'color' ] ?? $variants['color'];
$width   = max( 24, min( 600, (int) ( $attributes['width'] ?? 200 ) ) );
$height  = (int) round( $width * $variant[2] / $variant[1] );
$file    = 'assets/images/logo/' . $variant[0];
$name    = get_bloginfo( 'name' );

// The drawing is written into the page (not linked as an image): it then sits at the exact fraction of a
// pixel the layout gives it, as on the live site, and needs no request of its own.
$svg = file_exists( get_theme_file_path( $file ) ) ? (string) file_get_contents( get_theme_file_path( $file ) ) : ''; // phpcs:ignore WordPress.WP.AlternativeFunctions.file_get_contents_file_get_contents -- local theme file.
$art = str_starts_with( $svg, '<svg ' )
	? sprintf( '<svg width="%1$d" height="%2$d" %3$s', $width, $height, substr( trim( $svg ), 5 ) )
	: '<span class="hri-logo__text">' . esc_html( $name ) . '</span>';

if ( ! empty( $attributes['link'] ) ) {
	$home = function_exists( 'pll_home_url' ) && hri_has_polylang() ? pll_home_url() : home_url( '/' );
	$art  = sprintf( '<a href="%1$s" rel="home">%2$s</a>', esc_url( $home ), $art );
}

echo '<div ' . get_block_wrapper_attributes( array( 'class' => 'hri-logo' ) ) . '>' . $art . '</div>'; // phpcs:ignore WordPress.Security.EscapeOutput -- escaped above.
