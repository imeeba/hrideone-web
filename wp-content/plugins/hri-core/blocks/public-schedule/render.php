<?php
/**
 * Public schedule (server-rendered): the coming classes of every course, the course that starts first on top.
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
			'runs'  => hri_upcoming_runs( $course['runs'] ),
		);
	}
}
foreach ( (array) ( $attributes['extra'] ?? array() ) as $item ) {
	if ( is_array( $item ) && '' !== trim( (string) ( $item['title'] ?? '' ) ) ) {
		$course    = hri_course_normalize( $item );
		$courses[] = array(
			'title' => sanitize_text_field( (string) $item['title'] ),
			'link'  => esc_url_raw( (string) ( $item['link'] ?? '' ) ),
			'runs'  => hri_upcoming_runs( $course['runs'] ),
		);
	}
}
$courses = array_values( array_filter( $courses, static fn( $course ) => (bool) $course['runs'] ) );
usort( $courses, static fn( $a, $b ) => ( $a['runs'][0]['days'][0] ?? '9999' ) <=> ( $b['runs'][0]['days'][0] ?? '9999' ) );

if ( ! $courses ) {
	$text = '' !== (string) ( $attributes['empty'] ?? '' ) ? (string) $attributes['empty'] : __( 'กำลังเปิดรอบใหม่ สอบถามวันเรียนได้ทาง LINE @hrideone', 'hri-core' );
	printf( '<div %s><p>%s</p></div>', get_block_wrapper_attributes( array( 'class' => 'hri-sched' ) ), esc_html( $text ) ); // phpcs:ignore WordPress.Security.EscapeOutput -- core helper escapes.
	return;
}

$body = '';
$data = array();
foreach ( $courses as $course ) {
	$list  = '';
	$items = array();
	foreach ( $course['runs'] as $run ) {
		$dates = $run['days'] ? hri_run_range( $run['days'] ) : __( 'รอยืนยันวัน', 'hri-core' );
		$more  = array();
		if ( count( $run['days'] ) > 2 ) {
			$more[] = hri_run_days( $run['days'] );
		}
		if ( $run['note'] ) {
			$more[] = $run['note'];
		}
		if ( $run['full'] ) {
			$more[] = __( 'เต็มแล้ว', 'hri-core' );
		}
		$list   .= sprintf(
			'<li><span>%1$s</span> <strong>%2$s</strong>%3$s</li>',
			'' !== $run['batch'] ? esc_html( sprintf( /* translators: %s: batch number */ __( 'รุ่น %s', 'hri-core' ), $run['batch'] ) ) : '',
			esc_html( $dates ),
			$more ? '<small>' . esc_html( implode( ' · ', $more ) ) . '</small>' : ''
		);
		$items[] = array(
			'batch' => $run['batch'],
			'first' => $run['days'][0] ?? '',
			'short' => $run['days'] ? hri_thai_date( $run['days'][0], false, false ) : __( 'รอยืนยัน', 'hri-core' ),
			'dates' => $dates,
			'note'  => $run['note'],
			'full'  => $run['full'],
		);
	}
	$name  = $course['link'] ? sprintf( '<a href="%s">%s</a>', esc_url( $course['link'] ), esc_html( $course['title'] ) ) : esc_html( $course['title'] );
	$body .= sprintf(
		'<tr><th scope="row">%1$s</th><td><ul>%2$s</ul></td><td>%3$s</td></tr>',
		$name,
		$list,
		$course['link'] ? '<a class="hri-sched__go" href="' . esc_url( $course['link'] ) . '">' . esc_html__( 'ดูรายละเอียด', 'hri-core' ) . '</a>' : ''
	);
	$data[] = array(
		'title' => $course['title'],
		'link'  => $course['link'],
		'runs'  => $items,
	);
}

// The page script of Public Training shows the next class on each course card from this copy.
printf(
	'<div %1$s data-courses="%7$s"><table><thead><tr><th scope="col">%2$s</th><th scope="col">%3$s</th><th scope="col"><span class="screen-reader-text">%4$s</span></th></tr></thead><tbody>%5$s</tbody></table>%6$s</div>',
	get_block_wrapper_attributes( array( 'class' => 'hri-sched' ) ), // phpcs:ignore WordPress.Security.EscapeOutput -- core helper escapes.
	esc_html__( 'หลักสูตร', 'hri-core' ),
	esc_html__( 'รุ่นและวันอบรม', 'hri-core' ),
	esc_html__( 'ลิงก์', 'hri-core' ),
	$body, // phpcs:ignore WordPress.Security.EscapeOutput -- escaped above.
	'',
	esc_attr( (string) wp_json_encode( $data, JSON_UNESCAPED_UNICODE ) )
);
