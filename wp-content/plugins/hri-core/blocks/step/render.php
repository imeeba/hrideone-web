<?php
/**
 * One step of a numbered sequence (framework steps, stages of a cycle). The number is a CSS counter, so
 * steps renumber themselves when they are moved; the page stylesheet decides how a step looks.
 *
 * @package hri-core
 * @var string $content
 */

defined( 'ABSPATH' ) || exit;

printf(
	'<div %1$s>%2$s</div>',
	get_block_wrapper_attributes( array( 'class' => 'hri-step' ) ), // phpcs:ignore WordPress.Security.EscapeOutput -- core helper escapes.
	$content // phpcs:ignore WordPress.Security.EscapeOutput -- rendered inner blocks.
);
