<?php
/**
 * Plugin Name: HRI Edit Alert
 * Description: ส่งอีเมลและเก็บบันทึกเมื่อมีคนแก้หน้าเว็บ บอกว่าใครแก้หน้าไหน ส่วนไหน ก่อนและหลังเป็นอย่างไร (รองรับ Elementor, block editor และ ACF)
 * Version: 1.2.1
 * Requires at least: 6.4
 * Requires PHP: 8.1
 */

defined( 'ABSPATH' ) || exit;

require_once __DIR__ . '/includes/diff.php';

final class HRI_Edit_Alert {

	const OPTION     = 'hri_edit_alert';
	const PAGE       = 'hri-edit-alert';
	const KEEP_DAYS  = 365;
	const MAX_CHANGE = 60;

	/** meta ที่ถือว่าเป็นเนื้อหาหรือการตั้งค่าของหน้า ที่เหลือคือข้อมูลภายในของปลั๊กอิน */
	const META = array(
		'_elementor_data'          => 'เนื้อหา Elementor',
		'_elementor_page_settings' => 'ตั้งค่าหน้า',
		'_elementor_code'          => 'Custom Code',
		'_elementor_conditions'    => 'เงื่อนไขการแสดงผล',
		'_wp_page_template'        => 'Template ของหน้า',
		'_thumbnail_id'            => 'รูปหลัก (featured image)',
		'rank_math_title'          => 'SEO title',
		'rank_math_description'    => 'SEO description',
		'rank_math_focus_keyword'  => 'SEO keyword',
		'_menu_item_url'           => 'ลิงก์เมนู',
		'_menu_item_menu_item_parent' => 'เมนูแม่',
	);

	/** สภาพก่อนแก้ของแต่ละโพสต์ที่ถูกแตะใน request นี้ */
	private static $before = array();
	private static $deleted = array();

	public static function init() {
		add_action( 'pre_post_update', array( __CLASS__, 'snapshot' ), 1 );
		add_action( 'wp_insert_post', array( __CLASS__, 'on_insert' ), 1, 3 );
		add_action( 'before_delete_post', array( __CLASS__, 'on_delete' ), 1 );
		add_action( 'update_post_meta', fn( $mid, $id, $key ) => self::on_meta( $id, $key ), 1, 3 );
		add_action( 'add_post_meta', fn( $id, $key ) => self::on_meta( $id, $key ), 1, 2 );
		add_action( 'delete_post_meta', fn( $mids, $id, $key ) => self::on_meta( $id, $key ), 1, 3 );
		add_action( 'shutdown', array( __CLASS__, 'finish' ), 100 );

		add_action( 'phpmailer_init', array( __CLASS__, 'fix_envelope_sender' ), 99 );
		add_action( 'admin_menu', array( __CLASS__, 'menu' ) );
		add_action( 'admin_post_hri_ea_save', array( __CLASS__, 'save_settings' ) );
	}

	public static function table() {
		return $GLOBALS['wpdb']->prefix . 'hri_edit_log';
	}

	public static function activate() {
		global $wpdb;
		require_once ABSPATH . 'wp-admin/includes/upgrade.php';
		dbDelta(
			'CREATE TABLE ' . self::table() . " (
			id bigint(20) unsigned NOT NULL AUTO_INCREMENT,
			created_at datetime NOT NULL,
			user_id bigint(20) unsigned NOT NULL,
			user_name varchar(190) NOT NULL,
			post_id bigint(20) unsigned NOT NULL,
			post_title text NOT NULL,
			post_type varchar(40) NOT NULL,
			action varchar(60) NOT NULL,
			changes longtext NOT NULL,
			emailed varchar(20) NOT NULL DEFAULT '',
			PRIMARY KEY  (id),
			KEY created_at (created_at),
			KEY user_id (user_id)
			) " . $wpdb->get_charset_collate() . ';'
		);
		$user = wp_get_current_user();
		if ( false === get_option( self::OPTION ) && $user->ID ) {
			add_option(
				self::OPTION,
				array(
					'emails' => array( $user->user_email ),
					'skip'   => array( $user->ID ),
				)
			);
		}
	}

	public static function settings() {
		return wp_parse_args(
			get_option( self::OPTION, array() ),
			array(
				'emails' => array(),
				'from'   => '',
				'skip'   => array(),
			)
		);
	}

	/* ------------------------------------------------------- เก็บสภาพก่อนแก้ */

	private static function watched( $post ) {
		if ( ! $post instanceof WP_Post || in_array( $post->post_type, array( 'revision', 'attachment', 'customize_changeset', 'oembed_cache' ), true ) ) {
			return false;
		}
		$type = get_post_type_object( $post->post_type );
		return $type && ( $type->public || $type->show_ui || 'nav_menu_item' === $post->post_type )
			&& ! str_starts_with( $post->post_type, 'acf-' );
	}

	private static function tracked_meta( $id ) {
		$meta = array();
		foreach ( (array) get_post_meta( $id ) as $key => $values ) {
			// ช่องของ ACF จะมี key คู่กันที่ขึ้นต้นด้วย _ และเก็บ field_xxx
			$is_acf = '_' !== $key[0] && str_starts_with( (string) get_post_meta( $id, '_' . $key, true ), 'field_' );
			if ( isset( self::META[ $key ] ) || $is_acf ) {
				$meta[ $key ] = maybe_unserialize( $values[0] );
			}
		}
		return $meta;
	}

	private static function state( $id ) {
		$post = get_post( $id );
		if ( ! self::watched( $post ) ) {
			return null;
		}
		$terms = array();
		foreach ( get_object_taxonomies( $post->post_type, 'objects' ) as $tax ) {
			if ( $tax->show_ui ) {
				$names = wp_get_object_terms( $id, $tax->name, array( 'fields' => 'names' ) );
				if ( ! is_wp_error( $names ) ) {
					sort( $names );
					$terms[ $tax->labels->name ] = implode( ', ', $names );
				}
			}
		}
		return array(
			'post'  => clone $post,
			'meta'  => self::tracked_meta( $id ),
			'terms' => $terms,
		);
	}

	public static function snapshot( $id ) {
		$id = (int) $id;
		if ( get_current_user_id() && ! array_key_exists( $id, self::$before ) ) {
			self::$before[ $id ] = self::state( $id );
		}
	}

	public static function on_meta( $id, $key ) {
		if ( isset( self::META[ $key ] ) || '_' !== ( $key[0] ?? '_' ) ) {
			self::snapshot( $id );
		}
	}

	public static function on_insert( $id, $post, $update ) {
		if ( ! $update && get_current_user_id() && self::watched( $post ) ) {
			self::$before[ (int) $id ] = 'new';
		}
	}

	public static function on_delete( $id ) {
		$post = get_post( $id );
		if ( get_current_user_id() && self::watched( $post ) && 'auto-draft' !== $post->post_status ) {
			self::$deleted[ (int) $id ] = clone $post;
		}
		self::$before[ (int) $id ] = null;
	}

	/* ------------------------------------------------------------ เทียบและแจ้ง */

	public static function finish() {
		// ปัญหาในปลั๊กอินนี้ต้องไม่ทำให้การบันทึกหน้าของผู้ใช้พัง
		try {
			$entries = array();
			foreach ( self::$before as $id => $state ) {
				$entry = $state ? self::compare( $id, $state ) : null;
				if ( $entry ) {
					$entries[] = $entry;
				}
			}
			foreach ( self::$deleted as $post ) {
				$entries[] = self::entry( $post, 'ลบถาวร', array() );
			}
			self::$before  = array();
			self::$deleted = array();
			if ( $entries ) {
				self::record( $entries );
			}
		} catch ( \Throwable $e ) {
			error_log( 'HRI Edit Alert: ' . $e->getMessage() . ' @ ' . $e->getFile() . ':' . $e->getLine() );
		}
	}

	private static function entry( $post, $action, $changes ) {
		$lang  = apply_filters( 'wpml_post_language_details', null, $post->ID );
		$lang  = is_array( $lang ) ? (string) ( $lang['language_code'] ?? '' ) : '';
		$title = 'nav_menu_item' === $post->post_type
			? wp_setup_nav_menu_item( clone $post )->title
			: $post->post_title;
		$title = '' !== (string) $title ? $title : '(ไม่มีชื่อ #' . $post->ID . ')';
		return array(
			'post_id' => $post->ID,
			'title'   => $title . ( '' !== $lang && 'th' !== $lang ? ' [' . strtoupper( $lang ) . ']' : '' ),
			'type'    => $post->post_type,
			'action'  => $action,
			'changes' => array_slice( $changes, 0, self::MAX_CHANGE ),
			'more'    => max( 0, count( $changes ) - self::MAX_CHANGE ),
		);
	}

	private static function compare( $id, $state ) {
		$now = self::state( $id );
		if ( ! $now || 'auto-draft' === $now['post']->post_status ) {
			return null;
		}
		$post = $now['post'];
		if ( 'new' === $state || 'auto-draft' === $state['post']->post_status ) {
			return self::entry( $post, 'สร้างใหม่', array() );
		}
		$old     = $state['post'];
		$changes = array();
		$action  = 'แก้ไข';

		if ( $old->post_status !== $post->post_status ) {
			$action    = 'trash' === $post->post_status ? 'ย้ายไปถังขยะ' : ( 'publish' === $post->post_status ? 'เผยแพร่' : 'เปลี่ยนสถานะ' );
			$changes[] = hri_ea_change( 'ตั้งค่าหน้า', 'สถานะ', self::status( $old->post_status ), self::status( $post->post_status ) );
		}
		$fields = array(
			'post_title'    => 'ชื่อหน้า',
			'post_excerpt'  => 'คำโปรย (excerpt)',
			'post_password' => 'รหัสผ่านหน้า',
			'post_parent'   => 'หน้าแม่',
			'menu_order'    => 'ลำดับ',
		);
		if ( 'trash' !== $post->post_status && 'trash' !== $old->post_status ) {
			$fields['post_name'] = 'ที่อยู่หน้า (slug)';
		}
		foreach ( $fields as $field => $label ) {
			if ( (string) $old->$field !== (string) $post->$field ) {
				// ไม่ส่งรหัสผ่านทางอีเมล
				$hide      = 'post_password' === $field;
				$changes[] = hri_ea_change( 'ตั้งค่าหน้า', $label, $hide ? '' : urldecode( hri_ea_plain( $old->$field, 200 ) ), $hide ? '' : urldecode( hri_ea_plain( $post->$field, 200 ) ) );
			}
		}
		foreach ( $now['terms'] as $label => $names ) {
			if ( ( $state['terms'][ $label ] ?? '' ) !== $names ) {
				$changes[] = hri_ea_change( 'ตั้งค่าหน้า', $label, $state['terms'][ $label ] ?? '', $names );
			}
		}

		// หน้า Elementor: post_content เป็นแค่สำเนาข้อความ ดูจาก _elementor_data แทน
		$is_elementor = 'builder' === get_post_meta( $id, '_elementor_edit_mode', true );
		if ( ! $is_elementor && $old->post_content !== $post->post_content ) {
			$changes = array_merge( $changes, hri_ea_diff_content( $old->post_content, $post->post_content ) );
		}
		foreach ( array_unique( array_merge( array_keys( $state['meta'] ), array_keys( $now['meta'] ) ) ) as $key ) {
			$changes = array_merge( $changes, self::compare_meta( $id, $key, $state['meta'][ $key ] ?? '', $now['meta'][ $key ] ?? '' ) );
		}
		return $changes ? self::entry( $post, $action, $changes ) : null;
	}

	private static function compare_meta( $id, $key, $old, $new ) {
		// Elementor เขียน "default" ลงหน้าที่ยังไม่เคยตั้ง Template ตอนบันทึกครั้งแรก
		if ( '_wp_page_template' === $key ) {
			$old = 'default' === $old ? '' : $old;
			$new = 'default' === $new ? '' : $new;
		}
		if ( hri_ea_normalize( $old ) === hri_ea_normalize( $new ) ) {
			return array();
		}
		if ( '_elementor_data' === $key ) {
			return hri_ea_diff_elementor( $old, $new );
		}
		if ( '_elementor_page_settings' === $key ) {
			return hri_ea_settings_changes( 'ตั้งค่าหน้า', 'ตั้งค่าหน้าใน Elementor', $old, $new, array() );
		}
		if ( '_thumbnail_id' === $key ) {
			$file = static fn( $v ) => $v ? wp_basename( (string) wp_get_attachment_url( (int) $v ) ) : '';
			return array( hri_ea_change( 'ตั้งค่าหน้า', self::META[ $key ], $file( $old ), $file( $new ) ) );
		}
		if ( isset( self::META[ $key ] ) ) {
			list( $a, $b ) = hri_ea_focus( is_scalar( $old ) ? $old : '', is_scalar( $new ) ? $new : '' );
			return array( hri_ea_change( 'ตั้งค่าหน้า', self::META[ $key ], $a, $b ) );
		}
		$field = function_exists( 'get_field_object' ) ? get_field_object( $key, $id, false ) : null;
		$type  = $field['type'] ?? '';
		$show  = static function ( $v ) use ( $type ) {
			$out = array();
			foreach ( (array) $v as $one ) {
				if ( in_array( $type, array( 'post_object', 'relationship', 'page_link' ), true ) && is_numeric( $one ) ) {
					$one = get_the_title( (int) $one );
				} elseif ( in_array( $type, array( 'image', 'file', 'gallery' ), true ) && is_numeric( $one ) ) {
					$one = wp_basename( (string) wp_get_attachment_url( (int) $one ) );
				} elseif ( 'date_picker' === $type && preg_match( '/^(\d{4})(\d\d)(\d\d)$/', (string) $one, $m ) ) {
					$one = "$m[3]/$m[2]/$m[1]";
				}
				$out[] = is_scalar( $one ) ? (string) $one : '…';
			}
			return implode( ', ', $out );
		};
		list( $a, $b ) = hri_ea_focus( $show( $old ), $show( $new ) );
		return array( hri_ea_change( 'ช่องข้อมูล', $field['label'] ?? $key, $a, $b ) );
	}

	private static function status( $status ) {
		$object = get_post_status_object( $status );
		return $object ? $object->label : $status;
	}

	/**
	 * PHP mail() ของโฮสต์บังคับผู้ส่งบนซองจดหมาย (Return-Path) เป็น tamadai1@tamada.io
	 * ซึ่งโดเมนนั้นไม่มี SPF Gmail จึงตีกลับทุกฉบับ (550-5.7.26 sender is unauthenticated)
	 * ส่งผ่าน SMTP ของเซิร์ฟเวอร์เดียวกันแทน จะใช้ซองเป็น hrideone.com ซึ่งผ่าน SPF
	 * มีผลกับอีเมลทุกฉบับของเว็บ รวมถึงฟอร์ม ยกเว้นที่ปลั๊กอิน SMTP อื่นจัดการหรือใช้โดเมนอื่น
	 */
	public static function fix_envelope_sender( $mailer ) {
		$site = preg_replace( '/^www\./', '', (string) wp_parse_url( home_url(), PHP_URL_HOST ) );
		$from = strtolower( substr( (string) strrchr( $mailer->From, '@' ), 1 ) );
		if ( 'mail' !== $mailer->Mailer || $from !== $site ) {
			return;
		}
		$socket = @fsockopen( 'localhost', 25, $code, $error, 3 ); // phpcs:ignore -- ต่อไม่ได้ก็ใช้ mail() ตามเดิม
		if ( ! $socket ) {
			error_log( "HRI Edit Alert: localhost:25 $code $error" );
			return;
		}
		fclose( $socket );
		$mailer->isSMTP();
		$mailer->Host        = 'localhost';
		$mailer->Port        = 25;
		$mailer->SMTPAuth    = false;
		$mailer->SMTPSecure  = '';
		$mailer->SMTPAutoTLS = false;
		$mailer->Timeout     = 15;
		$mailer->Sender      = $mailer->From;
	}

	/** ผู้ส่งต้องเป็นอีเมลที่เซิร์ฟเวอร์นี้ส่งถึงปลายทางได้จริง ถ้าไม่ตั้งใช้ค่าปกติของ WordPress */
	private static function headers( $settings, $type ) {
		$headers = array( "Content-Type: $type; charset=UTF-8" );
		if ( is_email( $settings['from'] ) ) {
			$headers[] = 'From: HRI Edit Alert <' . $settings['from'] . '>';
		}
		return $headers;
	}

	private static function record( $entries ) {
		global $wpdb;
		$user     = wp_get_current_user();
		$settings = self::settings();
		$send     = $settings['emails'] && ! in_array( $user->ID, array_map( 'intval', $settings['skip'] ), true );
		$name     = $user->display_name ?: $user->user_login;

		$result = '';
		if ( $send ) {
			$subject = sprintf( '[%s] %s %s: %s', wp_specialchars_decode( get_bloginfo( 'name' ), ENT_QUOTES ), $name, $entries[0]['action'], $entries[0]['title'] );
			if ( count( $entries ) > 1 ) {
				$subject .= ' และอีก ' . ( count( $entries ) - 1 ) . ' รายการ';
			}
			$ok     = wp_mail( $settings['emails'], $subject, self::email_html( $user, $entries ), self::headers( $settings, 'text/html' ) );
			$result = $ok ? 'sent' : 'failed';
		}
		foreach ( $entries as $entry ) {
			$wpdb->insert(
				self::table(),
				array(
					'created_at' => current_time( 'mysql' ),
					'user_id'    => $user->ID,
					'user_name'  => $name,
					'post_id'    => $entry['post_id'],
					'post_title' => $entry['title'],
					'post_type'  => $entry['type'],
					'action'     => $entry['action'],
					'changes'    => wp_json_encode( array( 'list' => $entry['changes'], 'more' => $entry['more'] ), JSON_UNESCAPED_UNICODE ),
					'emailed'    => $result,
				)
			);
		}
		$cutoff = wp_date( 'Y-m-d H:i:s', time() - self::KEEP_DAYS * DAY_IN_SECONDS );
		$wpdb->query( $wpdb->prepare( 'DELETE FROM %i WHERE created_at < %s', self::table(), $cutoff ) );
	}

	/* ------------------------------------------------------------------ แสดงผล */

	private static function type_label( $type ) {
		$object = get_post_type_object( $type );
		return $object ? $object->labels->singular_name : $type;
	}

	private static function links( $id ) {
		$post  = get_post( $id );
		$links = array();
		if ( ! $post || 'trash' === $post->post_status ) {
			return $links;
		}
		if ( is_post_type_viewable( $post->post_type ) ) {
			$links['เปิดหน้า'] = get_permalink( $post );
		}
		if ( 'nav_menu_item' === $post->post_type ) {
			$links['เปิดหน้าจัดการเมนู'] = admin_url( 'nav-menus.php' );
		} elseif ( 'builder' === get_post_meta( $id, '_elementor_edit_mode', true ) ) {
			$links['เปิดใน Elementor'] = admin_url( "post.php?post=$id&action=elementor" );
		} else {
			$links['เปิดหน้าแก้ไข'] = admin_url( "post.php?post=$id&action=edit" );
			$revisions = wp_get_post_revisions( $id, array( 'posts_per_page' => 1 ) );
			if ( $revisions ) {
				$links['เทียบ Revisions'] = admin_url( 'revision.php?revision=' . key( $revisions ) );
			}
		}
		return $links;
	}

	private static function changes_html( $changes, $more ) {
		$html = '';
		$last = null;
		foreach ( $changes as $c ) {
			if ( $c['where'] !== $last ) {
				$html .= ( null === $last ? '' : '</ul>' ) . '<p style="margin:12px 0 4px;font-weight:600">' . esc_html( $c['where'] ) . '</p><ul style="margin:0;padding-left:20px;list-style:disc">';
				$last  = $c['where'];
			}
			$html .= '<li style="margin:4px 0">' . esc_html( $c['what'] );
			if ( '' !== $c['before'] ) {
				$html .= '<br><span style="color:#a02622">ก่อน: ' . esc_html( $c['before'] ) . '</span>';
			}
			if ( '' !== $c['after'] ) {
				$html .= '<br><span style="color:#0a6b3d">หลัง: ' . esc_html( $c['after'] ) . '</span>';
			}
			$html .= '</li>';
		}
		$html .= null === $last ? '' : '</ul>';
		if ( $more ) {
			$html .= '<p>และอีก ' . (int) $more . ' จุด</p>';
		}
		return $html;
	}

	private static function email_html( $user, $entries ) {
		$html = '<div style="font-family:sans-serif;font-size:15px;line-height:1.6;color:#1d2327;max-width:640px">'
			. '<p><strong>' . esc_html( $user->display_name ?: $user->user_login ) . '</strong> (' . esc_html( $user->user_login ) . ') แก้เว็บเมื่อ ' . esc_html( wp_date( 'd/m/Y H:i' ) ) . ' น.</p>';
		foreach ( $entries as $e ) {
			$html .= '<div style="border:1px solid #dcdcde;border-radius:8px;padding:14px 18px;margin:0 0 14px">'
				. '<div style="font-size:17px;font-weight:600">' . esc_html( $e['action'] . ': ' . $e['title'] ) . '</div>'
				. '<div style="color:#646970">' . esc_html( self::type_label( $e['type'] ) ) . '</div>'
				. self::changes_html( $e['changes'], $e['more'] ) . '<p style="margin:14px 0 0">';
			foreach ( self::links( $e['post_id'] ) as $label => $url ) {
				$html .= '<a href="' . esc_url( $url ) . '" style="margin-right:16px">' . esc_html( $label ) . '</a>';
			}
			$html .= '</p></div>';
		}
		return $html . '<p><a href="' . esc_url( admin_url( 'admin.php?page=' . self::PAGE ) ) . '">ดูบันทึกทั้งหมดใน wp-admin</a></p></div>';
	}

	public static function menu() {
		add_menu_page( 'บันทึกการแก้ไข', 'บันทึกการแก้ไข', 'manage_options', self::PAGE, array( __CLASS__, 'page' ), 'dashicons-backup', 76 );
	}

	public static function page() {
		global $wpdb;
		$settings = self::settings();
		$user_id  = absint( $_GET['who'] ?? 0 );
		$paged    = max( 1, absint( $_GET['paged'] ?? 1 ) );
		$per      = 30;
		$where    = $user_id ? $wpdb->prepare( 'WHERE user_id = %d', $user_id ) : '';
		$table    = self::table();
		$total    = (int) $wpdb->get_var( "SELECT COUNT(*) FROM $table $where" );
		$rows     = $wpdb->get_results( "SELECT * FROM $table $where ORDER BY id DESC" . $wpdb->prepare( ' LIMIT %d OFFSET %d', $per, ( $paged - 1 ) * $per ) );
		$people   = $wpdb->get_results( "SELECT user_id, MAX(user_name) AS user_name FROM $table GROUP BY user_id" );
		$url      = admin_url( 'admin.php?page=' . self::PAGE );
		$notices  = array(
			'saved'  => array( 'success', 'บันทึกการตั้งค่าแล้ว' ),
			'sent'   => array( 'success', 'ส่งอีเมลทดสอบแล้ว ถ้าไม่เจอให้ดูในโฟลเดอร์สแปม' ),
			'failed' => array( 'error', 'เว็บส่งอีเมลทดสอบไม่สำเร็จ' ),
		);
		$notice   = $notices[ sanitize_key( $_GET['done'] ?? '' ) ] ?? null;
		?>
		<div class="wrap">
			<h1>บันทึกการแก้ไข</h1>
			<?php if ( $notice ) : ?>
				<div class="notice notice-<?php echo esc_attr( $notice[0] ); ?>"><p><?php echo esc_html( $notice[1] ); ?></p></div>
			<?php endif; ?>

			<form method="get" style="margin:12px 0">
				<input type="hidden" name="page" value="<?php echo esc_attr( self::PAGE ); ?>">
				<label>ดูของ
					<select name="who" onchange="this.form.submit()">
						<option value="0">ทุกคน</option>
						<?php foreach ( $people as $p ) : ?>
							<option value="<?php echo (int) $p->user_id; ?>" <?php selected( $user_id, (int) $p->user_id ); ?>><?php echo esc_html( $p->user_name ); ?></option>
						<?php endforeach; ?>
					</select>
				</label>
			</form>

			<table class="widefat striped">
				<thead><tr><th style="width:120px">เวลา</th><th style="width:140px">ใคร</th><th style="width:260px">หน้า</th><th>แก้อะไร</th><th style="width:90px">อีเมล</th></tr></thead>
				<tbody>
				<?php if ( ! $rows ) : ?>
					<tr><td colspan="5">ยังไม่มีการแก้ไข</td></tr>
				<?php endif; ?>
				<?php
				foreach ( $rows as $r ) :
					$data  = json_decode( $r->changes, true );
					$list  = $data['list'] ?? array();
					$count = count( $list ) + ( $data['more'] ?? 0 );
					?>
					<tr>
						<td><?php echo esc_html( mysql2date( 'd/m/Y H:i', $r->created_at ) ); ?></td>
						<td><?php echo esc_html( $r->user_name ); ?></td>
						<td>
							<strong><?php echo esc_html( $r->post_title ); ?></strong><br><?php echo esc_html( self::type_label( $r->post_type ) ); ?><br>
							<?php foreach ( self::links( (int) $r->post_id ) as $label => $link ) : ?>
								<a href="<?php echo esc_url( $link ); ?>" style="margin-right:10px"><?php echo esc_html( $label ); ?></a>
							<?php endforeach; ?>
						</td>
						<td>
							<?php if ( $count ) : ?>
								<details <?php echo $count <= 3 ? 'open' : ''; ?>><summary><?php echo esc_html( $r->action . ' ' . $count . ' จุด' ); ?></summary><?php echo self::changes_html( $list, $data['more'] ?? 0 ); // phpcs:ignore WordPress.Security.EscapeOutput -- escape แล้วข้างใน ?></details>
							<?php else : ?>
								<?php echo esc_html( $r->action ); ?>
							<?php endif; ?>
						</td>
						<td><?php echo esc_html( array( 'sent' => 'ส่งแล้ว', 'failed' => 'ส่งไม่สำเร็จ' )[ $r->emailed ] ?? 'ไม่ส่ง' ); ?></td>
					</tr>
				<?php endforeach; ?>
				</tbody>
			</table>
			<div class="tablenav"><div class="tablenav-pages">
			<?php
			echo wp_kses_post(
				(string) paginate_links(
					array(
						'base'    => add_query_arg( array( 'paged' => '%#%', 'who' => $user_id ), $url ),
						'format'  => '',
						'current' => $paged,
						'total'   => max( 1, (int) ceil( $total / $per ) ),
					)
				)
			);
			?>
			</div></div>

			<h2>ตั้งค่า</h2>
			<form method="post" action="<?php echo esc_url( admin_url( 'admin-post.php' ) ); ?>">
				<input type="hidden" name="action" value="hri_ea_save">
				<?php wp_nonce_field( 'hri_ea_save' ); ?>
				<table class="form-table">
					<tr>
						<th><label for="hri-ea-emails">ส่งอีเมลถึง</label></th>
						<td><textarea id="hri-ea-emails" name="emails" rows="3" class="regular-text"><?php echo esc_textarea( implode( "\n", $settings['emails'] ) ); ?></textarea>
						<p class="description">บรรทัดละ 1 อีเมล ถ้าเว้นว่างจะเก็บบันทึกอย่างเดียว ไม่ส่งอีเมล</p></td>
					</tr>
					<tr>
						<th><label for="hri-ea-from">ส่งจากอีเมล</label></th>
						<td><input type="email" id="hri-ea-from" name="from" class="regular-text" value="<?php echo esc_attr( $settings['from'] ); ?>">
						<p class="description">เว้นว่างเพื่อใช้ค่าปกติของ WordPress</p></td>
					</tr>
					<tr>
						<th>ไม่ต้องส่งเมื่อคนแก้คือ</th>
						<td><fieldset>
							<?php foreach ( get_users( array( 'capability' => 'edit_posts', 'orderby' => 'display_name' ) ) as $u ) : ?>
								<label style="display:block"><input type="checkbox" name="skip[]" value="<?php echo (int) $u->ID; ?>" <?php checked( in_array( $u->ID, array_map( 'intval', $settings['skip'] ), true ) ); ?>> <?php echo esc_html( $u->display_name . ' (' . $u->user_login . ')' ); ?></label>
							<?php endforeach; ?>
						</fieldset><p class="description">การแก้ของคนที่ติ๊กไว้ยังเก็บในบันทึกตามปกติ</p></td>
					</tr>
				</table>
				<?php
				submit_button( 'บันทึกการตั้งค่า', 'primary', 'save', false );
				echo ' ';
				submit_button( 'บันทึกและส่งอีเมลทดสอบ', 'secondary', 'test', false );
				?>
			</form>
		</div>
		<?php
	}

	public static function save_settings() {
		if ( ! current_user_can( 'manage_options' ) ) {
			wp_die( 'ไม่มีสิทธิ์', 403 );
		}
		check_admin_referer( 'hri_ea_save' );
		$emails = preg_split( '/[\s,;]+/', sanitize_textarea_field( wp_unslash( $_POST['emails'] ?? '' ) ) );
		$emails = array_values( array_unique( array_filter( $emails, 'is_email' ) ) );
		$settings = array(
			'emails' => $emails,
			'from'   => sanitize_email( wp_unslash( $_POST['from'] ?? '' ) ),
			'skip'   => array_map( 'absint', (array) ( $_POST['skip'] ?? array() ) ),
		);
		update_option( self::OPTION, $settings );
		$done = 'saved';
		if ( isset( $_POST['test'] ) ) {
			$ok   = $emails && wp_mail( $emails, '[' . wp_specialchars_decode( get_bloginfo( 'name' ), ENT_QUOTES ) . '] ทดสอบแจ้งเตือนการแก้หน้าเว็บ', 'อีเมลนี้ส่งจากปลั๊กอิน HRI Edit Alert เพื่อทดสอบว่าส่งถึงคุณได้', self::headers( $settings, 'text/plain' ) );
			$done = $ok ? 'sent' : 'failed';
		}
		wp_safe_redirect( admin_url( 'admin.php?page=' . self::PAGE . '&done=' . $done ) );
		exit;
	}
}

HRI_Edit_Alert::init();
register_activation_hook( __FILE__, array( 'HRI_Edit_Alert', 'activate' ) );
