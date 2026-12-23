<?php
/**
 * เทียบเนื้อหาก่อน/หลัง แล้วคืนรายการสิ่งที่เปลี่ยนเป็นข้อความภาษาไทย
 *
 * ทุกฟังก์ชันคืน array ของ [ 'where' => ส่วนไหน, 'what' => เปลี่ยนอะไร, 'before' => '', 'after' => '' ]
 */

defined( 'ABSPATH' ) || exit;

function hri_ea_change( $where, $what, $before = '', $after = '' ) {
	return compact( 'where', 'what', 'before', 'after' );
}

/** ตัด HTML และช่องว่างส่วนเกินออก เหลือข้อความอ่านง่าย */
function hri_ea_plain( $value, $max = 0 ) {
	$text = is_scalar( $value ) ? (string) $value : '';
	$text = html_entity_decode( wp_strip_all_tags( $text ), ENT_QUOTES, 'UTF-8' );
	$text = trim( preg_replace( '/[\s\x{00A0}]+/u', ' ', $text ) ?? $text );
	if ( $max && mb_strlen( $text ) > $max ) {
		$text = mb_substr( $text, 0, $max ) . '…';
	}
	return $text;
}

/** ข้อความยาว: ตัดเหลือเฉพาะช่วงที่ต่างกัน พร้อมข้อความข้างเคียงเล็กน้อย */
function hri_ea_focus( $before, $after, $context = 30, $max = 240 ) {
	$a = hri_ea_plain( $before );
	$b = hri_ea_plain( $after );
	if ( $a === $b ) {
		// ต่างกันเฉพาะโค้ด/การจัดรูปแบบ
		return array( '', '' );
	}
	$la = mb_strlen( $a );
	$lb = mb_strlen( $b );
	if ( max( $la, $lb ) > 120 ) {
		$ca    = mb_str_split( $a );
		$cb    = mb_str_split( $b );
		$short = min( $la, $lb );
		$start = 0;
		while ( $start < $short && $ca[ $start ] === $cb[ $start ] ) {
			++$start;
		}
		$end = 0;
		while ( $end < $short - $start && $ca[ $la - 1 - $end ] === $cb[ $lb - 1 - $end ] ) {
			++$end;
		}
		$from = max( 0, $start - $context );
		$tail = max( 0, $end - $context );
		$a    = ( $from ? '…' : '' ) . mb_substr( $a, $from, $la - $tail - $from ) . ( $tail ? '…' : '' );
		$b    = ( $from ? '…' : '' ) . mb_substr( $b, $from, $lb - $tail - $from ) . ( $tail ? '…' : '' );
	}
	return array( hri_ea_plain( $a, $max ), hri_ea_plain( $b, $max ) );
}

/** แปลงค่าให้เทียบกันได้ ไม่สนลำดับ key และค่าว่าง */
function hri_ea_normalize( $value ) {
	if ( ! is_array( $value ) ) {
		return is_scalar( $value ) ? (string) $value : '';
	}
	$out = array();
	foreach ( $value as $key => $item ) {
		$item = hri_ea_normalize( $item );
		if ( '' !== $item && array() !== $item ) {
			$out[ $key ] = $item;
		}
	}
	if ( ! array_is_list( $value ) ) {
		ksort( $out );
	}
	return $out;
}

/* ---------------------------------------------------------------- Elementor */

/** คลี่ element ทั้งหน้าเป็นรายการแบน พร้อมบอกว่าอยู่ในส่วนที่เท่าไร */
function hri_ea_flatten( $elements, $parent = '', $section = '' ) {
	$flat = array();
	foreach ( array_values( (array) $elements ) as $i => $el ) {
		if ( empty( $el['id'] ) ) {
			continue;
		}
		$where = $section;
		if ( '' === $parent ) {
			$name  = hri_ea_element_title( $el );
			$where = 'ส่วนที่ ' . ( $i + 1 ) . ( '' !== $name ? ' “' . $name . '”' : '' );
		}
		$children            = isset( $el['elements'] ) && is_array( $el['elements'] ) ? $el['elements'] : array();
		$flat[ $el['id'] ]   = array(
			'el'      => $el,
			'type'    => ( $el['widgetType'] ?? '' ) ?: ( $el['elType'] ?? '' ),
			'parent'  => $parent,
			'section' => $where,
			'order'   => array_values( array_filter( array_column( $children, 'id' ) ) ),
		);
		$flat += hri_ea_flatten( $children, $el['id'], $where );
	}
	return $flat;
}

/** ชื่อส่วน: ชื่อที่ตั้งใน Structure ก่อน ถ้าไม่มีใช้หัวข้อแรกข้างใน */
function hri_ea_element_title( $el ) {
	if ( ! empty( $el['settings']['_title'] ) ) {
		return hri_ea_plain( $el['settings']['_title'], 60 );
	}
	if ( 'heading' === ( $el['widgetType'] ?? '' ) && ! empty( $el['settings']['title'] ) ) {
		return hri_ea_plain( $el['settings']['title'], 60 );
	}
	foreach ( (array) ( $el['elements'] ?? array() ) as $child ) {
		$title = hri_ea_element_title( $child );
		if ( '' !== $title ) {
			return $title;
		}
	}
	return '';
}

function hri_ea_widget_label( $type ) {
	$labels = array(
		'heading'          => 'หัวข้อ',
		'text-editor'      => 'ข้อความ',
		'image'            => 'รูปภาพ',
		'button'           => 'ปุ่ม',
		'video'            => 'วิดีโอ',
		'icon'             => 'ไอคอน',
		'icon-list'        => 'รายการไอคอน',
		'image-gallery'    => 'แกลเลอรีรูป',
		'gallery'          => 'แกลเลอรีรูป',
		'html'             => 'โค้ด HTML',
		'shortcode'        => 'Shortcode',
		'form'             => 'ฟอร์ม',
		'container'        => 'กล่อง (container)',
		'section'          => 'section',
		'column'           => 'คอลัมน์',
		'nav-menu'         => 'เมนู',
		'accordion'        => 'Accordion',
		'nested-accordion' => 'Accordion',
		'template'         => 'Template',
	);
	return $labels[ $type ] ?? $type;
}

/** คำอธิบาย element เช่น หัวข้อ “รอบเรียนเดือนมกราคม” */
function hri_ea_element_label( $item ) {
	$settings = is_array( $item['el']['settings'] ?? null ) ? $item['el']['settings'] : array();
	$text     = '';
	foreach ( array( '_title', 'title', 'text', 'editor', 'title_text', 'form_name' ) as $key ) {
		if ( ! empty( $settings[ $key ] ) && is_string( $settings[ $key ] ) ) {
			$text = hri_ea_plain( $settings[ $key ], 50 );
			break;
		}
	}
	return hri_ea_widget_label( $item['type'] ) . ( '' !== $text ? ' “' . $text . '”' : '' );
}

/** controls ของ widget จาก Elementor ใช้ดูชื่อช่องและค่าเริ่มต้น */
function hri_ea_controls( $item ) {
	static $cache = array();
	$type = $item['type'];
	if ( isset( $cache[ $type ] ) ) {
		return $cache[ $type ];
	}
	$controls = array();
	if ( class_exists( '\Elementor\Plugin' ) ) {
		try {
			$plugin = \Elementor\Plugin::$instance;
			$object = 'widget' === ( $item['el']['elType'] ?? '' )
				? $plugin->widgets_manager->get_widget_types( $type )
				: $plugin->elements_manager->get_element_types( $type );
			if ( $object ) {
				$controls = (array) $object->get_controls();
			}
		} catch ( \Throwable $e ) {
			$controls = array();
		}
	}
	return $cache[ $type ] = $controls;
}

/** คลี่ settings ซ้อนกันเป็น path => ค่า */
function hri_ea_leaves( $value, $path = '' ) {
	if ( ! is_array( $value ) ) {
		return array( $path => (string) $value );
	}
	$out  = array();
	$list = array_is_list( $value );
	foreach ( $value as $key => $item ) {
		// แถวใน repeater ใช้ _id เพื่อให้สลับลำดับแล้วยังจับคู่ถูก
		$name = $list && is_array( $item ) && ! empty( $item['_id'] ) ? '#' . $item['_id'] : $key;
		$out += hri_ea_leaves( $item, '' === $path ? (string) $name : $path . '/' . $name );
	}
	return $out;
}

function hri_ea_settings_changes( $where, $label, $old, $new, $controls ) {
	$old = is_array( $old ) ? $old : array();
	$new = is_array( $new ) ? $new : array();

	// ค่าที่เท่ากับค่าเริ่มต้นของ Elementor ถือว่าเท่ากับไม่ได้ตั้ง
	foreach ( array_unique( array_merge( array_keys( $old ), array_keys( $new ) ) ) as $key ) {
		$default = $controls[ $key ]['default'] ?? null;
		if ( null === $default ) {
			continue;
		}
		if ( ! array_key_exists( $key, $old ) ) {
			$old[ $key ] = $default;
		}
		if ( ! array_key_exists( $key, $new ) ) {
			$new[ $key ] = $default;
		}
	}
	$old = hri_ea_normalize( $old );
	$new = hri_ea_normalize( $new );
	if ( $old === $new ) {
		return array();
	}

	$a       = hri_ea_leaves( $old );
	$b       = hri_ea_leaves( $new );
	$changes = array();
	$styles  = array();
	$images  = array();

	foreach ( array_unique( array_merge( array_keys( $a ), array_keys( $b ) ) ) as $path ) {
		$before = $a[ $path ] ?? '';
		$after  = $b[ $path ] ?? '';
		if ( $before === $after ) {
			continue;
		}
		$parts = explode( '/', (string) $path );
		$top   = $parts[0];
		$last  = end( $parts );
		$type  = $controls[ $top ]['type'] ?? '';
		$base  = implode( '/', array_slice( $parts, 0, -1 ) );

		if ( '_id' === $last ) {
			continue;
		}
		if ( '__dynamic__' === $top ) {
			$changes[] = hri_ea_change( $where, $label . ': ข้อมูลไดนามิกของช่อง ' . $last );
			continue;
		}
		if ( 'custom_css' === $top ) {
			$changes[] = hri_ea_change( $where, $label . ': Custom CSS' );
			continue;
		}
		if ( 'html' === $top ) {
			list( $x, $y ) = hri_ea_focus( $before, $after );
			$changes[]     = hri_ea_change( $where, $label . ': โค้ด HTML', $x, $y );
			continue;
		}
		// รูป (มี id คู่กับ url) รวมเป็นรายการเดียวต่อรูป
		$is_media = '' !== $base && ( isset( $a[ $base . '/id' ] ) || isset( $b[ $base . '/id' ] ) )
			&& in_array( $last, array( 'id', 'url', 'alt', 'source', 'size' ), true );
		if ( $is_media || 'media' === $type ) {
			if ( ! isset( $images[ $base ] ) ) {
				$images[ $base ] = true;
				$x               = wp_basename( $a[ $base . '/url' ] ?? '' );
				$y               = wp_basename( $b[ $base . '/url' ] ?? '' );
				$changes[]       = hri_ea_change( $where, $label . ': รูป', $x === $y ? '' : $x, $x === $y ? '' : $y );
			}
			continue;
		}
		if ( 'url' === $last || str_ends_with( $last, '_url' ) ) {
			$changes[] = hri_ea_change( $where, $label . ': ลิงก์', $before, $after );
			continue;
		}
		$text_keys = '/(^|_)(title|text|editor|description|desc|content|caption|label|placeholder|name|heading|question|answer|message|price|date)$/';
		$is_text   = preg_match( $text_keys, $last ) || in_array( $type, array( 'textarea', 'wysiwyg' ), true );
		// ชื่ออย่าง title_color, text_align ไม่ตรงเงื่อนไขนี้ จึงตกไปเป็นสไตล์
		if ( $is_text && '_title' !== $top ) {
			list( $x, $y ) = hri_ea_focus( $before, $after );
			$changes[]     = '' === $x && '' === $y
				? hri_ea_change( $where, $label . ': การจัดรูปแบบข้อความ' )
				: hri_ea_change( $where, $label . ': ข้อความ', $x, $y );
			continue;
		}
		if ( '_title' === $top ) {
			$changes[] = hri_ea_change( $where, $label . ': ชื่อใน Structure', $before, $after );
			continue;
		}
		$name            = hri_ea_plain( $controls[ $top ]['label'] ?? '' );
		$styles[ $top ] = '' !== $name ? $name : $top;
	}

	if ( $styles ) {
		$names     = array_values( array_unique( $styles ) );
		$more      = count( $names ) > 6 ? ' และอีก ' . ( count( $names ) - 6 ) . ' อย่าง' : '';
		$changes[] = hri_ea_change( $where, $label . ': สไตล์/การตั้งค่า (' . implode( ', ', array_slice( $names, 0, 6 ) ) . $more . ')' );
	}
	return $changes;
}

/** เทียบ _elementor_data (JSON) ก่อน/หลัง */
function hri_ea_diff_elementor( $before, $after ) {
	$old_tree = json_decode( (string) $before, true );
	$new_tree = json_decode( (string) $after, true );
	$old_tree = is_array( $old_tree ) ? $old_tree : array();
	$new_tree = is_array( $new_tree ) ? $new_tree : array();
	$old      = hri_ea_flatten( $old_tree );
	$new      = hri_ea_flatten( $new_tree );
	$changes  = array();

	foreach ( $new as $id => $item ) {
		if ( ! isset( $old[ $id ] ) ) {
			// กล่องใหม่ทั้งกล่อง: บอกที่ตัวนอกสุดครั้งเดียว
			if ( '' === $item['parent'] || isset( $old[ $item['parent'] ] ) ) {
				$inside    = count( hri_ea_flatten( $item['el']['elements'] ?? array(), $id ) );
				$changes[] = hri_ea_change( $item['section'], 'เพิ่ม ' . hri_ea_element_label( $item ) . ( $inside ? " (ข้างในมี $inside ชิ้น)" : '' ) );
			}
			continue;
		}
		$was = $old[ $id ];
		if ( $was['parent'] !== $item['parent'] ) {
			$changes[] = hri_ea_change( $item['section'], 'ย้าย ' . hri_ea_element_label( $item ) . ( $was['section'] !== $item['section'] ? ' มาจาก' . $was['section'] : ' ไปอยู่อีกกล่อง' ) );
		}
		$changes = array_merge(
			$changes,
			hri_ea_settings_changes( $item['section'], hri_ea_element_label( $was ), $was['el']['settings'] ?? array(), $item['el']['settings'] ?? array(), hri_ea_controls( $item ) )
		);
		if ( hri_ea_reordered( $was['order'], $item['order'] ) ) {
			$changes[] = hri_ea_change( $item['section'], 'สลับลำดับของข้างใน ' . hri_ea_element_label( $item ) );
		}
	}
	foreach ( $old as $id => $item ) {
		if ( ! isset( $new[ $id ] ) && ( '' === $item['parent'] || isset( $new[ $item['parent'] ] ) ) ) {
			$inside    = count( hri_ea_flatten( $item['el']['elements'] ?? array(), $id ) );
			$changes[] = hri_ea_change( $item['section'] . ' (เลขเดิม)', 'ลบ ' . hri_ea_element_label( $item ) . ( $inside ? " (ข้างในมี $inside ชิ้น)" : '' ) );
		}
	}
	if ( hri_ea_reordered( array_column( $old_tree, 'id' ), array_column( $new_tree, 'id' ) ) ) {
		$changes[] = hri_ea_change( 'ทั้งหน้า', 'สลับลำดับส่วนของหน้า' );
	}
	return $changes;
}

/** ลำดับเปลี่ยนไหม โดยดูเฉพาะตัวที่มีทั้งก่อนและหลัง */
function hri_ea_reordered( $old, $new ) {
	return array_values( array_intersect( $old, $new ) ) !== array_values( array_intersect( $new, $old ) );
}

/* ---------------------------------------------------- Block / Classic editor */

/** คลี่บล็อกเป็นรายการ [ ชื่อบล็อก, โค้ดรวม attribute, หัวข้อที่อยู่ใต้, HTML ] */
function hri_ea_block_lines( $content ) {
	$lines   = array();
	$heading = '';
	$walk    = function ( $blocks ) use ( &$walk, &$lines, &$heading ) {
		foreach ( $blocks as $block ) {
			$html = trim( implode( '', array_filter( (array) $block['innerContent'], 'is_string' ) ) );
			if ( null === $block['blockName'] ) {
				foreach ( preg_split( '/\R+/', trim( $block['innerHTML'] ) ) as $line ) {
					if ( '' !== trim( $line ) ) {
						$lines[] = array( 'เนื้อหา', trim( $line ), $heading, trim( $line ) );
					}
				}
				continue;
			}
			if ( 'core/heading' === $block['blockName'] ) {
				$heading = hri_ea_plain( $html, 60 );
			}
			$lines[] = array( str_replace( 'core/', '', $block['blockName'] ), wp_json_encode( $block['attrs'] ) . $html, $heading, $html );
			$walk( $block['innerBlocks'] );
		}
	};
	$walk( parse_blocks( (string) $content ) );
	return $lines;
}

function hri_ea_diff_content( $before, $after ) {
	$old = hri_ea_block_lines( $before );
	$new = hri_ea_block_lines( $after );
	require_once ABSPATH . WPINC . '/wp-diff.php';

	$key     = static fn( $line ) => $line[0] . "\t" . preg_replace( '/\s+/', ' ', $line[1] );
	$engine  = new Text_Diff( 'native', array( array_map( $key, $old ), array_map( $key, $new ) ) );
	$labels  = array(
		'paragraph' => 'ย่อหน้า',
		'heading'   => 'หัวข้อ',
		'image'     => 'รูปภาพ',
		'button'    => 'ปุ่ม',
		'list-item' => 'รายการ',
		'group'     => 'กล่อง (group)',
		'cover'     => 'Cover',
		'html'      => 'โค้ด HTML',
	);
	$changes = array();
	$i       = 0;
	$j       = 0;
	foreach ( $engine->getDiff() as $op ) {
		$na = is_array( $op->orig ) ? count( $op->orig ) : 0;
		$nb = is_array( $op->final ) ? count( $op->final ) : 0;
		if ( ! $op instanceof Text_Diff_Op_copy ) {
			// จับคู่เฉพาะบล็อกชนิดเดียวกันว่าเป็นการ "แก้" ที่เหลือคือเพิ่มหรือลบ
			$removed = array_slice( $old, $i, $na );
			$pairs   = array();
			foreach ( array_slice( $new, $j, $nb ) as $y ) {
				$match = null;
				foreach ( $removed as $n => $x ) {
					if ( $x[0] === $y[0] ) {
						$match = $x;
						unset( $removed[ $n ] );
						break;
					}
				}
				$pairs[] = array( $match, $y );
			}
			foreach ( $removed as $x ) {
				$pairs[] = array( $x, null );
			}
			foreach ( $pairs as list( $x, $y ) ) {
				$line  = $y ?? $x;
				$where = '' !== $line[2] ? 'ใต้หัวข้อ “' . $line[2] . '”' : 'ช่วงต้นของหน้า';
				$name  = $labels[ $line[0] ] ?? $line[0];
				list( $p, $q ) = hri_ea_focus( $x[3] ?? '', $y[3] ?? '' );
				if ( ! $x ) {
					$changes[] = hri_ea_change( $where, "เพิ่ม $name", '', $q );
				} elseif ( ! $y ) {
					$changes[] = hri_ea_change( $where, "ลบ $name", $p, '' );
				} else {
					$changes[] = hri_ea_change( $where, '' === $p && '' === $q ? "แก้การตั้งค่า $name" : "แก้ $name", $p, $q );
				}
			}
		}
		$i += $na;
		$j += $nb;
	}
	return $changes;
}
