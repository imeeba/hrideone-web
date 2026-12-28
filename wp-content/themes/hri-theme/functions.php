<?php
/**
 * HRI DeOne theme bootstrap.
 *
 * Presentation only. Features (blocks, runs, search, forms, SEO) live in the hri-core plugin.
 *
 * @package hri-theme
 */

defined( 'ABSPATH' ) || exit;

define( 'HRI_THEME_VERSION', wp_get_theme()->get( 'Version' ) );

add_action(
	'after_setup_theme',
	static function () {
		add_theme_support( 'editor-styles' );
		add_editor_style( 'assets/css/base.css' );
		remove_theme_support( 'core-block-patterns' );
	}
);

/**
 * Front-end stylesheet: the committed base.min.css (`node scripts/minify-css.mjs`), or the readable
 * file with SCRIPT_DEBUG. The path is registered so WordPress can inline it when it is small
 * (see hri_inline_css_limit in hri-core).
 */
add_action(
	'wp_enqueue_scripts',
	static function () {
		$file = 'assets/css/base.min.css';
		if ( ( defined( 'SCRIPT_DEBUG' ) && SCRIPT_DEBUG ) || ! file_exists( get_theme_file_path( $file ) ) ) {
			$file = 'assets/css/base.css';
		}
		wp_enqueue_style( 'hri-base', get_theme_file_uri( $file ), array(), HRI_THEME_VERSION );
		wp_style_add_data( 'hri-base', 'path', get_theme_file_path( $file ) );

		wp_enqueue_script( 'hri-header', get_theme_file_uri( 'assets/js/header.js' ), array(), HRI_THEME_VERSION, array( 'in_footer' => true, 'strategy' => 'defer' ) );
	}
);

/**
 * Preload the fonts that paint the first screen: Thai text and headings, and Fraunces for the large
 * English titles of course pages.
 */
add_action(
	'wp_head',
	static function () {
		$files = array( 'ibm-plex-sans-thai/plex-thai-300', 'ibm-plex-sans-thai/plex-thai-600' );
		if ( is_page_template( 'page-course' ) ) {
			$files = array( 'fraunces/fraunces-latin', 'ibm-plex-sans-thai/plex-thai-500' );
		}
		foreach ( $files as $file ) {
			printf(
				'<link rel="preload" href="%s" as="font" type="font/woff2" crossorigin>' . "\n",
				esc_url( get_theme_file_uri( "assets/fonts/{$file}.woff2" ) )
			);
		}
	},
	1
);

/**
 * Block styles: the choices an editor sees in the "Styles" panel. The CSS is in base.css.
 */
add_action(
	'init',
	static function () {
		$styles = array(
			'core/group'     => array(
				'paper'   => __( 'ส่วน: พื้นครีม', 'hri-theme' ),
				'white'   => __( 'ส่วน: พื้นขาว', 'hri-theme' ),
				'ink'     => __( 'ส่วน: พื้นเข้ม', 'hri-theme' ),
				'deep'    => __( 'ส่วน: พื้นเข้มไล่เฉด', 'hri-theme' ),
				'glow'    => __( 'ส่วน: พื้นเข้มมีแสงส้ม', 'hri-theme' ),
				'closing' => __( 'ส่วน: ปิดท้ายชวนสมัคร', 'hri-theme' ),
				'card'    => __( 'การ์ด', 'hri-theme' ),
				'stats'   => __( 'แถบตัวเลข', 'hri-theme' ),
				'contact' => __( 'กล่องฟอร์มติดต่อ', 'hri-theme' ),
			),
			'core/cover'     => array(
				'course-hero' => __( 'ภาพเปิดหน้าหลักสูตร', 'hri-theme' ),
				'flip-front'  => __( 'หน้าการ์ดพลิก', 'hri-theme' ),
			),
			'core/columns'   => array(
				'split'     => __( 'สองคอลัมน์ ห่างกว้าง', 'hri-theme' ),
				'split-end' => __( 'หัวข้อซ้าย คำอธิบายขวา', 'hri-theme' ),
			),
			'core/paragraph' => array(
				'eyebrow'     => __( 'ป้ายเหนือหัวข้อ', 'hri-theme' ),
				'pill'        => __( 'ป้ายวงรี', 'hri-theme' ),
				'stat'        => __( 'ตัวเลขใหญ่', 'hri-theme' ),
				'hero-lead'   => __( 'คำโปรยใต้ชื่อหลักสูตร', 'hri-theme' ),
				'highlight'   => __( 'ข้อความเน้น', 'hri-theme' ),
				'hint'        => __( 'คำแนะนำเล็ก', 'hri-theme' ),
				'panel-title' => __( 'หัวเรื่องรองในแท็บ', 'hri-theme' ),
				'day-link'    => __( 'ลิงก์ไปยังวันเรียน', 'hri-theme' ),
			),
			'core/heading'   => array(
				'display' => __( 'ชื่อหลักสูตรใหญ่', 'hri-theme' ),
				'serif'   => __( 'หัวข้ออังกฤษ Fraunces', 'hri-theme' ),
				'quote'   => __( 'คำคมตัวใหญ่', 'hri-theme' ),
			),
			'core/button'    => array(
				'coral' => __( 'ส้ม (สมัคร)', 'hri-theme' ),
				'line'  => __( 'LINE', 'hri-theme' ),
			),
		);
		foreach ( $styles as $block => $list ) {
			foreach ( $list as $name => $label ) {
				register_block_style( $block, array( 'name' => $name, 'label' => $label ) );
			}
		}

		register_block_pattern_category( 'hri', array( 'label' => __( 'HRI DeOne: ส่วนของหน้า', 'hri-theme' ) ) );
		register_block_pattern_category( 'hri-page', array( 'label' => __( 'HRI DeOne: หน้าตั้งต้น', 'hri-theme' ) ) );
	}
);

/**
 * Navigation blocks without a menu name get an empty or numbered aria-label from core.
 */
add_filter(
	'render_block_core/navigation',
	static function ( $content ) {
		$tags = new WP_HTML_Tag_Processor( $content );
		if ( $tags->next_tag( 'nav' ) ) {
			$tags->set_attribute( 'aria-label', __( 'เมนูหลัก', 'hri-theme' ) );
		}
		return $tags->get_updated_html();
	}
);

/**
 * The opening photo of a course page fills a tall screen on phones, so it is drawn far wider than the
 * screen: ask for a file of that size, or it looks blurred.
 */
add_filter(
	'render_block_core/cover',
	static function ( string $content, array $block ): string {
		if ( ! str_contains( (string) ( $block['attrs']['className'] ?? '' ), 'is-style-course-hero' ) ) {
			return $content;
		}
		$tags = new WP_HTML_Tag_Processor( $content );
		if ( $tags->next_tag( array( 'class_name' => 'wp-block-cover__image-background' ) ) ) {
			$tags->set_attribute( 'sizes', '(max-width: 767px) 400vw, 100vw' );
		}
		return $tags->get_updated_html();
	},
	10,
	2
);

/**
 * Browser icon from the logo mark until a Site Icon is set (Settings → General).
 */
add_action(
	'wp_head',
	static function () {
		if ( ! has_site_icon() ) {
			printf( '<link rel="icon" href="%s" type="image/svg+xml">' . "\n", esc_url( get_theme_file_uri( 'assets/images/logo/mark.svg' ) ) );
		}
	},
	2
);

/**
 * A card photo slot with no photo still takes up its box, so the cards in a row stay the same height.
 */
add_filter(
	'render_block_core/post-featured-image',
	static function ( string $content, array $block ): string {
		if ( '' !== trim( $content ) || ! str_contains( (string) ( $block['attrs']['className'] ?? '' ), 'hri-post__media' ) ) {
			return $content;
		}
		return '<figure class="wp-block-post-featured-image hri-post__media hri-media-fallback" aria-hidden="true"></figure>';
	},
	10,
	2
);

/**
 * Pages carried over from the live design (template "page-v2") have one stylesheet each, named after the
 * page's address: /in-house/business-development/ → assets/css/pages/in-house__business-development.css.
 * v2.css holds what all of them share; site.js runs their small behaviours (reveal on scroll, counters, slider).
 */
function hri_theme_v2_name( int $post_id = 0 ): string {
	if ( ! $post_id ) {
		if ( ! is_page() ) {
			return '';
		}
		$post_id = (int) get_queried_object_id();
	}
	if ( 'page-v2' !== get_page_template_slug( $post_id ) ) {
		return '';
	}
	return str_replace( '/', '__', trim( (string) get_page_uri( $post_id ), '/' ) );
}

add_action(
	'wp_enqueue_scripts',
	static function () {
		$name = hri_theme_v2_name();
		if ( '' === $name ) {
			return;
		}
		$shared = ( defined( 'SCRIPT_DEBUG' ) && SCRIPT_DEBUG ) || ! file_exists( get_theme_file_path( 'assets/css/v2.min.css' ) ) ? 'assets/css/v2.css' : 'assets/css/v2.min.css';
		// A page's own CSS, or the one its group shares (first part of the name).
		$own = "assets/css/pages/{$name}.css";
		if ( ! file_exists( get_theme_file_path( $own ) ) ) {
			$own = 'assets/css/pages/' . strtok( $name, '_' ) . '.css';
		}
		foreach ( array( 'hri-v2' => $shared, 'hri-v2-page' => $own ) as $handle => $file ) {
			$path = get_theme_file_path( $file );
			if ( file_exists( $path ) ) {
				wp_enqueue_style( $handle, get_theme_file_uri( $file ), array( 'hri-base' ), HRI_THEME_VERSION . '-' . filemtime( $path ) );
			}
		}
		wp_enqueue_script( 'hri-site', get_theme_file_uri( 'assets/js/site.js' ), array(), HRI_THEME_VERSION, array( 'in_footer' => true, 'strategy' => 'defer' ) );
		// The page's own behaviour (tabs, steps, counters written for that page), when it has any.
		$own_js = "assets/js/pages/{$name}.js";
		if ( file_exists( get_theme_file_path( $own_js ) ) ) {
			wp_enqueue_script( 'hri-site-page', get_theme_file_uri( $own_js ), array( 'hri-site' ), HRI_THEME_VERSION . '-' . filemtime( get_theme_file_path( $own_js ) ), array( 'in_footer' => true, 'strategy' => 'defer' ) );
		}
	},
	20
);

/**
 * Article, search, archive and 404 pages share one small stylesheet (assets/css/article.css).
 */
add_action(
	'wp_enqueue_scripts',
	static function () {
		if ( ! is_singular( 'post' ) && ! is_search() && ! is_archive() && ! is_404() ) {
			return;
		}
		$file = ( defined( 'SCRIPT_DEBUG' ) && SCRIPT_DEBUG ) || ! file_exists( get_theme_file_path( 'assets/css/article.min.css' ) ) ? 'assets/css/article.css' : 'assets/css/article.min.css';
		wp_enqueue_style( 'hri-article', get_theme_file_uri( $file ), array( 'hri-base' ), HRI_THEME_VERSION . '-' . filemtime( get_theme_file_path( $file ) ) );
	},
	20
);

/**
 * Marks the document as scripted before the first paint, so content that fades in on scroll is only
 * hidden when the script that reveals it can run.
 */
add_action(
	'wp_head',
	static function () {
		if ( '' !== hri_theme_v2_name() ) {
			echo "<script>document.documentElement.classList.add('js')</script>\n";
		}
	},
	0
);

/**
 * The editor shows a page-v2 page with the same two stylesheets as the site. There the content sits in
 * `.is-root-container` instead of `main.hri-v2`, and it is never marked as scripted, so nothing is hidden
 * waiting for a scroll.
 */
add_filter(
	'block_editor_settings_all',
	static function ( array $settings, $context ) {
		$name = ! empty( $context->post ) ? hri_theme_v2_name( (int) $context->post->ID ) : '';
		if ( '' === $name ) {
			return $settings;
		}
		$own = "assets/css/pages/{$name}.css";
		if ( ! file_exists( get_theme_file_path( $own ) ) ) {
			$own = 'assets/css/pages/' . strtok( $name, '_' ) . '.css';
		}
		foreach ( array( 'assets/css/v2.css', $own ) as $file ) {
			$path = get_theme_file_path( $file );
			if ( ! file_exists( $path ) ) {
				continue;
			}
			$css = (string) file_get_contents( $path ); // phpcs:ignore WordPress.WP.AlternativeFunctions.file_get_contents_file_get_contents -- local theme file.
			$css = str_replace( '.hri-v2', '.is-root-container', $css );
			$css = str_replace( '../../images/', get_theme_file_uri( 'assets/images/' ), $css );
			$settings['styles'][] = array( 'css' => $css );
		}
		// In the editor nothing waits for a scroll or a click: show what the page script would reveal.
		$settings['styles'][] = array(
			'css' => '.is-root-container .rv,.is-root-container .viz,.is-root-container .crv{opacity:1!important;transform:none!important}'
				. '.is-root-container #crsm{position:static!important;display:block!important;background:none!important;padding:24px 0!important}'
				. '.is-root-container #crsm .bx{margin:0 auto;box-shadow:0 0 0 1px rgba(11,36,39,.15)!important}'
				. '.is-root-container #crsf{position:static!important;opacity:1!important;transform:none!important;margin:16px auto}'
				. '.is-root-container .fchips{display:flex!important;flex-wrap:wrap;gap:8px;padding:12px;border:1px dashed rgba(11,36,39,.3)}'
				. '.is-root-container .clp{max-height:none!important;-webkit-mask:none!important;mask:none!important}',
		);
		return $settings;
	},
	10,
	2
);


/**
 * Pages built from plain blocks ("clean" templates): one stylesheet and one script per template, shared by
 * all its pages. A template whose pages differ in their middle sections keeps those sections' rules in
 * assets/css/<name>/<component>.css; a page is sent only the components it holds (see hri_clean_styles()).
 * The editor gets the same styles, with nothing waiting for a scroll or a click.
 * Template slug => array( file name in assets/css and assets/js, class of <main> ).
 *
 * @return array<string,array{0:string,1:string}>
 */
function hri_clean_templates(): array {
	return array(
		'page-course-inhouse' => array( 'course-inhouse', 'crs' ),
		'page-strategy'       => array( 'strategy', 'ts' ),
		'page-grand'          => array( 'strategy', 'ts' ),
		'page-light'          => array( 'light', 'lt' ),
	);
}

/**
 * The kind of an article shown as a small sign (class "lt-badge") says nothing when the article was only left in
 * the site's default category, so it is not printed then.
 */
add_filter(
	'render_block_core/post-terms',
	static function ( $html, $block ) {
		if ( ! str_contains( (string) ( $block['attrs']['className'] ?? '' ), 'lt-badge' ) ) {
			return $html;
		}
		$terms = get_the_terms( get_the_ID(), 'category' );
		if ( is_array( $terms ) && 1 === count( $terms ) && (int) get_option( 'default_category' ) === (int) $terms[0]->term_id ) {
			return '';
		}
		return $html;
	},
	10,
	2
);

/**
 * The stylesheets of a clean template for one page: the shared file, then every component whose class
 * (<root>-<component>) the page's content names. Theme-relative paths; `.min.css` when it is there.
 *
 * @param string      $slug    Template slug.
 * @param string|null $content Page content; null = every component (the editor).
 * @return string[]
 */
function hri_clean_styles( string $slug, ?string $content ): array {
	list( $name, $root ) = hri_clean_templates()[ $slug ];
	$files               = array( "assets/css/{$name}.css" );
	foreach ( (array) glob( get_theme_file_path( "assets/css/{$name}/*.css" ) ) as $path ) {
		$component = basename( (string) $path, '.css' );
		if ( str_ends_with( $component, '.min' ) ) {
			continue;
		}
		if ( null === $content || str_contains( $content, "{$root}-{$component}" ) ) {
			$files[] = "assets/css/{$name}/{$component}.css";
		}
	}
	if ( null === $content || ( defined( 'SCRIPT_DEBUG' ) && SCRIPT_DEBUG ) ) {
		return $files;
	}
	return array_map(
		static function ( string $file ): string {
			$min = (string) preg_replace( '/\.css$/', '.min.css', $file );
			return file_exists( get_theme_file_path( $min ) ) ? $min : $file;
		},
		$files
	);
}

/**
 * The clean template of the page being shown, or an empty string.
 */
function hri_clean_template(): string {
	foreach ( array_keys( hri_clean_templates() ) as $slug ) {
		if ( is_page_template( $slug ) ) {
			return $slug;
		}
	}
	return '';
}

add_action(
	'wp_enqueue_scripts',
	static function () {
		$slug = hri_clean_template();
		if ( '' === $slug ) {
			return;
		}
		$name = hri_clean_templates()[ $slug ][0];
		$js   = get_theme_file_path( "assets/js/{$name}.js" );
		$last  = 'hri-base';
		$parts = array();
		foreach ( hri_clean_styles( $slug, (string) get_post_field( 'post_content', get_queried_object_id() ) ) as $index => $file ) {
			$handle = 'hri-' . $name . ( $index ? '-' . basename( basename( $file, '.css' ), '.min' ) : '' );
			wp_enqueue_style( $handle, get_theme_file_uri( $file ), array( $last ), HRI_THEME_VERSION . '-' . filemtime( get_theme_file_path( $file ) ) );
			wp_style_add_data( $handle, 'path', get_theme_file_path( $file ) );
			$last = $handle;
			// A component with a script of its own (assets/js/<template>/<component>.js) brings it along.
			$part = get_theme_file_path( "assets/js/{$name}/" . basename( basename( $file, '.css' ), '.min' ) . '.js' );
			if ( $index && file_exists( $part ) ) {
				$parts[] = $part;
			}
		}
		wp_enqueue_script( 'hri-' . $name, get_theme_file_uri( "assets/js/{$name}.js" ), array(), HRI_THEME_VERSION . '-' . filemtime( $js ), array( 'in_footer' => true, 'strategy' => 'defer' ) );
		foreach ( $parts as $part ) {
			wp_enqueue_script( 'hri-' . $name . '-' . basename( $part, '.js' ), get_theme_file_uri( "assets/js/{$name}/" . basename( $part ) ), array( 'hri-' . $name ), HRI_THEME_VERSION . '-' . filemtime( $part ), array( 'in_footer' => true, 'strategy' => 'defer' ) );
		}
	},
	20
);

/**
 * These pages show the words exactly as they were typed: WordPress would otherwise swap straight quotes
 * for curly ones, which are wider and move the line breaks of the live design.
 */
add_action(
	'template_redirect',
	static function () {
		if ( '' !== hri_clean_template() ) {
			add_filter( 'run_wptexturize', '__return_false' );
			wptexturize( ' ', true ); // Reads the switch again: it is remembered from the first call.
		}
	}
);

add_filter(
	'block_editor_settings_all',
	static function ( array $settings, $context ) {
		$slug = empty( $context->post ) ? '' : (string) get_page_template_slug( (int) $context->post->ID );
		if ( ! isset( hri_clean_templates()[ $slug ] ) ) {
			return $settings;
		}
		list( $name, $root ) = hri_clean_templates()[ $slug ];
		$css                 = '';
		foreach ( hri_clean_styles( $slug, null ) as $file ) {
			$css .= (string) file_get_contents( get_theme_file_path( $file ) ); // phpcs:ignore WordPress.WP.AlternativeFunctions.file_get_contents_file_get_contents -- local theme file.
		}
		$css                 = (string) preg_replace( '/\\.' . $root . '(?![\\w-])/', '.is-root-container', $css );
		$settings['styles'][] = array( 'css' => $css );
		if ( 'crs' === $root ) {
			$settings['styles'][] = array( 'css' => '.is-root-container .crs-clip{max-height:none!important;-webkit-mask:none!important;mask:none!important}.is-root-container .crs-viz *,.is-root-container .crs-curve *{opacity:1!important;stroke-dashoffset:0!important}' );
		}
		return $settings;
	},
	10,
	2
);

/**
 * A button with the style "arrow" ends with a drawn arrow. The arrow is added when the page is shown,
 * so the editor only ever holds the button's words.
 */
add_action(
	'init',
	static function () {
		register_block_style(
			'core/button',
			array(
				'name'  => 'arrow',
				'label' => __( 'มีลูกศร', 'hri-theme' ),
			)
		);
	}
);

add_filter(
	'render_block_core/button',
	static function ( string $html, array $block ): string {
		if ( ! str_contains( (string) ( $block['attrs']['className'] ?? '' ), 'is-style-arrow' ) ) {
			return $html;
		}
		$arrow = ' <span aria-hidden="true"><svg class="crs-icon" viewBox="0 0 24 24"><path d="M5 12h14"></path><path d="m12 5 7 7-7 7"></path></svg></span>';
		return (string) preg_replace( '#(</(?:a|button)>)(?!.*</(?:a|button)>)#s', $arrow . '$1', $html, 1 );
	},
	10,
	2
);

const HRI_SPARK = '<svg class="ts-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M11.017 2.814a1 1 0 0 1 1.966 0l1.051 5.558a2 2 0 0 0 1.594 1.594l5.558 1.051a1 1 0 0 1 0 1.966l-5.558 1.051a2 2 0 0 0-1.594 1.594l-1.051 5.558a1 1 0 0 1-1.966 0l-1.051-5.558a2 2 0 0 0-1.594-1.594l-5.558-1.051a1 1 0 0 1 0-1.966l5.558-1.051a2 2 0 0 0 1.594-1.594z"></path></svg>';

/**
 * Strategy pages: every stop of the Technology line opens with a round mark, its number or, at the goal, a spark.
 */
add_filter(
	'render_block_hri/step',
	static function ( string $html, array $block ): string {
		$class = (string) ( $block['attrs']['className'] ?? '' );
		if ( ! str_contains( $class, 'ts-flow__node' ) ) {
			return $html;
		}
		$mark = '<span class="ts-flow__mark" aria-hidden="true">' . ( str_contains( $class, 'is-goal' ) ? HRI_SPARK : '' ) . '</span>';
		return (string) preg_replace( '#^(\s*<div[^>]*>)#', '$1' . $mark, $html, 1 );
	},
	10,
	2
);

/**
 * Strategy pages: every line of the problems list ends with an arrow, and a button that jumps down the page
 * carries an arrow down. Drawn here, so the editor only ever holds the words.
 */
add_filter(
	'render_block_core/list',
	static function ( string $html, array $block ): string {
		if ( ! str_contains( (string) ( $block['attrs']['className'] ?? '' ), 'ts-problems__list' ) ) {
			return $html;
		}
		return str_replace( '</li>', '<svg class="ts-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14"></path><path d="m12 5 7 7-7 7"></path></svg></li>', $html );
	},
	10,
	2
);
add_filter(
	'render_block_core/button',
	static function ( string $html, array $block ): string {
		$attrs = $block['attrs'];
		if ( ! str_contains( (string) ( $attrs['className'] ?? '' ), 'is-style-outline' ) || ! str_contains( $html, 'href="#' ) || ! is_page_template( 'page-strategy' ) ) {
			return $html;
		}
		return (string) preg_replace( '#</a>#', '<svg class="ts-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14"></path><path d="m19 12-7 7-7-7"></path></svg></a>', $html, 1 );
	},
	10,
	2
);

/**
 * Strategy pages: a few lines of text carry a small drawn mark (the arrow after "SCROLL", the spark before a
 * figure's closing note, the arrows between the words of a figure's label). Drawn here, so the editor only ever holds the words.
 */
add_filter(
	'render_block_core/paragraph',
	static function ( string $html, array $block ): string {
		$class = (string) ( $block['attrs']['className'] ?? '' );
		if ( str_contains( $class, 'ts-pillar__more' ) || str_contains( $class, 'ts-program__more' ) ) {
			return (string) preg_replace( '#</p>\s*$#', '<svg class="ts-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14"></path><path d="m12 5 7 7-7 7"></path></svg></p>', $html, 1 );
		}
		if ( str_contains( $class, 'ts-hero__cue' ) ) {
			return (string) preg_replace( '#</p>\s*$#', '<svg class="ts-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14"></path><path d="m19 12-7 7-7-7"></path></svg></p>', $html, 1 );
		}
		if ( str_contains( $class, 'ts-kicker--arrows' ) ) {
			return str_replace( ' → ', '<svg class="ts-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14"></path><path d="m12 5 7 7-7 7"></path></svg> ', $html );
		}
		if ( str_contains( $class, 'ts-chapter__note' ) ) {
			return (string) preg_replace( '#^(\s*<p[^>]*>)#', '$1' . HRI_SPARK, $html, 1 );
		}
		if ( str_contains( $class, 'ts-figure__note' ) ) {
			return (string) preg_replace( '#^(\s*<p[^>]*>)#', '$1<svg class="ts-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M11.017 2.814a1 1 0 0 1 1.966 0l1.051 5.558a2 2 0 0 0 1.594 1.594l5.558 1.051a1 1 0 0 1 0 1.966l-5.558 1.051a2 2 0 0 0-1.594 1.594l-1.051 5.558a1 1 0 0 1-1.966 0l-1.051-5.558a2 2 0 0 0-1.594-1.594l-5.558-1.051a1 1 0 0 1 0-1.966l5.558-1.051a2 2 0 0 0 1.594-1.594z"></path></svg>', $html, 1 );
		}
		return $html;
	},
	10,
	2
);

/**
 * A question row of a course page ends with a round mark: arrow down when closed, up when open.
 * Drawn here, so the editor keeps the plain Details block.
 */
add_filter(
	'render_block_core/details',
	static function ( string $html ): string {
		if ( ! is_page_template( 'page-course-inhouse' ) ) {
			return $html;
		}
		$mark = '<span class="crs-faq__icon" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="m6 9 6 6 6-6"></path></svg><svg viewBox="0 0 24 24"><path d="m18 15-6-6-6 6"></path></svg></span>';
		return (string) preg_replace( '#</summary>#', $mark . '</summary>', $html, 1 );
	}
);
