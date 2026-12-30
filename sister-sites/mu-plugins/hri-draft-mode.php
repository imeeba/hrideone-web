<?php
/**
 * Plugin Name: HRI Draft Mode
 * Description: ให้ผู้ดูแลที่เข้าสู่ระบบดูและแก้เว็บฉบับร่างแบบบล็อก (ไม่ใช้ Elementor) ที่ที่อยู่เดิมของแต่ละหน้า โดยผู้เข้าชมยังเห็นเว็บจริงเหมือนเดิม ปิดใช้งาน = ลบไฟล์นี้
 * Version:     1.0.0
 *
 * One administrator, for one browser and at most 12 hours, gets the block theme and the hri-blocks plugin in place
 * of the live theme and Elementor. Nothing about the live site is stored differently: the switch happens while the
 * request is read (option_* filters), and in draft mode every write that would reach the live site is turned away.
 *
 * - A draft page with the meta _hri_for shows at the address of the published page it will replace.
 * - A published article or activity with the meta _hri_blocks shows those blocks; editing it saves them there.
 *
 * Going live is a separate step (sister-sites/README.md); this file is removed then.
 *
 * @package hri-sister
 */

defined( 'ABSPATH' ) || exit;

final class HRI_Draft_Mode {

	const COOKIE  = 'hri_draft';
	const HOURS   = 12;
	const THEMES  = array( 'one7ai', 'tenx' );
	const PLUGIN  = 'hri-blocks/hri-blocks.php';
	const OFF     = '~^(elementor|elementor-pro|hello-plus|wp-rocket|speedycache|speedycache-pro)/~';
	const GUARDED = array( 'active_plugins', 'stylesheet', 'template', 'current_theme', 'theme_switched', 'rewrite_rules', 'page_on_front', 'show_on_front', 'sidebars_widgets' );
	const TYPES   = array( 'page', 'post', 'gallery' );

	/** Id of the administrator whose cookie this request carries; 0 in the live site. */
	private static int $user = 0;

	public static function start(): void {
		if ( ! self::theme() ) {
			return;
		}
		add_action( 'admin_bar_menu', array( self::class, 'menu' ), 90 );
		add_action( 'admin_post_hri_draft', array( self::class, 'toggle' ) );
		add_action( 'load-post.php', array( self::class, 'open_draft' ) );
		add_filter( 'wp_insert_post_data', array( self::class, 'stay_draft' ), 98, 2 );
		self::$user = self::read_cookie();
		if ( self::$user ) {
			self::switch_on();
		}
	}

	/** The block theme that is installed on this site. */
	private static function theme(): string {
		foreach ( self::THEMES as $name ) {
			if ( is_file( WP_CONTENT_DIR . "/themes/{$name}/theme.json" ) && is_file( WP_PLUGIN_DIR . '/' . self::PLUGIN ) ) {
				return $name;
			}
		}
		return '';
	}

	private static function sign( string $text ): string {
		return hash_hmac( 'sha256', 'hri-draft|' . $text, AUTH_KEY . AUTH_SALT );
	}

	private static function read_cookie(): int {
		if ( ! defined( 'AUTH_KEY' ) || ! defined( 'AUTH_SALT' ) || strlen( AUTH_KEY . AUTH_SALT ) < 32 ) {
			return 0;
		}
		// The Elementor editor works on the live site only: its own requests are never switched.
		$action = isset( $_REQUEST['action'] ) && is_string( $_REQUEST['action'] ) ? $_REQUEST['action'] : ''; // phpcs:ignore WordPress.Security -- compared only.
		if ( str_starts_with( $action, 'elementor' ) || isset( $_GET['elementor-preview'] ) || ( defined( 'WP_CLI' ) && WP_CLI ) || wp_doing_cron() ) { // phpcs:ignore WordPress.Security.NonceVerification
			return 0;
		}
		$parts = explode( '|', isset( $_COOKIE[ self::COOKIE ] ) && is_string( $_COOKIE[ self::COOKIE ] ) ? $_COOKIE[ self::COOKIE ] : '' ); // phpcs:ignore WordPress.Security.ValidatedSanitizedInput -- checked by its signature.
		if ( 3 !== count( $parts ) || (int) $parts[1] < time() || ! hash_equals( self::sign( $parts[0] . '|' . $parts[1] ), $parts[2] ) ) {
			return 0;
		}
		return preg_grep( '/^wordpress_logged_in_/', array_keys( $_COOKIE ) ) ? (int) $parts[0] : 0;
	}

	private static function set_cookie( int $user ): void {
		$until = $user ? time() + self::HOURS * 3600 : 1;
		$text  = $user . '|' . $until;
		setcookie(
			self::COOKIE,
			$user ? $text . '|' . self::sign( $text ) : '',
			array( 'expires' => $until, 'path' => '/', 'secure' => is_ssl(), 'httponly' => true, 'samesite' => 'Lax' )
		);
	}

	private static function switch_on(): void {
		defined( 'DONOTCACHEPAGE' ) || define( 'DONOTCACHEPAGE', true );
		foreach ( self::GUARDED as $name ) {
			add_filter( "pre_update_option_{$name}", static fn( $new, $old ) => $old, PHP_INT_MAX, 2 );
		}
		add_filter(
			'option_active_plugins',
			static function ( $list ) {
				$list   = array_values( preg_grep( self::OFF, (array) $list, PREG_GREP_INVERT ) );
				$list[] = self::PLUGIN;
				return array_values( array_unique( $list ) );
			}
		);
		foreach ( array( 'template', 'stylesheet' ) as $name ) {
			add_filter( "option_{$name}", static fn() => self::theme() );
		}
		add_action( 'init', array( self::class, 'check_user' ), 0 );
		add_action( 'send_headers', 'nocache_headers' );
		add_filter( 'redirect_canonical', '__return_false' );
		add_filter( 'option_page_on_front', array( self::class, 'front' ) );
		add_filter( 'request', array( self::class, 'request' ) );
		add_filter( 'the_posts', array( self::class, 'show_blocks' ) );
		add_filter( 'wp_insert_post_data', array( self::class, 'keep_live' ), 99, 2 );
		foreach ( self::TYPES as $type ) {
			add_filter( "rest_prepare_{$type}", array( self::class, 'edit_blocks' ), 10, 3 );
		}
		add_action( 'admin_notices', array( self::class, 'notice' ) );
	}

	/** The cookie alone is not enough: the same administrator must be signed in. */
	public static function check_user(): void {
		if ( get_current_user_id() === self::$user && current_user_can( 'manage_options' ) ) {
			return;
		}
		// A REST request without its nonce runs as "nobody" on purpose: it is not a sign-out.
		if ( str_contains( $_SERVER['REQUEST_URI'] ?? '', rest_get_url_prefix() . '/' ) || isset( $_GET['rest_route'] ) || wp_doing_ajax() ) { // phpcs:ignore WordPress.Security
			return;
		}
		self::set_cookie( 0 );
		nocache_headers();
		wp_safe_redirect( $_SERVER['REQUEST_URI'] ?? '/' ); // phpcs:ignore WordPress.Security.ValidatedSanitizedInput
		exit;
	}

	/** The draft that will replace a published page. */
	private static function draft_of( int $page ): int {
		static $map = null;
		if ( null === $map ) {
			global $wpdb;
			$map = array();
			foreach ( $wpdb->get_results( "SELECT m.meta_value AS live, p.ID AS draft FROM {$wpdb->postmeta} m JOIN {$wpdb->posts} p ON p.ID = m.post_id WHERE m.meta_key = '_hri_for' AND p.post_type = 'page' AND p.post_status = 'draft'" ) as $row ) { // phpcs:ignore WordPress.DB
				$map[ (int) $row->live ] = (int) $row->draft;
			}
		}
		return $map[ $page ] ?? 0;
	}

	/** @param mixed $id */
	public static function front( $id ) {
		return is_admin() || wp_is_serving_rest_request() ? $id : ( self::draft_of( (int) $id ) ?: $id );
	}

	/**
	 * The address of a published page shows its draft.
	 *
	 * @param array<string,mixed> $vars
	 * @return array<string,mixed>
	 */
	public static function request( array $vars ): array {
		if ( is_admin() ) {
			return $vars;
		}
		$page  = ! empty( $vars['pagename'] ) ? get_page_by_path( $vars['pagename'] ) : ( ! empty( $vars['page_id'] ) ? get_post( (int) $vars['page_id'] ) : null );
		$draft = $page ? self::draft_of( $page->ID ) : 0;
		return $draft ? array( 'page_id' => $draft ) : $vars;
	}

	/**
	 * @param WP_Post[] $posts
	 * @return WP_Post[]
	 */
	public static function show_blocks( $posts ) {
		if ( ! is_admin() && ! wp_is_serving_rest_request() ) {
			foreach ( (array) $posts as $post ) {
				$blocks = $post instanceof WP_Post ? get_post_meta( $post->ID, '_hri_blocks', true ) : '';
				if ( $blocks ) {
					$post->post_content = $blocks;
				}
			}
		}
		return $posts;
	}

	/**
	 * The editor opens the kept blocks of an article or activity, not its Elementor text.
	 *
	 * @param WP_REST_Response $response
	 * @param WP_Post          $post
	 * @param WP_REST_Request  $request
	 * @return WP_REST_Response
	 */
	public static function edit_blocks( $response, $post, $request ) {
		$blocks = 'edit' === $request['context'] || 'GET' !== $request->get_method() ? get_post_meta( $post->ID, '_hri_blocks', true ) : '';
		if ( $blocks && isset( $response->data['content']['raw'] ) ) {
			$response->data['content']['raw'] = $blocks;
		}
		return $response;
	}

	/**
	 * Saving something published while in draft mode: kept blocks go to their own place, the rest stays as it is.
	 *
	 * @param array<string,mixed> $data    Slashed.
	 * @param array<string,mixed> $postarr
	 * @return array<string,mixed>
	 */
	public static function keep_live( array $data, array $postarr ): array {
		$old = empty( $postarr['ID'] ) ? null : get_post( (int) $postarr['ID'], ARRAY_A );
		if ( ! $old || 'publish' !== $old['post_status'] || ! in_array( $old['post_type'], self::TYPES, true ) ) {
			return $data;
		}
		$blocks = get_post_meta( $old['ID'], '_hri_blocks', true );
		if ( $blocks && $data['post_content'] !== wp_slash( $old['post_content'] ) ) {
			update_post_meta( $old['ID'], '_hri_blocks', $data['post_content'] );
		}
		return array_intersect_key( wp_slash( $old ), $data ) + $data;
	}

	/**
	 * A draft of the block site cannot be published by mistake: the live theme could not show it.
	 *
	 * @param array<string,mixed> $data
	 * @param array<string,mixed> $postarr
	 * @return array<string,mixed>
	 */
	public static function stay_draft( array $data, array $postarr ): array {
		if ( ! empty( $postarr['ID'] ) && in_array( $data['post_status'], array( 'publish', 'future', 'private', 'pending' ), true ) && get_post_meta( (int) $postarr['ID'], '_hri_draft', true ) ) {
			$data['post_status'] = 'draft';
		}
		return $data;
	}

	/** Opening one of the drafts in the editor turns draft mode on: its blocks do not exist without it. */
	public static function open_draft(): void {
		$id = isset( $_GET['post'] ) ? (int) $_GET['post'] : 0; // phpcs:ignore WordPress.Security.NonceVerification -- changes the view of this browser only.
		if ( self::$user || ! $id || 'draft' !== get_post_status( $id ) || ! get_post_meta( $id, '_hri_draft', true ) || ! current_user_can( 'manage_options' ) || 'edit' !== ( $_GET['action'] ?? '' ) ) { // phpcs:ignore WordPress.Security.NonceVerification
			return;
		}
		self::set_cookie( get_current_user_id() );
		wp_safe_redirect( admin_url( "post.php?post={$id}&action=edit" ) );
		exit;
	}

	public static function toggle(): void {
		check_admin_referer( 'hri_draft' );
		if ( ! current_user_can( 'manage_options' ) ) {
			wp_die( esc_html( 'เฉพาะผู้ดูแลเว็บ' ), 403 );
		}
		self::set_cookie( self::$user ? 0 : get_current_user_id() );
		nocache_headers();
		$back = wp_get_referer();
		wp_safe_redirect( $back && ! str_contains( $back, 'post.php' ) ? $back : home_url( '/' ) );
		exit;
	}

	public static function menu( WP_Admin_Bar $bar ): void {
		if ( current_user_can( 'manage_options' ) ) {
			$bar->add_node(
				array(
					'id'    => 'hri-draft',
					'title' => self::$user ? '● กำลังดูฉบับร่างแบบบล็อก · กลับไปเว็บจริง' : 'ดูฉบับร่างแบบบล็อก',
					'href'  => wp_nonce_url( admin_url( 'admin-post.php?action=hri_draft' ), 'hri_draft' ),
				)
			);
		}
	}

	public static function notice(): void {
		echo '<div class="notice notice-info"><p>คุณอยู่ในโหมดฉบับร่างแบบบล็อก ผู้เข้าชมยังเห็นเว็บจริงเหมือนเดิม การเปิดปิดปลั๊กอินหรือเปลี่ยนธีมในโหมดนี้จะไม่มีผล กดปุ่ม "กลับไปเว็บจริง" ที่แถบด้านบนเพื่อออก</p></div>';
	}
}

HRI_Draft_Mode::start();
