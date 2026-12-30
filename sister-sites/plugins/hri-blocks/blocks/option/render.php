<?php
/**
 * A row that can be chosen. With "fold" the last block opens only while the row is chosen.
 *
 * @package hri-blocks
 * @var array<string,mixed> $attributes
 * @var WP_Block            $block
 */

defined( 'ABSPATH' ) || exit;

$hri_parts = array();
foreach ( $block->inner_blocks as $hri_inner ) {
	$hri_parts[] = $hri_inner->render();
}
if ( ! empty( $attributes['fold'] ) && count( $hri_parts ) > 1 ) {
	$hri_parts[] = '<div class="dk-option__more">' . array_pop( $hri_parts ) . '</div>';
}
printf(
	'<div %1$s>%2$s</div>',
	get_block_wrapper_attributes( array( 'class' => 'dk-option' ) ), // phpcs:ignore WordPress.Security.EscapeOutput -- core helper escapes.
	implode( '', $hri_parts ) // phpcs:ignore WordPress.Security.EscapeOutput -- rendered inner blocks.
);
