<?php
/**
 * Page importer: creates the pages prepared in the repository (content/pages/*.html, shipped as setup/pages/),
 * so a host without SSH can receive them. Only administrators can run it, one page at a time, over REST:
 *
 *   POST /wp-json/hri/v1/import  { "slug": "professional-brand-new-manager" }
 *
 * A page that already exists is never changed unless `force` is true (then WordPress keeps the old text as a revision).
 *
 * Articles (content/posts/*.html, shipped as setup/posts/) come in the same way with "type": "post"; their
 * settings line also has the date and the categories.
 *
 * File format: one JSON line in an HTML comment (title, slug, parent, template, excerpt, images), then block markup.
 * `images` maps the placeholder media ids used in the markup to source URLs.
 *
 * @package hri-core
 */

defined( 'ABSPATH' ) || exit;

// www.hri-japan.co.jp: the group's own site, from which live's About page shows one leader's photo.
const HRI_IMPORT_HOSTS = array( 'hrideone.com', 'i.ytimg.com', 'www.hri-japan.co.jp' );

/**
 * A prepared page: its settings and markup, or null when there is no such file.
 *
 * @return array{page:array<string,mixed>,content:string}|null
 */
function hri_import_read( string $slug, string $type = 'page' ): ?array {
	$slug   = sanitize_title( $slug );
	$folder = 'post' === $type ? 'posts/' : 'pages/';
	foreach ( array( HRI_CORE_DIR . 'setup/' . $folder, dirname( HRI_CORE_DIR, 3 ) . '/content/' . $folder ) as $dir ) {
		$file = $dir . $slug . '.html';
		if ( '' === $slug || ! is_readable( $file ) ) {
			continue;
		}
		$text = (string) file_get_contents( $file ); // phpcs:ignore WordPress.WP.AlternativeFunctions -- local file.
		if ( preg_match( '/^<!-- hri-page (\{.*?\}) -->\s*/s', $text, $match ) ) {
			$page = json_decode( $match[1], true );
			if ( is_array( $page ) ) {
				return array(
					'page'    => $page,
					'content' => substr( $text, strlen( $match[0] ) ),
				);
			}
		}
	}
	return null;
}

/**
 * Media id of a source URL, downloading it on first use.
 *
 * @return int|WP_Error
 */
function hri_import_image( string $url, string $name = '' ) {
	$parts = wp_parse_url( $url );
	if ( 'https' !== ( $parts['scheme'] ?? '' ) || ! in_array( $parts['host'] ?? '', HRI_IMPORT_HOSTS, true ) ) {
		return new WP_Error( 'hri_import_host', "Not an allowed source: {$url}" );
	}
	$known = get_posts(
		array(
			'post_type'      => 'attachment',
			'post_status'    => 'inherit',
			'posts_per_page' => 1,
			'fields'         => 'ids',
			'meta_key'       => '_hri_source_url', // phpcs:ignore WordPress.DB.SlowDBQuery -- admin-only, rare.
			'meta_value'     => $url, // phpcs:ignore WordPress.DB.SlowDBQuery
		)
	);
	if ( $known ) {
		return (int) $known[0];
	}

	require_once ABSPATH . 'wp-admin/includes/file.php';
	require_once ABSPATH . 'wp-admin/includes/media.php';
	require_once ABSPATH . 'wp-admin/includes/image.php';

	$file = download_url( $url, 30 );
	if ( is_wp_error( $file ) ) {
		return $file;
	}
	$extension = pathinfo( (string) $parts['path'], PATHINFO_EXTENSION );
	$id        = media_handle_sideload(
		array(
			'name'     => $name ? sanitize_title( $name ) . '.' . $extension : wp_basename( (string) $parts['path'] ),
			'tmp_name' => $file,
		)
	);
	if ( is_wp_error( $id ) ) {
		wp_delete_file( $file );
		return $id;
	}
	update_post_meta( $id, '_hri_source_url', $url );
	return $id;
}

/**
 * Create one prepared page.
 *
 * @return array<string,mixed>|WP_Error
 */
function hri_import_page( string $slug, bool $force = false, string $type = 'page' ) {
	$type = 'post' === $type ? 'post' : 'page';
	$file = hri_import_read( $slug, $type );
	if ( ! $file ) {
		return new WP_Error( 'hri_import_missing', 'No prepared page with this name.', array( 'status' => 404 ) );
	}
	$page   = $file['page'];
	$parent = 'post' === $type ? '' : (string) ( $page['parent'] ?? '' );
	$path   = ( $parent ? $parent . '/' : '' ) . $page['slug'];
	$old    = get_page_by_path( $path, OBJECT, $type );
	if ( $old && ! $force ) {
		return new WP_Error( 'hri_import_exists', 'This page already exists.', array( 'status' => 409, 'id' => $old->ID ) );
	}

	$parent_id = 0;
	if ( $parent ) {
		$parent_page = get_page_by_path( $parent );
		// An empty draft keeps the address of a parent page that is not built yet.
		$parent_id = $parent_page ? $parent_page->ID : wp_insert_post(
			array(
				'post_type'   => 'page',
				'post_name'   => $parent,
				'post_title'  => (string) ( $page['parentTitle'] ?? $parent ),
				'post_status' => 'draft',
			)
		);
	}

	$content = $file['content'];
	$missing = array();
	foreach ( (array) ( $page['images'] ?? array() ) as $placeholder => $image ) {
		$id = hri_import_image( $image['url'], $image['name'] ?? '' );
		if ( is_wp_error( $id ) ) {
			$missing[ $image['url'] ] = $id->get_error_message();
			$id                       = 0;
		}
		$content = str_replace(
			array( (string) $placeholder, $image['url'] ),
			array( (string) $id, $id ? (string) wp_get_attachment_url( $id ) : $image['url'] ),
			$content
		);
	}

	$post_id = wp_insert_post(
		wp_slash(
			array(
				'ID'            => $old ? $old->ID : 0,
				'post_type'     => $type,
				'post_date'     => str_replace( 'T', ' ', (string) ( $page['date'] ?? ( $old ? $old->post_date : '' ) ) ),
				'post_name'     => $page['slug'],
				'post_title'    => $page['title'],
				'post_excerpt'  => (string) ( $page['excerpt'] ?? '' ),
				'post_parent'   => $parent_id,
				'post_status'   => 'publish',
				'post_content'  => $content,
				'page_template' => (string) ( $page['template'] ?? '' ),
			)
		),
		true
	);
	if ( is_wp_error( $post_id ) ) {
		return $post_id;
	}
	// An article's categories, made on first use.
	if ( 'post' === $type && ! empty( $page['categories'] ) ) {
		$terms = array();
		foreach ( (array) $page['categories'] as $category ) {
			$term = get_term_by( 'slug', (string) $category['slug'], 'category' );
			if ( ! $term ) {
				$made = wp_insert_term( (string) $category['name'], 'category', array( 'slug' => (string) $category['slug'] ) );
				$term = is_wp_error( $made ) ? null : get_term( $made['term_id'], 'category' );
			}
			if ( $term instanceof WP_Term ) {
				$terms[] = (int) $term->term_id;
			}
		}
		if ( $terms ) {
			wp_set_post_categories( $post_id, $terms );
		}
	}
	// The SEO Framework's description field; without it the description is made from the first words of the page.
	if ( ! empty( $page['excerpt'] ) && ! get_post_meta( $post_id, '_genesis_description', true ) ) {
		update_post_meta( $post_id, '_genesis_description', wp_slash( trim( $page['excerpt'] ) ) );
	}
	// The page that opens the site.
	if ( ! empty( $page['front'] ) ) {
		update_option( 'show_on_front', 'page' );
		update_option( 'page_on_front', (int) $post_id );
	}
	// The title search engines show, when the live page had its own.
	if ( ! empty( $page['seoTitle'] ) && ! get_post_meta( $post_id, '_genesis_title', true ) ) {
		update_post_meta( $post_id, '_genesis_title', wp_slash( trim( $page['seoTitle'] ) ) );
		update_post_meta( $post_id, '_tsf_title_no_blogname', 1 );
	}
	if ( ! empty( $page['featured'] ) ) {
		$image = hri_import_image( $page['featured'] );
		if ( ! is_wp_error( $image ) ) {
			set_post_thumbnail( $post_id, $image );
		}
	}
	return array(
		'id'      => $post_id,
		'url'     => get_permalink( $post_id ),
		'missing' => $missing,
	);
}

add_action(
	'rest_api_init',
	static function () {
		register_rest_route(
			'hri/v1',
			'/import',
			array(
				'methods'             => 'POST',
				'permission_callback' => static fn() => current_user_can( 'manage_options' ) && current_user_can( 'unfiltered_html' ),
				'args'                => array(
					'slug'  => array(
						'type'     => 'string',
						'required' => true,
					),
					'force' => array(
						'type'    => 'boolean',
						'default' => false,
					),
					'type'  => array(
						'type'    => 'string',
						'enum'    => array( 'page', 'post' ),
						'default' => 'page',
					),
				),
				'callback'            => static fn( WP_REST_Request $request ) => hri_import_page( $request['slug'], $request['force'], $request['type'] ),
			)
		);
	}
);
