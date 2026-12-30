<?php
/**
 * Block registration. Every block is rendered in PHP; the editing views are one plain script
 * (assets/editor.js), so there is no build step.
 *
 * @package hri-blocks
 */

defined( 'ABSPATH' ) || exit;

add_action(
	'init',
	static function () {
		wp_register_script( 'hri-blocks-editor', HRI_BLOCKS_URL . 'assets/editor.js', array( 'wp-blocks', 'wp-block-editor', 'wp-components', 'wp-element', 'wp-i18n', 'wp-server-side-render' ), HRI_BLOCKS_VERSION, true );
		foreach ( glob( HRI_BLOCKS_DIR . 'blocks/*', GLOB_ONLYDIR ) as $folder ) {
			// A flip card sorts its own blocks into front and back, an option wraps its text.
			$own = in_array( basename( $folder ), array( 'flip', 'option' ), true );
			register_block_type( $folder, $own ? array( 'skip_inner_blocks' => true ) : array() );
		}
	},
	20
);
