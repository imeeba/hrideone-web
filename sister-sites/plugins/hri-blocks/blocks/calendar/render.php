<?php
/**
 * The months of a class, with every class day marked: from the first day to the last, on one day of the week.
 *
 * @package hri-blocks
 * @var array<string,mixed> $attributes
 */

defined( 'ABSPATH' ) || exit;

$hri_from = date_create_immutable( $attributes['from'] );
$hri_to   = date_create_immutable( $attributes['to'] );
if ( '' === $attributes['from'] || ! $hri_from || ! $hri_to || $hri_to < $hri_from || $hri_to > $hri_from->modify( '+2 years' ) ) {
	return;
}
$hri_names = array( 'มกราคม', 'กุมภาพันธ์', 'มีนาคม', 'เมษายน', 'พฤษภาคม', 'มิถุนายน', 'กรกฎาคม', 'สิงหาคม', 'กันยายน', 'ตุลาคม', 'พฤศจิกายน', 'ธันวาคม' );
$hri_out   = '';
for ( $hri_month = $hri_from->modify( 'first day of this month' ); $hri_month <= $hri_to; $hri_month = $hri_month->modify( '+1 month' ) ) {
	$hri_days = str_repeat( '<i></i>', (int) $hri_month->format( 'w' ) );
	for ( $hri_n = 1; $hri_n <= (int) $hri_month->format( 't' ); $hri_n++ ) {
		$hri_date  = $hri_month->modify( '+' . ( $hri_n - 1 ) . ' days' );
		$hri_class = (int) $hri_date->format( 'w' ) === (int) $attributes['day'] && $hri_date >= $hri_from && $hri_date <= $hri_to;
		$hri_days .= $hri_class ? "<b>{$hri_n}</b>" : "<span>{$hri_n}</span>";
	}
	$hri_out .= '<div><p>' . $hri_names[ (int) $hri_month->format( 'n' ) - 1 ] . '</p><div class="dk-calendar__days">' . $hri_days . '</div></div>';
}
printf(
	'<div %1$s>%2$s</div>',
	get_block_wrapper_attributes( array( 'class' => 'dk-calendar' ) ), // phpcs:ignore WordPress.Security.EscapeOutput -- core helper escapes.
	$hri_out // phpcs:ignore WordPress.Security.EscapeOutput -- numbers and fixed names.
);
