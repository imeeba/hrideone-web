<?php
/**
 * Tabs block. Buttons come from the attributes of the inner "tab" blocks; any other inner block is an
 * introduction shown above the panels. Registered with skip_inner_blocks, so each inner block renders once, here.
 *
 * On phones the journey and quadrant layouts list every panel and the buttons scroll to them.
 *
 * @package hri-core
 */

defined( 'ABSPATH' ) || exit;

$layout = in_array( $attributes['layout'] ?? '', array( 'quadrant', 'people' ), true ) ? $attributes['layout'] : 'journey';
$uid    = wp_unique_id( 'hri-tabs-' );
$intro  = '';
$tabs   = array();
foreach ( $block->inner_blocks as $inner ) {
	if ( 'hri/tab' === $inner->name ) {
		$tabs[] = $inner;
	} else {
		$intro .= $inner->render();
	}
}
$total = count( $tabs );
if ( ! $total ) {
	return;
}

$buttons = '';
$panels  = '';
foreach ( $tabs as $index => $tab ) {
	$data   = $tab->attributes;
	$slug   = sanitize_title( (string) $data['slug'] );
	$panel  = $slug ? $slug : "{$uid}-{$index}";
	$label  = (string) $data['label'];
	$title  = '' !== $data['title'] ? (string) $data['title'] : $label;
	$number = sprintf( '%02d', $index + 1 );

	if ( 'quadrant' === $layout ) {
		$inside = '<span class="hri-tabs__number">' . $number . '</span><span class="hri-tabs__label">' . esc_html( $label ) . '</span>';
		$head   = '<p class="hri-tabs__kicker">' . $number . ' / ' . sprintf( '%02d', $total ) . '</p><h3 class="hri-tabs__title">' . esc_html( $title ) . '</h3>';
		$body   = $head . $tab->render();
	} elseif ( 'people' === $layout ) {
		$inside = '<span class="hri-tabs__photo">' . hri_block_image( $data, 'medium_large' ) . '</span><span class="hri-tabs__label">' . esc_html( $label ) . '</span><span class="hri-tabs__role">' . esc_html( $data['role'] ) . '</span>';
		$body   = '<div class="hri-tabs__who"><h3 class="hri-tabs__title">' . esc_html( $title ) . '</h3><p class="hri-tabs__role">' . esc_html( $data['role'] ) . '</p></div><div class="hri-tabs__text">' . $tab->render() . '</div>';
	} else {
		$inside = '<span class="hri-tabs__kicker">' . esc_html( $data['kicker'] ) . '</span><span class="hri-tabs__mark">' . esc_html( $data['mark'] ) . '</span><span class="hri-tabs__label">' . esc_html( $label ) . '</span>';
		$art    = '' !== $data['art'] ? hri_art( $data['art'] ) : hri_block_image( $data, 'medium_large' );
		$kicker = trim( $data['kicker'] . ( preg_match( '/^[\p{L}\p{N}]/u', $data['mark'] ) ? ' · ' . $data['mark'] : '' ), ' ·' );
		$body   = ( $art ? '<div class="hri-tabs__art">' . $art . '</div>' : '' )
			. '<div class="hri-tabs__text"><p class="hri-tabs__kicker">' . esc_html( $kicker ) . '</p><h3 class="hri-tabs__title">' . esc_html( $title ) . '</h3>' . $tab->render() . '</div>';
	}

	$active   = 0 === $index;
	$buttons .= sprintf(
		'<button type="button" role="tab" class="hri-tabs__button%1$s" id="%2$s-tab" aria-controls="%2$s" aria-selected="%3$s"%4$s>%5$s</button>',
		$active ? ' is-active' : '',
		esc_attr( $panel ),
		$active ? 'true' : 'false',
		$active ? '' : ' tabindex="-1"',
		$inside
	);
	$panels .= sprintf(
		'<div role="tabpanel" class="hri-tabs__panel%1$s" id="%2$s" aria-labelledby="%2$s-tab">%3$s</div>',
		$active ? ' is-active' : '',
		esc_attr( $panel ),
		$body
	);
}

$list = '<div class="hri-tabs__list" role="tablist">' . $buttons . '</div>';
if ( 'journey' === $layout ) {
	$list .= '<div class="hri-tabs__rail" aria-hidden="true"><span style="inline-size:' . round( 100 / $total, 3 ) . '%"></span></div>';
}
if ( 'quadrant' === $layout ) {
	$hub  = (string) ( $attributes['hub'] ?? '' );
	$list = '<div class="hri-tabs__grid">' . $list . ( '' !== $hub ? '<span class="hri-tabs__hub" aria-hidden="true">' . esc_html( $hub ) . '</span>' : '' ) . '</div>';
}

// phpcs:ignore WordPress.Security.EscapeOutput -- every part is escaped above or rendered by WordPress.
echo '<div ' . get_block_wrapper_attributes( array( 'class' => "hri-tabs is-{$layout}" ) ) . '>' . ( 'quadrant' === $layout ? $list . '<div class="hri-tabs__side">' . $intro . '<div class="hri-tabs__panels">' . $panels . '</div></div>' : $intro . $list . '<div class="hri-tabs__panels">' . $panels . '</div>' ) . '</div>';
