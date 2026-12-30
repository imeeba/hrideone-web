<?php
/**
 * Small finishing touches the server adds when a page is shown, so the editor only holds words.
 *
 * @package hri-blocks
 */

defined( 'ABSPATH' ) || exit;

/**
 * Thai has no spaces between words, so a browser may break a heading inside a phrase. In a heading (or name)
 * with the class "dk-phrases" the text between two spaces stays on one line; a space that must not
 * separate phrases is a non-breaking one.
 */
function hri_blocks_phrases( string $content, array $block ): string {
	if ( ! str_contains( (string) ( $block['attrs']['className'] ?? '' ), 'dk-phrases' ) ) {
		return $content;
	}
	return (string) preg_replace_callback(
		'#^(\s*<(h[1-6]|p)\b[^>]*>)(.*)(</\2>\s*)$#s',
		static function ( array $m ): string {
			if ( str_contains( $m[3], '<' ) ) {
				return $m[0]; // Text with links or emphasis is left as it is.
			}
			$words = preg_split( '/ +/', trim( $m[3] ) );
			return $m[1] . implode( ' ', array_map( static fn( $w ) => '<span class="dk-phrase">' . $w . '</span>', $words ) ) . $m[4];
		},
		$content
	);
}
add_filter( 'render_block_core/heading', 'hri_blocks_phrases', 10, 2 );

/**
 * The menu entry of the page being shown.
 */
add_filter(
	'render_block_core/navigation-link',
	static function ( string $content, array $block ): string {
		$path = static fn( string $url ): string => trailingslashit( (string) wp_parse_url( $url, PHP_URL_PATH ) );
		$here = $path( isset( $_SERVER['REQUEST_URI'] ) ? esc_url_raw( wp_unslash( $_SERVER['REQUEST_URI'] ) ) : '' );
		$url  = (string) ( $block['attrs']['url'] ?? '' );
		if ( '' === $url || str_contains( $url, '#' ) || $path( home_url( $url ) ) !== $here ) {
			return $content;
		}
		$tags = new WP_HTML_Tag_Processor( $content );
		if ( $tags->next_tag( 'li' ) ) {
			$tags->add_class( 'current-menu-item' );
		}
		if ( $tags->next_tag( 'a' ) ) {
			$tags->set_attribute( 'aria-current', 'page' );
		}
		return $tags->get_updated_html();
	},
	10,
	2
);
