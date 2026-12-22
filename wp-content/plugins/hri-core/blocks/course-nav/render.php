<?php
/**
 * Sticky menu of a course page: course name, links to the page's sections, register button.
 *
 * @package hri-core
 */

defined( 'ABSPATH' ) || exit;

$post_id = (int) get_queried_object_id();
$course  = hri_course_data( $post_id );
$title   = '' !== $attributes['title'] ? $attributes['title'] : get_the_title( $post_id );
$links   = '';
foreach ( hri_course_nav_items( $post_id ) as $anchor => $name ) {
	$links .= sprintf( '<a class="hri-coursenav__link" href="#%1$s">%2$s</a>', esc_attr( $anchor ), esc_html( $name ) );
}
$button = $course && $course['applyUrl'] ? sprintf(
	'<a class="wp-element-button hri-button-tone hri-coursenav__button" href="%1$s" target="_blank" rel="noopener">%2$s</a>',
	esc_url( $course['applyUrl'] ),
	esc_html( $attributes['buttonLabel'] )
) : '';

printf(
	'<nav %1$s aria-label="%2$s"><div class="hri-coursenav__inner"><span class="hri-coursenav__title">%3$s</span>%4$s%5$s</div></nav>',
	get_block_wrapper_attributes( array( 'class' => 'hri-coursenav' ) ), // phpcs:ignore WordPress.Security.EscapeOutput -- core helper escapes.
	esc_attr__( 'เมนูหลักสูตร', 'hri-core' ),
	esc_html( $title ),
	$links, // phpcs:ignore WordPress.Security.EscapeOutput -- escaped above.
	$button // phpcs:ignore WordPress.Security.EscapeOutput -- escaped above.
);
