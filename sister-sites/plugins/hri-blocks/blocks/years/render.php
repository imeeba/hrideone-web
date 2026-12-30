<?php
/**
 * One row per year with a dot for every activity, counted from the published activities (post type "gallery",
 * taxonomy "gallery_type"). The theme's script filters the list on the page.
 *
 * @package hri-blocks
 * @var array<string,mixed> $attributes
 */

defined( 'ABSPATH' ) || exit;

$hri_years = array();
$hri_all   = 0;
foreach ( get_posts( array( 'post_type' => 'gallery', 'posts_per_page' => 500, 'orderby' => 'date', 'order' => 'ASC' ) ) as $hri_item ) {
	$hri_terms = get_the_terms( $hri_item, 'gallery_type' );
	$hri_years[ get_the_date( 'Y', $hri_item ) ][] = is_array( $hri_terms ) && $hri_terms ? $hri_terms[0]->slug : '';
	++$hri_all;
}
if ( ! $hri_years ) {
	return;
}
krsort( $hri_years );
$hri_row = static fn( string $year, string $name, array $kinds, int $count, bool $on ): string => sprintf(
	'<button type="button" data-year="%1$s" aria-pressed="%2$s"><strong>%3$s</strong><span aria-hidden="true">%4$s</span><span>%5$d<span class="dk-years__unit"> %6$s</span></span></button>',
	esc_attr( $year ),
	$on ? 'true' : 'false',
	esc_html( $name ),
	implode( '', array_map( static fn( $kind ) => '<i data-kind="' . esc_attr( $kind ) . '"></i>', $kinds ) ),
	$count,
	esc_html__( 'กิจกรรม', 'hri-blocks' )
);
$hri_out = '';
foreach ( $hri_years as $hri_year => $hri_kinds ) {
	$hri_out .= $hri_row( (string) $hri_year, (string) $hri_year, $hri_kinds, count( $hri_kinds ), array_key_first( $hri_years ) === $hri_year );
}
printf(
	'<div role="group" aria-label="%2$s" %1$s>%3$s</div>',
	get_block_wrapper_attributes( array( 'class' => 'dk-years' ) ), // phpcs:ignore WordPress.Security.EscapeOutput -- core helper escapes.
	esc_attr( $attributes['label'] ),
	$hri_out . $hri_row( '', __( 'ทุกปี', 'hri-blocks' ), array(), $hri_all, false ) // phpcs:ignore WordPress.Security.EscapeOutput -- escaped in $hri_row.
);
