<?php
/**
 * Flip card: the first three blocks (icon, heading, text) are the front, the rest is the back.
 *
 * @package hri-blocks
 * @var WP_Block $block
 */

defined( 'ABSPATH' ) || exit;

$hri_faces = array( '', '' );
$hri_place = 0;
foreach ( $block->inner_blocks as $hri_inner ) {
	$hri_faces[ $hri_place < 3 ? 0 : 1 ] .= $hri_inner->render();
	++$hri_place;
}
printf(
	'<div %1$s><div class="dk-flip__inner"><div class="dk-flip__face">%2$s</div><div class="dk-flip__face is-back">%3$s</div></div></div>',
	get_block_wrapper_attributes( array( 'class' => 'dk-flip' ) ), // phpcs:ignore WordPress.Security.EscapeOutput -- core helper escapes.
	$hri_faces[0], // phpcs:ignore WordPress.Security.EscapeOutput -- rendered inner blocks.
	$hri_faces[1] // phpcs:ignore WordPress.Security.EscapeOutput -- rendered inner blocks.
);
