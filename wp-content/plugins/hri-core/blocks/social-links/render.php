<?php
/**
 * Social Links block: icons for the social accounts in Settings → ข้อมูลบริษัท.
 * The mail icon is Lucide (ISC), Facebook and YouTube are Font Awesome Free brands (CC BY 4.0), LINE is
 * Simple Icons (CC0): the same shapes as the live site. LinkedIn comes from WordPress core.
 *
 * @package hri-core
 */

defined( 'ABSPATH' ) || exit;

$line_icon = '<svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M19.365 9.863c.349 0 .63.285.63.631 0 .345-.281.63-.63.63H17.61v1.125h1.755c.349 0 .63.283.63.63 0 .344-.281.629-.63.629h-2.386c-.345 0-.627-.285-.627-.629V8.108c0-.345.282-.63.63-.63h2.386c.346 0 .627.285.627.63 0 .349-.281.63-.63.63H17.61v1.125h1.755zm-3.855 3.016c0 .27-.174.51-.432.596-.064.021-.133.031-.199.031-.211 0-.391-.09-.51-.25l-2.443-3.317v2.94c0 .344-.279.629-.631.629-.346 0-.626-.285-.626-.629V8.108c0-.27.173-.51.43-.595.06-.023.136-.033.194-.033.195 0 .375.104.495.254l2.462 3.33V8.108c0-.345.282-.63.63-.63.345 0 .63.285.63.63v4.771zm-5.741 0c0 .344-.282.629-.631.629-.345 0-.627-.285-.627-.629V8.108c0-.345.282-.63.63-.63.346 0 .628.285.628.63v4.771zm-2.466.629H4.917c-.345 0-.63-.285-.63-.629V8.108c0-.345.285-.63.63-.63.348 0 .63.285.63.63v4.141h1.756c.348 0 .629.283.629.63 0 .344-.282.629-.629.629M24 10.314C24 4.943 18.615.572 12 .572S0 4.943 0 10.314c0 4.811 4.27 8.842 10.035 9.608.391.082.923.258 1.058.59.12.301.079.766.038 1.08l-.164 1.02c-.045.301-.24 1.186 1.049.645 1.291-.539 6.916-4.078 9.436-6.975C23.176 14.393 24 12.458 24 10.314"/></svg>';

$mail_icon = '<svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="m22 7-8.991 5.727a2 2 0 0 1-2.009 0L2 7"/><rect x="2" y="4" width="20" height="16" rx="2"/></svg>';

$facebook_icon = '<svg width="24" height="24" viewBox="0 0 320 512" aria-hidden="true" focusable="false"><path fill="currentColor" d="M279.14 288l14.22-92.66h-88.91v-60.13c0-25.35 12.42-50.06 52.24-50.06h40.42V6.26S260.43 0 225.36 0c-73.22 0-121.08 44.38-121.08 124.72v70.62H22.89V288h81.39v224h100.17V288z"/></svg>';

$youtube_icon = '<svg width="24" height="24" viewBox="0 0 576 512" aria-hidden="true" focusable="false"><path fill="currentColor" d="M549.655 124.083c-6.281-23.65-24.787-42.276-48.284-48.597C458.781 64 288 64 288 64S117.22 64 74.629 75.486c-23.497 6.322-42.003 24.947-48.284 48.597-11.412 42.867-11.412 132.305-11.412 132.305s0 89.438 11.412 132.305c6.281 23.65 24.787 41.5 48.284 47.821C117.22 448 288 448 288 448s170.78 0 213.371-11.486c23.497-6.321 42.003-24.171 48.284-47.821 11.412-42.867 11.412-132.305 11.412-132.305s0-89.438-11.412-132.305zm-317.51 213.508V175.185l142.739 81.205-142.739 81.201z"/></svg>';

$services = array(
	'line_url'     => array( 'LINE', $line_icon ),
	'facebook_url' => array( 'Facebook', $facebook_icon ),
	'youtube_url'  => array( 'YouTube', $youtube_icon ),
	'linkedin_url' => array( 'LinkedIn', 'linkedin' ),
);

$items = '';
$email = hri_company( 'email' );
if ( is_email( $email ) ) {
	$items .= sprintf( '<li><a href="%1$s" aria-label="%2$s">%3$s</a></li>', esc_url( 'mailto:' . $email, array( 'mailto' ) ), esc_attr__( 'อีเมล', 'hri-core' ), $mail_icon );
}
foreach ( $services as $key => $service ) {
	$url = hri_company( $key );
	if ( ! $url ) {
		continue;
	}
	$icon = str_starts_with( $service[1], '<svg' )
		? $service[1]
		: ( function_exists( 'block_core_social_link_get_icon' ) ? block_core_social_link_get_icon( $service[1] ) : '' );
	$items .= sprintf(
		'<li><a href="%1$s" rel="noopener me" target="_blank" aria-label="%2$s">%3$s</a></li>',
		esc_url( $url ),
		/* translators: %s: social network name */
		esc_attr( sprintf( __( '%s (เปิดในแท็บใหม่)', 'hri-core' ), $service[0] ) ),
		$icon // phpcs:ignore WordPress.Security.EscapeOutput -- fixed SVG markup.
	);
}

if ( '' !== $items ) {
	echo '<ul ' . get_block_wrapper_attributes( array( 'class' => 'hri-social' ) ) . '>' . $items . '</ul>'; // phpcs:ignore WordPress.Security.EscapeOutput -- escaped above.
}
