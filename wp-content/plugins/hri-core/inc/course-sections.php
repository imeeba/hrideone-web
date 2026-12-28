<?php
/**
 * Helpers of the interactive course-page blocks (tabs, flip card, comparison, course menu).
 *
 * @package hri-core
 */

defined( 'ABSPATH' ) || exit;

/**
 * Animated diagrams an editor can pick for a tab: file name in assets/art/ => label.
 *
 * @return array<string,string>
 */
function hri_art_library(): array {
	return array(
		'journey-climb'    => __( 'บันไดก้าวขึ้นเป็นผู้นำ', 'hri-core' ),
		'journey-ripple'   => __( 'วงคลื่นการเปลี่ยนแปลง', 'hri-core' ),
		'journey-trust'    => __( 'เส้นทางความเชื่อใจ', 'hri-core' ),
		'journey-coaching' => __( 'วงจร GROW', 'hri-core' ),
		'journey-ai'       => __( 'AI ช่วยงาน Admin', 'hri-core' ),
		'journey-team'     => __( 'เครือข่ายทีม', 'hri-core' ),
		'journey-capstone' => __( 'รวมเป็น Capstone', 'hri-core' ),
	);
}

/**
 * Inline SVG of a diagram, decorative for screen readers. '' when the name is unknown.
 */
function hri_art( string $name ): string {
	$name = sanitize_key( $name );
	$file = HRI_CORE_DIR . "assets/art/{$name}.svg";
	if ( '' === $name || ! is_readable( $file ) ) {
		return '';
	}
	$svg = trim( (string) file_get_contents( $file ) ); // phpcs:ignore WordPress.WP.AlternativeFunctions -- local file.
	return str_replace( '<svg ', '<svg class="hri-art" aria-hidden="true" focusable="false" ', $svg );
}

/**
 * Image of a block that stores a media id and a URL. The id wins, so the image gets its sizes.
 *
 * @param array  $attributes Block attributes with mediaId, mediaUrl.
 * @param string $size       Image size.
 * @param string $alt        Alternative text.
 */
function hri_block_image( array $attributes, string $size, string $alt = '' ): string {
	$id    = (int) ( $attributes['mediaId'] ?? 0 );
	$image = $id ? wp_get_attachment_image( $id, $size, false, array( 'alt' => $alt, 'loading' => 'lazy' ) ) : '';
	if ( '' === $image && ! empty( $attributes['mediaUrl'] ) ) {
		$image = sprintf( '<img src="%1$s" alt="%2$s" loading="lazy" decoding="async">', esc_url( $attributes['mediaUrl'] ), esc_attr( $alt ) );
	}
	return $image;
}

/**
 * Entries of the course menu: the page's sections (top-level blocks) that have both a block name
 * (List View → Rename) and an HTML anchor.
 *
 * @return array<string,string> anchor => name.
 */
function hri_course_nav_items( int $post_id ): array {
	$items = array();
	foreach ( parse_blocks( (string) get_post_field( 'post_content', $post_id ) ) as $block ) {
		$name = trim( (string) ( $block['attrs']['metadata']['name'] ?? '' ) );
		if ( '' === $name ) {
			continue;
		}
		$tag = new WP_HTML_Tag_Processor( (string) $block['innerHTML'] );
		$id  = $tag->next_tag() ? $tag->get_attribute( 'id' ) : null;
		if ( is_string( $id ) && '' !== $id ) {
			$items[ $id ] = $name;
		}
	}
	return $items;
}

/**
 * Editor script of the blocks with their own editing view, and the data it needs.
 */
add_action(
	'init',
	static function () {
		wp_register_script(
			'hri-editor',
			plugins_url( 'assets/js/editor.js', HRI_CORE_DIR . 'hri-core.php' ),
			array( 'wp-blocks', 'wp-block-editor', 'wp-components', 'wp-data', 'wp-date', 'wp-element', 'wp-i18n', 'wp-rich-text' ),
			HRI_CORE_VERSION,
			array( 'in_footer' => true )
		);
		if ( ! is_admin() ) {
			return;
		}
		$art = array();
		foreach ( hri_art_library() as $name => $label ) {
			$art[] = array(
				'name'  => $name,
				'label' => $label,
				'svg'   => hri_art( $name ),
			);
		}
		wp_add_inline_script(
			'hri-editor',
			'window.hriEditor=' . wp_json_encode( array( 'art' => $art, 'team' => hri_art( 'team-multiplier' ) ) ) . ';',
			'before'
		);
	},
	9
);
