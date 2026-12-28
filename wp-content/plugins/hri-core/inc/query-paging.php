<?php
/**
 * Page numbers of a query that sits on a page: /blog/2/ and not /blog/?query-1-page=2.
 *
 * The Blog page lists every article with a core Query Loop and its page numbers. Core gives the pages of such a query
 * an address of its own kind (?query-1-page=2), while the site has always used /blog/2/. This keeps the old addresses:
 * the number in the address is handed to the query, and the links core draws are written the old way.
 *
 * @package hri-core
 */

defined( 'ABSPATH' ) || exit;

/**
 * Whether the page being shown holds a query with page numbers.
 */
function hri_query_paging_here(): bool {
	$post = is_page() ? get_queried_object() : null;
	return $post instanceof WP_Post && has_block( 'core/query-pagination', $post );
}

add_action(
	'wp',
	static function (): void {
		$number = (int) get_query_var( 'page' );
		if ( $number < 2 || ! hri_query_paging_here() ) {
			return;
		}
		if ( preg_match_all( '/"queryId":(\d+)/', (string) get_queried_object()->post_content, $found ) ) {
			foreach ( array_unique( $found[1] ) as $id ) {
				$_GET[ "query-{$id}-page" ] = (string) $number; // Core reads the page of a query from here.
			}
		}
	}
);

// Core calls a page number that the text of a page does not have "not found": here the number belongs to the query.
add_filter(
	'pre_handle_404',
	static function ( $done ) {
		if ( ! $done && (int) get_query_var( 'page' ) > 1 && hri_query_paging_here() ) {
			status_header( 200 );
			return true;
		}
		return $done;
	}
);

add_filter(
	'redirect_canonical',
	static function ( $url ) {
		return (int) get_query_var( 'page' ) > 1 && hri_query_paging_here() ? false : $url;
	}
);

add_filter(
	'render_block_core/query-pagination',
	static function ( $html ) {
		if ( ! hri_query_paging_here() ) {
			return $html;
		}
		$first = (string) get_permalink( get_queried_object_id() );
		return (string) preg_replace_callback(
			'/href="([^"]*)"/',
			static function ( array $link ) use ( $first ): string {
				$number = preg_match( '/query-\d+-page=(\d+)/', html_entity_decode( $link[1] ), $found ) ? (int) $found[1] : 1;
				return 'href="' . esc_url( $number > 1 ? trailingslashit( $first ) . $number . '/' : $first ) . '"';
			},
			(string) $html
		);
	}
);
