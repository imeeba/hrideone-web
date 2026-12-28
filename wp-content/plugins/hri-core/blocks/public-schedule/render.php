<?php
/**
 * Public schedule (server-rendered): the coming classes of every course, the course that starts first on top,
 * and every class as data for the page script (year chart, next class).
 * The dates live in the "รอบเรียนและราคา" block of each course page (saved as HRI_COURSE_META); courses that
 * have no page on this site keep their dates in this block ("extra").
 *
 * @package hri-core
 */

defined( 'ABSPATH' ) || exit;

$pages = get_posts(
	array(
		'post_type'      => 'page',
		'post_status'    => 'publish',
		'posts_per_page' => 100,
		'meta_key'       => HRI_COURSE_META, // phpcs:ignore WordPress.DB.SlowDBQuery -- a handful of pages.
		'orderby'        => 'menu_order title',
		'order'          => 'ASC',
		'no_found_rows'  => true,
	)
);

$courses = array();
foreach ( $pages as $item ) {
	$course = hri_course_data( $item->ID );
	if ( $course ) {
		$courses[] = array(
			'title' => get_the_title( $item ),
			'link'  => get_permalink( $item ),
			'all'   => $course['runs'],
		);
	}
}
foreach ( (array) ( $attributes['extra'] ?? array() ) as $item ) {
	if ( is_array( $item ) && '' !== trim( (string) ( $item['title'] ?? '' ) ) ) {
		$course    = hri_course_normalize( $item );
		$courses[] = array(
			'title' => sanitize_text_field( (string) $item['title'] ),
			'link'  => esc_url_raw( (string) ( $item['link'] ?? '' ) ),
			'all'   => $course['runs'],
		);
	}
}

// Every class of every course, as entered: the page script of Public Training draws the year chart from it and
// shows the next class in the opening and on each course row. It works out by itself what is past, so a cached
// page stays right from one day to the next.
$data = array();
foreach ( $courses as $index => $course ) {
	$data[]                    = array(
		'title' => $course['title'],
		'link'  => $course['link'],
		'runs'  => array_map(
			static fn( $run ) => array(
				'batch' => $run['batch'],
				'days'  => $run['days'],
				'more'  => $run['more'],
				'name'  => $run['name'],
				'note'  => $run['note'],
				'label' => $run['label'],
				'month' => $run['month'],
				'span'  => $run['span'],
				'full'  => $run['full'],
			),
			$course['all']
		),
	);
	$this_month                = wp_date( 'Y-m' );
	$courses[ $index ]['runs'] = array_values( array_filter( hri_upcoming_runs( $course['all'] ), static fn( $run ) => $run['days'] || '' === $run['month'] || $run['month'] >= $this_month ) );
}
$json    = esc_attr( (string) wp_json_encode( $data, JSON_UNESCAPED_UNICODE ) );
$start   = static fn( $course ) => $course['runs'][0]['days'][0] ?? ( ! empty( $course['runs'][0]['month'] ) ? $course['runs'][0]['month'] . '-01' : '9999' );
$courses = array_values( array_filter( $courses, static fn( $course ) => (bool) $course['runs'] ) );
usort( $courses, static fn( $a, $b ) => $start( $a ) <=> $start( $b ) );

if ( ! $courses ) {
	$text = '' !== (string) ( $attributes['empty'] ?? '' ) ? (string) $attributes['empty'] : __( 'กำลังเปิดรอบใหม่ สอบถามวันเรียนได้ทาง LINE @hrideone', 'hri-core' );
	printf( '<div %s data-courses="%s"><p>%s</p></div>', get_block_wrapper_attributes( array( 'class' => 'hri-sched' ) ), $json, esc_html( $text ) ); // phpcs:ignore WordPress.Security.EscapeOutput -- core helper escapes, the data is escaped above.
	return;
}

$body = '';
foreach ( $courses as $course ) {
	$list = '';
	foreach ( $course['runs'] as $run ) {
		if ( $run['label'] ) {
			$dates = $run['label'];
		} elseif ( $run['days'] ) {
			$dates = hri_run_range( $run['days'] );
		} elseif ( $run['month'] ) {
			/* translators: %s: month and year */
			$dates = sprintf( __( '%s · รอยืนยันวัน', 'hri-core' ), wp_date( 'F Y', (int) strtotime( $run['month'] . '-01' ) ) );
		} else {
			$dates = __( 'รอยืนยันวัน', 'hri-core' );
		}
		$more = array();
		if ( count( $run['days'] ) > 2 && ! $run['label'] && ! $run['span'] ) {
			$more[] = hri_run_days( $run['days'] );
		}
		if ( $run['note'] ) {
			$more[] = $run['note'];
		}
		foreach ( $run['more'] as $item ) {
			$more[] = $item['label'] . ' ' . hri_run_range( $item['days'] );
		}
		if ( $run['full'] ) {
			$more[] = __( 'เต็มแล้ว', 'hri-core' );
		}
		$list .= sprintf(
			'<li><span>%1$s</span> <strong>%2$s</strong>%3$s</li>',
			'' !== $run['batch'] ? esc_html( sprintf( /* translators: %s: batch number */ __( 'รุ่น %s', 'hri-core' ), $run['batch'] ) ) : '',
			esc_html( $dates ),
			$more ? '<small>' . esc_html( implode( ' · ', $more ) ) . '</small>' : ''
		);
	}
	$name  = $course['link'] ? sprintf( '<a href="%s">%s</a>', esc_url( $course['link'] ), esc_html( $course['title'] ) ) : esc_html( $course['title'] );
	$body .= sprintf(
		'<tr><th scope="row">%1$s</th><td><ul>%2$s</ul></td><td>%3$s</td></tr>',
		$name,
		$list,
		$course['link'] ? '<a class="hri-sched__go" href="' . esc_url( $course['link'] ) . '">' . esc_html__( 'ดูรายละเอียด', 'hri-core' ) . '</a>' : ''
	);
}

// Without the page script this table is what a visitor reads.
printf(
	'<div %1$s data-courses="%7$s"><table><thead><tr><th scope="col">%2$s</th><th scope="col">%3$s</th><th scope="col"><span class="screen-reader-text">%4$s</span></th></tr></thead><tbody>%5$s</tbody></table>%6$s</div>',
	get_block_wrapper_attributes( array( 'class' => 'hri-sched' ) ), // phpcs:ignore WordPress.Security.EscapeOutput -- core helper escapes.
	esc_html__( 'หลักสูตร', 'hri-core' ),
	esc_html__( 'รุ่นและวันอบรม', 'hri-core' ),
	esc_html__( 'ลิงก์', 'hri-core' ),
	$body, // phpcs:ignore WordPress.Security.EscapeOutput -- escaped above.
	'',
	$json // phpcs:ignore WordPress.Security.EscapeOutput -- escaped above.
);
