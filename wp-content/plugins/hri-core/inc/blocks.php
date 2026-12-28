<?php
/**
 * Block registration. Every block is rendered in PHP; the editing views are one plain script
 * (assets/js/editor.js), so there is no build step.
 *
 * @package hri-core
 */

defined( 'ABSPATH' ) || exit;

add_action(
	'init',
	static function () {
		hri_register_plugin_style( 'hri-courses', 'courses.css' );
		hri_register_plugin_style( 'hri-search', 'search.css' );
		hri_register_plugin_style( 'hri-search-results', 'search-results.css', array( 'hri-courses' ) );
		hri_register_plugin_style( 'hri-company', 'company.css' );
		hri_register_plugin_style( 'hri-lead', 'lead.css' );
		hri_register_plugin_style( 'hri-course-blocks', 'course-blocks.css' );
		hri_register_plugin_style( 'hri-course-editor', 'course-editor.css', array( 'hri-course-blocks' ) );

		$blocks = array(
			// Site parts.
			'logo', 'company-text', 'contact-info', 'social-links', 'copyright',
			'lead-form', 'blog-filter', 'related-posts', 'public-schedule', 'search-form', 'search-results',
			// Course pages.
			'tab', 'flip-card', 'compare', 'word-rotator', 'course-nav', 'course-runs', 'video-card',
			// Any page.
			'svg', 'posts', 'blog-bar', 'embed', 'step',
		);
		foreach ( $blocks as $block ) {
			register_block_type( HRI_CORE_DIR . 'blocks/' . $block );
		}
		// The parent prints each tab itself; a problem card sorts its blocks into front and back.
		register_block_type( HRI_CORE_DIR . 'blocks/tabs', array( 'skip_inner_blocks' => true ) );
		register_block_type( HRI_CORE_DIR . 'blocks/problem-card', array( 'skip_inner_blocks' => true ) );
	},
	20
);
