<?php
/**
 * Theme bootstrap, the same file in both themes (edit sister-sites/shared/functions.php, then run build.sh).
 *
 * Presentation only: blocks, forms and import live in the hri-blocks plugin.
 * assets/css/base.css + dark.js are shared, assets/css/<theme>.css + <theme>.js belong to the site,
 * assets/css/parts/<name>.css is sent only to a page that shows a block with the class "<prefix>-<name>".
 *
 * @package hri-sister
 */

defined( 'ABSPATH' ) || exit;

/**
 * The committed .min file, or the readable one with SCRIPT_DEBUG.
 */
function dk_asset( string $file ): string {
	$small = (string) preg_replace( '/\.(css|js)$/', '.min.$1', $file );
	return ( defined( 'SCRIPT_DEBUG' ) && SCRIPT_DEBUG ) || ! file_exists( get_theme_file_path( $small ) ) ? $file : $small;
}

add_action(
	'after_setup_theme',
	static function () {
		$name = get_stylesheet();
		add_theme_support( 'editor-styles' );
		add_editor_style( array_merge( array( 'assets/css/base.css', "assets/css/{$name}.css" ), array_map( static fn( $f ) => 'assets/css/parts/' . basename( $f ), preg_grep( '/\.min\.css$/', (array) glob( get_theme_file_path( 'assets/css/parts/*.css' ) ), PREG_GREP_INVERT ) ), array( 'assets/css/editor.css' ) ) );
		remove_theme_support( 'core-block-patterns' );
	}
);

add_action(
	'wp_enqueue_scripts',
	static function () {
		$name = get_stylesheet();
		$ver  = wp_get_theme()->get( 'Version' );
		foreach ( array( 'dk-base' => 'assets/css/base.css', 'dk-site' => "assets/css/{$name}.css" ) as $handle => $file ) {
			$file = dk_asset( $file );
			wp_enqueue_style( $handle, get_theme_file_uri( $file ), 'dk-site' === $handle ? array( 'dk-base' ) : array(), $ver );
			wp_style_add_data( $handle, 'path', get_theme_file_path( $file ) ); // Small enough: WordPress prints it in the page.
		}
		wp_enqueue_script( 'dk-shared', get_theme_file_uri( dk_asset( 'assets/js/dark.js' ) ), array(), $ver, array( 'strategy' => 'defer' ) );
		wp_enqueue_script( 'dk-site', get_theme_file_uri( dk_asset( "assets/js/{$name}.js" ) ), array( 'dk-shared' ), $ver, array( 'strategy' => 'defer' ) );
	}
);

/**
 * Component sheets: a block with the class "<name>-<component>" brings assets/css/parts/<component>.css along.
 */
add_filter(
	'render_block',
	static function ( string $content, array $block ): string {
		static $sent = array();
		if ( ! preg_match_all( '/\b(?:o7|tx)-([a-z]+)(?=\s|$)/', (string) ( $block['attrs']['className'] ?? '' ), $found ) ) {
			return $content;
		}
		foreach ( $found[1] as $part ) {
			$file = "assets/css/parts/{$part}.css";
			if ( isset( $sent[ $part ] ) || ! file_exists( get_theme_file_path( $file ) ) ) {
				continue;
			}
			$sent[ $part ] = true;
			$file          = dk_asset( $file );
			wp_enqueue_style( "dk-{$part}", get_theme_file_uri( $file ), array( 'dk-site' ), wp_get_theme()->get( 'Version' ) );
			wp_style_add_data( "dk-{$part}", 'path', get_theme_file_path( $file ) );
		}
		return $content;
	},
	10,
	2
);
/**
 * The cookie banner (plugin CookieAdmin) in the colours of the site and in Thai.
 */
add_action(
	'wp_enqueue_scripts',
	static function () {
		if ( ! wp_script_is( 'cookieadmin_js', 'enqueued' ) ) {
			return;
		}
		$ver = wp_get_theme()->get( 'Version' );
		$css = dk_asset( 'assets/css/cookie.css' );
		wp_enqueue_style( 'dk-cookie', get_theme_file_uri( $css ), array( 'dk-site' ), $ver );
		wp_style_add_data( 'dk-cookie', 'path', get_theme_file_path( $css ) );
		wp_enqueue_script( 'dk-cookie', get_theme_file_uri( dk_asset( 'assets/js/cookie.js' ) ), array(), $ver, array( 'strategy' => 'defer', 'in_footer' => true ) );
	},
	100
);
add_filter( 'styles_inline_size_limit', static fn() => 90000 );

/**
 * Fonts of the first screen.
 */
add_action(
	'wp_head',
	static function () {
		foreach ( (array) glob( get_theme_file_path( 'assets/fonts/preload-*.woff2' ) ) as $file ) {
			printf( '<link rel="preload" href="%s" as="font" type="font/woff2" crossorigin>' . "\n", esc_url( get_theme_file_uri( 'assets/fonts/' . basename( $file ) ) ) );
		}
	},
	1
);

// Straight quotes stay straight, as on the site this design comes from: curly ones move line breaks.
add_filter( 'run_wptexturize', '__return_false' );
// The emoji script and its styles are not used.
remove_action( 'wp_head', 'print_emoji_detection_script', 7 );
remove_action( 'wp_print_styles', 'print_emoji_styles' );

// WordPress gives its "load this first" mark to the first big picture of the page, which is the logo: the photo of
// the opening should get it.
add_filter( 'pre_wp_get_loading_optimization_attributes', static fn( $value, $tag, $attr ) => 'img' === $tag && str_contains( (string) ( $attr['src'] ?? '' ), '-logo' ) ? array( 'decoding' => 'async' ) : $value, 10, 3 );
