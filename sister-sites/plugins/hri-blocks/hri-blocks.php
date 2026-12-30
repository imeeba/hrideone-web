<?php
/**
 * Plugin Name: HRI Blocks (ONE7AI, TEN X)
 * Description: บล็อกที่ใช้ร่วมกันของเว็บ ONE7AI และ TEN X: ภาพ SVG การ์ดพลิก รายการเลือก สวิตช์ ภาพเคลื่อนไหว วิดีโอ ปฏิทินเรียน และฟอร์ม
 * Version:     1.0.0
 * Requires at least: 6.6
 * Requires PHP: 8.1
 * Author:      HRI DeOne
 * License:     GPL-2.0-or-later
 * Text Domain: hri-blocks
 *
 * @package hri-blocks
 */

defined( 'ABSPATH' ) || exit;

define( 'HRI_BLOCKS_VERSION', '1.0.0' );
define( 'HRI_BLOCKS_DIR', plugin_dir_path( __FILE__ ) );
define( 'HRI_BLOCKS_URL', plugin_dir_url( __FILE__ ) );

if ( ! function_exists( 'hri_svg_clean' ) ) {
	require HRI_BLOCKS_DIR . 'inc/svg.php';
}
require HRI_BLOCKS_DIR . 'inc/blocks.php';
require HRI_BLOCKS_DIR . 'inc/text.php';
require HRI_BLOCKS_DIR . 'inc/form.php';
require HRI_BLOCKS_DIR . 'inc/import.php';
