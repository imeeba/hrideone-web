<?php
/**
 * Price card: today's price, the next class, register / LINE / phone buttons, later classes.
 *
 * @package hri-core
 */

defined( 'ABSPATH' ) || exit;

// A page that shows its dates in its own design keeps this block only as the source of the dates
// (Public Training reads them): nothing is drawn here.
if ( ! empty( $attributes['dataOnly'] ) ) {
	return;
}

$course = hri_course_normalize( $attributes );
$price  = hri_course_price( $course );
$runs   = hri_upcoming_runs( $course['runs'] );
$next   = $runs[0] ?? null;
$html   = '';

if ( $price['amount'] ) {
	$html .= '<p class="hri-runs__label">' . esc_html( $price['early'] ? __( 'ราคาพิเศษ', 'hri-core' ) : __( 'ค่าอบรม', 'hri-core' ) ) . '</p>';
	$html .= '<p class="hri-runs__price">' . esc_html( number_format( $price['amount'] ) ) . '<small>' . esc_html__( 'บาท', 'hri-core' ) . '</small></p>';
	if ( $price['early'] ) {
		$normal = number_format( $course['priceNormal'] );
		$html  .= '<p class="hri-runs__early">' . esc_html(
			$course['earlyUntil']
				/* translators: 1: deadline, 2: normal price */
				? sprintf( __( 'เมื่อสมัครก่อน %1$s (ปกติ %2$s บาท)', 'hri-core' ), hri_thai_date( $course['earlyUntil'], true ), $normal )
				/* translators: %s: normal price */
				: sprintf( __( 'ปกติ %s บาท', 'hri-core' ), $normal )
		) . '</p>';
	}
}

if ( $next ) {
	$calendar = '';
	if ( $next['days'] ) {
		$start    = new DateTimeImmutable( $next['days'][0] );
		$calendar = '<div class="hri-runs__calendar" aria-hidden="true"><span>' . esc_html( strtoupper( $start->format( 'M' ) ) ) . '</span><b>' . esc_html( $start->format( 'd' ) ) . '</b></div>';
	}
	$lines = array( '<strong>' . esc_html( hri_run_range( $next['days'] ) ) . '</strong>' );
	if ( count( $next['days'] ) > 2 ) {
		/* translators: %s: list of class days */
		$lines[] = esc_html( sprintf( __( 'เรียน %s', 'hri-core' ), hri_run_days( $next['days'] ) ) );
	}
	foreach ( $next['more'] as $item ) {
		$lines[] = esc_html( $item['label'] . ' ' . hri_run_range( $item['days'] ) );
	}
	if ( $next['venue'] ) {
		$lines[] = esc_html( $next['venue'] );
	}
	if ( $next['time'] ) {
		/* translators: %s: class hours */
		$lines[] = esc_html( sprintf( __( 'เวลา %s น.', 'hri-core' ), $next['time'] ) );
	}
	if ( $next['note'] ) {
		$lines[] = esc_html( $next['note'] );
	}
	$html .= '<div class="hri-runs__next">' . $calendar . '<p>' . implode( '<br>', $lines ) . '</p></div>';
} else {
	$html .= '<div class="hri-runs__next"><p>' . esc_html__( 'กำลังเปิดรอบใหม่ สอบถามวันเรียนรอบถัดไปได้เลย', 'hri-core' ) . '</p></div>';
}

$phone   = hri_company( 'phone' );
$line    = $course['lineUrl'] ? $course['lineUrl'] : hri_company( 'line_url' );
$buttons = '';
if ( $course['applyUrl'] && $next && ! $next['full'] ) {
	$buttons .= sprintf( '<a class="wp-element-button hri-button-tone" href="%1$s" target="_blank" rel="noopener">%2$s</a>', esc_url( $course['applyUrl'] ), esc_html__( 'สมัครเลย →', 'hri-core' ) );
} elseif ( $next && $next['full'] ) {
	$buttons .= '<p class="hri-runs__full">' . esc_html__( 'รอบนี้เต็มแล้ว', 'hri-core' ) . '</p>';
}
if ( $line ) {
	$buttons .= sprintf( '<a class="wp-element-button hri-button-line" href="%1$s" target="_blank" rel="noopener">LINE @hrideone</a>', esc_url( $line ) );
}
if ( $phone ) {
	/* translators: %s: phone number */
	$buttons .= sprintf( '<a class="wp-element-button hri-button-outline" href="%1$s">%2$s</a>', esc_url( hri_phone_href( $phone ), array( 'tel' ) ), esc_html( sprintf( __( 'โทร %s', 'hri-core' ), $phone ) ) );
}
$html .= '<div class="hri-runs__buttons">' . $buttons . '</div>';

if ( count( $runs ) > 1 ) {
	$rows = '';
	foreach ( array_slice( $runs, 1 ) as $run ) {
		/* translators: %s: batch number */
		$batch = '' !== $run['batch'] ? sprintf( __( 'รุ่นที่ %s', 'hri-core' ), $run['batch'] ) : '';
		$rows .= '<li><span>' . esc_html( $batch ) . '</span><span>' . esc_html( hri_run_range( $run['days'] ) ) . ( $run['full'] ? ' · ' . esc_html__( 'เต็มแล้ว', 'hri-core' ) : '' ) . '</span></li>';
	}
	$html .= '<details class="hri-runs__more"><summary>' . esc_html__( 'รอบถัดไป', 'hri-core' ) . '</summary><ul>' . $rows . '</ul></details>';
}

echo '<div ' . get_block_wrapper_attributes( array( 'class' => 'hri-runs' ) ) . '>' . $html . '</div>'; // phpcs:ignore WordPress.Security.EscapeOutput -- escaped above.
