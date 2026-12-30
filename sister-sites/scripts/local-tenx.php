<?php
/**
 * Local test site of TEN X only: the activity type that a plugin adds on the live site, and pictures served
 * from the live site. scripts/local.sh links this file into mu-plugins.
 *
 * @package hri-sister
 */

add_action(
	'init',
	static function () {
		register_post_type( 'gallery', array( 'public' => true, 'label' => 'Gallery', 'show_in_rest' => true, 'supports' => array( 'title', 'editor', 'thumbnail', 'excerpt' ), 'rewrite' => array( 'slug' => 'gallery', 'with_front' => false ) ) );
		register_taxonomy( 'gallery_type', 'gallery', array( 'public' => true, 'label' => 'ประเภทกิจกรรม', 'show_in_rest' => true, 'rewrite' => false ) );
	}
);
add_filter(
	'upload_dir',
	static function ( array $dir ): array {
		$dir['baseurl'] = 'https://tenx.utcc.ac.th/wp-content/uploads';
		$dir['url']     = $dir['baseurl'] . $dir['subdir'];
		return $dir;
	}
);
