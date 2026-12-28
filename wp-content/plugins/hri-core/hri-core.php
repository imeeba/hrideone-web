<?php
/**
 * Plugin Name: HRI Core
 * Description: Site features for HRI DeOne (content model, search, lead forms, images, SEO). Theme-independent.
 * Version:           1.8.18
 * Requires at least: 6.6
 * Requires PHP: 8.1
 * Author: HRI DeOne
 * License: GPL-2.0-or-later
 * Text Domain: hri-core
 * Domain Path: /languages
 *
 * @package hri-core
 */

defined( 'ABSPATH' ) || exit;

define( 'HRI_CORE_VERSION', '1.8.18' );
define( 'HRI_CORE_DIR', __DIR__ . '/' );

$hri_modules = array(
	'cleanup', 'security', 'accessibility', 'health-report', 'performance', 'icons', 'images', 'images-optimize',
	'content-model', 'trainers', 'course-card', 'course-filter', 'languages', 'polylang', 'company', 'leads', 'blog',
	'redirects', 'runs', 'course-sections', 'svg', 'importer', 'upgrade', 'nav', 'search', 'search-admin', 'query-paging', 'seo', 'schema', 'ai-seo', 'blocks',
);
foreach ( $hri_modules as $module ) {
	require_once HRI_CORE_DIR . "inc/{$module}.php";
}

/**
 * Interface translations (languages/hri-core-{locale}). Thai is the source language.
 */
add_action(
	'init',
	static function () {
		load_plugin_textdomain( 'hri-core', false, dirname( plugin_basename( __FILE__ ) ) . '/languages' );
	},
	0
);
