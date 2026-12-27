<?php
/**
 * A map or a video in an iframe. Only the hosts listed here are allowed, so no other page can be framed.
 *
 * @package hri-core
 *
 * @var array<string,mixed> $attributes
 */

defined( 'ABSPATH' ) || exit;

$hri_src  = esc_url_raw( (string) $attributes['src'], array( 'https' ) );
$hri_host = (string) wp_parse_url( $hri_src, PHP_URL_HOST );
$hri_path = (string) wp_parse_url( $hri_src, PHP_URL_PATH );
$hri_ok   = array(
	'www.google.com'           => '/maps/embed',
	'www.youtube.com'          => '/embed/',
	'www.youtube-nocookie.com' => '/embed/',
	'player.vimeo.com'         => '/video/',
);
if ( ! isset( $hri_ok[ $hri_host ] ) || ! str_starts_with( $hri_path, $hri_ok[ $hri_host ] ) ) {
	if ( current_user_can( 'edit_posts' ) && ( defined( 'REST_REQUEST' ) && REST_REQUEST ) ) {
		echo '<p>' . esc_html__( 'ใส่ลิงก์สำหรับฝังของ Google Maps, YouTube หรือ Vimeo ในแถบตั้งค่าด้านขวา', 'hri-core' ) . '</p>';
	}
	return;
}
$hri_map = 'www.google.com' === $hri_host;
printf(
	'<iframe %1$s src="%2$s" title="%3$s" height="%4$d" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen%5$s></iframe>',
	get_block_wrapper_attributes( array( 'style' => 'width:100%;border:0;display:block' ) ), // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
	esc_url( $hri_src ),
	esc_attr( '' !== $attributes['title'] ? (string) $attributes['title'] : ( $hri_map ? __( 'แผนที่', 'hri-core' ) : __( 'วิดีโอ', 'hri-core' ) ) ),
	max( 120, min( 1200, (int) $attributes['height'] ) ),
	$hri_map ? '' : ' allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"'
);
