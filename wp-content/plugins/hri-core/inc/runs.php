<?php
/**
 * Course pages: price and class dates ("รอบเรียน").
 *
 * An editor fills them in the "รอบเรียนและราคา" block (hri/course-runs) inside the course page, so the
 * page is the only place to edit. When the page is saved, a copy goes to the post meta `_hri_course`,
 * which other pages (the Public Training list, menus) can query without parsing every page.
 *
 * Other blocks of the same page can show a value of that block through the `hri/course` block binding,
 * so the batch number, price and registration link are typed once.
 *
 * @package hri-core
 */

defined( 'ABSPATH' ) || exit;

const HRI_COURSE_META = '_hri_course';

/**
 * First block with this name in a block tree, or null.
 *
 * @param array[] $blocks Parsed blocks.
 */
function hri_find_block( array $blocks, string $name ): ?array {
	foreach ( $blocks as $block ) {
		if ( ( $block['blockName'] ?? '' ) === $name ) {
			return $block;
		}
		$found = hri_find_block( $block['innerBlocks'] ?? array(), $name );
		if ( $found ) {
			return $found;
		}
	}
	return null;
}

/**
 * A `Y-m-d` date, or '' when the value is not one.
 *
 * @param mixed $value Raw value.
 */
function hri_run_date( $value ): string {
	$date = is_string( $value ) ? DateTimeImmutable::createFromFormat( '!Y-m-d', $value ) : false;
	return $date && $date->format( 'Y-m-d' ) === $value ? $value : '';
}

/**
 * Clean attributes of a runs block, sorted by first day. Runs without any date go last.
 *
 * @param array $attributes Block attributes.
 * @return array{price:int,priceNormal:int,earlyUntil:string,applyUrl:string,lineUrl:string,runs:array<int,array<string,mixed>>}
 */
function hri_course_normalize( array $attributes ): array {
	$runs = array();
	foreach ( (array) ( $attributes['runs'] ?? array() ) as $run ) {
		if ( ! is_array( $run ) ) {
			continue;
		}
		$days = array_values( array_unique( array_filter( array_map( 'hri_run_date', (array) ( $run['days'] ?? array() ) ) ) ) );
		sort( $days );
		// What belongs to the class besides its class days (a final presentation, a study trip, a follow-up).
		$more = array();
		foreach ( (array) ( $run['more'] ?? array() ) as $item ) {
			$label = is_array( $item ) ? sanitize_text_field( (string) ( $item['label'] ?? '' ) ) : '';
			$dates = is_array( $item ) ? array_values( array_unique( array_filter( array_map( 'hri_run_date', (array) ( $item['days'] ?? array() ) ) ) ) ) : array();
			sort( $dates );
			if ( '' !== $label && $dates ) {
				$more[] = array(
					'label' => $label,
					'days'  => $dates,
				);
			}
		}
		$month  = (string) ( $run['month'] ?? '' );
		$runs[] = array(
			'batch' => sanitize_text_field( (string) ( $run['batch'] ?? '' ) ),
			'days'  => $days,
			'time'  => sanitize_text_field( (string) ( $run['time'] ?? '' ) ),
			'venue' => sanitize_text_field( (string) ( $run['venue'] ?? '' ) ),
			'note'  => sanitize_text_field( (string) ( $run['note'] ?? '' ) ),
			'full'  => ! empty( $run['full'] ),
			// A class with a name of its own; words shown in place of the dates; the month of a class whose days
			// are not fixed yet (YYYY-MM); and whether only the first and the last day are known.
			'name'  => sanitize_text_field( (string) ( $run['name'] ?? '' ) ),
			'label' => sanitize_text_field( (string) ( $run['label'] ?? '' ) ),
			'month' => ! $days && preg_match( '/^\d{4}-(0[1-9]|1[0-2])$/', $month ) ? $month : '',
			'span'  => ! empty( $run['span'] ),
			'more'  => $more,
		);
	}
	usort( $runs, static fn( $a, $b ) => ( $a['days'][0] ?? ( $a['month'] ? $a['month'] . '-01' : '9999' ) ) <=> ( $b['days'][0] ?? ( $b['month'] ? $b['month'] . '-01' : '9999' ) ) );

	return array(
		'price'       => max( 0, (int) ( $attributes['price'] ?? 0 ) ),
		'priceNormal' => max( 0, (int) ( $attributes['priceNormal'] ?? 0 ) ),
		'earlyUntil'  => hri_run_date( $attributes['earlyUntil'] ?? '' ),
		'applyUrl'    => esc_url_raw( (string) ( $attributes['applyUrl'] ?? '' ) ),
		'lineUrl'     => esc_url_raw( (string) ( $attributes['lineUrl'] ?? '' ) ),
		'runs'        => $runs,
	);
}

/**
 * Course data of a page, read from its content; null when the page has no runs block.
 */
function hri_course_data( int $post_id ): ?array {
	static $cache = array();
	if ( ! array_key_exists( $post_id, $cache ) ) {
		$content           = (string) get_post_field( 'post_content', $post_id );
		$block             = has_block( 'hri/course-runs', $content ) ? hri_find_block( parse_blocks( $content ), 'hri/course-runs' ) : null;
		$cache[ $post_id ] = $block ? hri_course_normalize( $block['attrs'] ) : null;
	}
	return $cache[ $post_id ];
}

/**
 * Runs whose last day is today or later (runs without dates count as upcoming).
 *
 * @param array[] $runs Normalized runs.
 * @return array[]
 */
function hri_upcoming_runs( array $runs ): array {
	$today = wp_date( 'Y-m-d' );
	return array_values( array_filter( $runs, static fn( $run ) => ! $run['days'] || end( $run['days'] ) >= $today ) );
}

/**
 * The price that applies today.
 *
 * @param array $course Normalized course data.
 * @return array{amount:int,early:bool}
 */
function hri_course_price( array $course ): array {
	$early = $course['price'] && ( ! $course['earlyUntil'] || wp_date( 'Y-m-d' ) < $course['earlyUntil'] );
	if ( $early || ! $course['priceNormal'] ) {
		return array(
			'amount' => $course['price'],
			'early'  => $early && $course['priceNormal'] > $course['price'],
		);
	}
	return array(
		'amount' => $course['priceNormal'],
		'early'  => false,
	);
}

/**
 * Thai date: "5 ก.พ. 2570" or "5 มกราคม 2570".
 *
 * @param string $date      `Y-m-d`.
 * @param bool   $long      Full month name.
 * @param bool   $with_year Add the Buddhist year.
 */
function hri_thai_date( string $date, bool $long = false, bool $with_year = true ): string {
	$short_months = array( 'ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.' );
	$long_months  = array( 'มกราคม', 'กุมภาพันธ์', 'มีนาคม', 'เมษายน', 'พฤษภาคม', 'มิถุนายน', 'กรกฎาคม', 'สิงหาคม', 'กันยายน', 'ตุลาคม', 'พฤศจิกายน', 'ธันวาคม' );
	list( $y, $m, $d ) = array_map( 'intval', explode( '-', $date ) );
	$months = $long ? $long_months : $short_months;
	return $d . ' ' . $months[ $m - 1 ] . ( $with_year ? ' ' . ( $y + 543 ) : '' );
}

/**
 * "5 ก.พ. – 5 มี.ค. 2570", or one date for a one-day class.
 *
 * @param string[] $days Sorted `Y-m-d` dates.
 */
function hri_run_range( array $days ): string {
	if ( ! $days ) {
		return __( 'รอยืนยันวัน', 'hri-core' );
	}
	$first = reset( $days );
	$last  = end( $days );
	if ( $first === $last ) {
		return hri_thai_date( $first );
	}
	return hri_thai_date( $first, false, substr( $first, 0, 4 ) !== substr( $last, 0, 4 ) ) . ' – ' . hri_thai_date( $last );
}

/**
 * Every class day, grouped by month: "5, 12, 19, 26 ก.พ., 5 มี.ค."
 *
 * @param string[] $days Sorted `Y-m-d` dates.
 */
function hri_run_days( array $days ): string {
	$months = array();
	foreach ( $days as $day ) {
		$months[ substr( $day, 0, 7 ) ][] = $day;
	}
	$parts = array();
	foreach ( $months as $list ) {
		$last    = array_pop( $list );
		$numbers = array_map( static fn( $day ) => (string) (int) substr( $day, 8 ), $list );
		$parts[] = implode( ', ', array_merge( $numbers, array( hri_thai_date( $last, false, false ) ) ) );
	}
	return implode( ', ', $parts );
}

/**
 * Keep the queryable copy up to date.
 */
add_action(
	'save_post_page',
	static function ( $post_id, $post ) {
		if ( wp_is_post_revision( $post_id ) || wp_is_post_autosave( $post_id ) ) {
			return;
		}
		$block = hri_find_block( parse_blocks( $post->post_content ), 'hri/course-runs' );
		if ( $block ) {
			update_post_meta( $post_id, HRI_COURSE_META, wp_slash( hri_course_normalize( $block['attrs'] ) ) );
		} else {
			delete_post_meta( $post_id, HRI_COURSE_META );
		}
	},
	10,
	2
);

/**
 * Value of one course field for the block binding.
 */
function hri_course_binding_value( string $key, array $course ): string {
	$run = hri_upcoming_runs( $course['runs'] )[0] ?? null;
	switch ( $key ) {
		case 'batch':
			/* translators: %s: batch number */
			return $run && '' !== $run['batch'] ? sprintf( __( 'รุ่นที่ %s', 'hri-core' ), $run['batch'] ) : '';
		case 'price':
			return number_format( hri_course_price( $course )['amount'] );
		case 'price_label':
			return hri_course_price( $course )['early'] ? __( 'บาท ราคาพิเศษ', 'hri-core' ) : __( 'บาท', 'hri-core' );
		case 'dates':
			return $run ? hri_run_range( $run['days'] ) : '';
		case 'apply_url':
			return $course['applyUrl'];
	}
	return '';
}

add_action(
	'init',
	static function () {
		register_block_bindings_source(
			'hri/course',
			array(
				'label'              => __( 'จากบล็อกรอบเรียนและราคา', 'hri-core' ),
				'uses_context'       => array( 'postId' ),
				'get_value_callback' => static function ( array $args, $block ) {
					$course = hri_course_data( (int) ( $block->context['postId'] ?? get_the_ID() ) );
					$value  = $course ? hri_course_binding_value( (string) ( $args['key'] ?? '' ), $course ) : '';
					// null keeps the text saved in the block.
					return '' === $value ? null : $value;
				},
			)
		);
	}
);

/**
 * Course node for the JSON-LD graph (inc/schema.php): price and upcoming class dates.
 *
 * @return array<string,mixed>|null
 */
function hri_schema_course_page( int $post_id, string $url ): ?array {
	$course = hri_course_data( $post_id );
	if ( ! $course ) {
		return null;
	}
	$price = hri_course_price( $course );
	$offer = $price['amount'] ? array(
		'@type'         => 'Offer',
		'category'      => 'Paid',
		'price'         => $price['amount'],
		'priceCurrency' => 'THB',
		'url'           => $url,
	) : null;
	$runs  = array();
	foreach ( hri_upcoming_runs( $course['runs'] ) as $run ) {
		if ( ! $run['days'] ) {
			continue;
		}
		$runs[] = array_filter(
			array(
				'@type'          => 'CourseInstance',
				'name'           => trim( get_the_title( $post_id ) . ' ' . ( '' !== $run['batch'] ? sprintf( /* translators: %s: batch number */ __( 'รุ่นที่ %s', 'hri-core' ), $run['batch'] ) : '' ) ),
				'courseMode'     => 'Onsite',
				'startDate'      => $run['days'][0],
				'endDate'        => end( $run['days'] ),
				'courseSchedule' => array(
					'@type'           => 'Schedule',
					'repeatCount'     => count( $run['days'] ),
					'repeatFrequency' => 'Weekly',
				),
				'location'       => $run['venue'] ? array(
					'@type'   => 'Place',
					'name'    => $run['venue'],
					'address' => 'Bangkok, Thailand',
				) : null,
			)
		);
	}
	return array_filter(
		array(
			'@type'             => 'Course',
			'@id'               => $url . '#course',
			'name'              => get_the_title( $post_id ),
			'description'       => hri_seo_description( $post_id ),
			'url'               => $url,
			'inLanguage'        => 'th',
			'provider'          => array( '@id' => hri_schema_org_id() ),
			'offers'            => $offer,
			'hasCourseInstance' => $runs,
		)
	);
}
