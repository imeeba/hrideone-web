<?php
/**
 * Brings a page prepared in the repository into this site as a DRAFT. Administrators only:
 *
 *   POST /wp-json/hri/v1/draft { "slug", "title", "template", "content", "for" }
 *
 * "for" is the id of the published page the draft will replace one day (0: a new page). The published page is
 * not touched. A second import updates the same draft; WordPress keeps the older text as a revision.
 *
 * With "store": true nothing new is created: the clean blocks of an article or activity are kept next to the
 * published one (meta _hri_blocks) and shown in draft mode only.
 *
 * @package hri-blocks
 */

defined( 'ABSPATH' ) || exit;

/**
 * @param array<string,mixed> $page
 * @return array<string,mixed>|WP_Error
 */
function hri_draft_save( array $page ) {
	$for = (int) ( $page['for'] ?? 0 );
	if ( ! empty( $page['store'] ) ) {
		if ( ! get_post( $for ) ) {
			return new WP_Error( 'hri_draft_missing', 'No such post.', array( 'status' => 404 ) );
		}
		update_post_meta( $for, '_hri_blocks', wp_slash( $page['content'] ) );
		return array( 'id' => $for, 'stored' => strlen( $page['content'] ) );
	}
	$slug = sanitize_title( $page['slug'] );
	$old  = get_posts(
		array(
			'post_type'      => 'page',
			'post_status'    => 'any',
			'posts_per_page' => 1,
			'meta_key'       => '_hri_draft', // phpcs:ignore WordPress.DB.SlowDBQuery -- admin-only, rare.
			'meta_value'     => $slug, // phpcs:ignore WordPress.DB.SlowDBQuery
		)
	);
	if ( $old && 'draft' !== $old[0]->post_status ) {
		return new WP_Error( 'hri_draft_live', 'This page is not a draft any more.', array( 'status' => 409, 'id' => $old[0]->ID ) );
	}
	$id = wp_insert_post(
		wp_slash(
			array(
				'ID'           => $old ? $old[0]->ID : 0,
				'post_type'    => 'page',
				'post_status'  => 'draft',
				'post_name'    => $slug,
				'post_title'   => $page['title'],
				'post_content' => $page['content'],
			)
		),
		true
	);
	if ( is_wp_error( $id ) ) {
		return $id;
	}
	update_post_meta( $id, '_hri_draft', $slug );
	update_post_meta( $id, '_hri_for', $for );
	// Set by hand: the template belongs to a theme that is not the site's active one yet.
	update_post_meta( $id, '_wp_page_template', sanitize_key( $page['template'] ?? 'default' ) );
	return array( 'id' => $id, 'for' => $for, 'length' => strlen( get_post( $id )->post_content ) );
}

add_action(
	'rest_api_init',
	static function () {
		register_rest_route(
			'hri/v1',
			'/draft',
			array(
				'methods'             => 'POST',
				'permission_callback' => static fn() => current_user_can( 'manage_options' ) && current_user_can( 'unfiltered_html' ),
				'callback'            => static fn( WP_REST_Request $request ) => hri_draft_save( (array) $request->get_json_params() ),
			)
		);
	}
);
