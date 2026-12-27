<?php
/**
 * Problem card: the blocks before the second heading are the front (picture, title, text), the rest is the back.
 * The number on the front comes from a CSS counter, so cards renumber themselves when they are moved.
 *
 * @package hri-core
 * @var array<string,mixed> $attributes
 * @var WP_Block            $block
 */

defined( 'ABSPATH' ) || exit;

$front    = '';
$back     = '';
$headings = 0;
foreach ( $block->inner_blocks as $inner ) {
	if ( 'core/heading' === $inner->name ) {
		++$headings;
	}
	if ( $headings > 1 ) {
		$back .= $inner->render();
	} else {
		$front .= $inner->render();
	}
}

$tag   = static fn( string $text ): string => '' === $text ? '' : '<span class="crs-card__tag">' . esc_html( $text ) . '</span>';
$split = strpos( $front, '<h' );
if ( false === $split ) {
	$split = strlen( $front );
}

printf(
	'<div %1$s><div class="crs-card__inner"><div class="crs-card__face">%2$s<span class="crs-card__n" aria-hidden="true"></span>%3$s%4$s</div><div class="crs-card__face crs-card__face--back"><span class="crs-card__icon"><svg viewBox="0 0 24 24" fill="none" stroke="#5ED6DC" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 17l5-5 4 4 7-8"/><path d="M15 8h5v5"/></svg></span><div class="crs-card__text">%5$s%6$s</div></div></div></div>',
	get_block_wrapper_attributes( array( 'class' => 'crs-card' ) ), // phpcs:ignore WordPress.Security.EscapeOutput -- core helper escapes.
	substr( $front, 0, $split ), // phpcs:ignore WordPress.Security.EscapeOutput -- rendered inner blocks.
	$tag( (string) $attributes['frontLabel'] ), // phpcs:ignore WordPress.Security.EscapeOutput -- escaped above.
	substr( $front, $split ), // phpcs:ignore WordPress.Security.EscapeOutput -- rendered inner blocks.
	$tag( (string) $attributes['backLabel'] ), // phpcs:ignore WordPress.Security.EscapeOutput -- escaped above.
	$back // phpcs:ignore WordPress.Security.EscapeOutput -- rendered inner blocks.
);
