#!/usr/bin/env bash
# Shows a generated page on the local test site: put.sh one7ai home [path-of-the-page]   (home = front page)
set -euo pipefail
theme="$1"; name="$2"; slug="${3:-$name}"
repo="$(cd "$(dirname "$0")/../.." && pwd)"
HRI_FILE="$repo/sister-sites/content/$theme/$name.html" HRI_SLUG="$slug" php "$repo/../hri-local/wp-cli.phar" --allow-root --path="$repo/../$theme-local/wp" --user=admin eval '
$text = file_get_contents( getenv( "HRI_FILE" ) );
preg_match( "/^<!-- hri-page (\{.*?\}) -->\s*/s", $text, $m );
$page = json_decode( $m[1], true );
$slug = getenv( "HRI_SLUG" );
if ( ! empty( $page["store"] ) ) {
	$text = substr( $text, strlen( $m[0] ) );
	if ( ! $page["for"] ) { exit( "nothing to store for this one\n" ); }
	wp_update_post( wp_slash( array( "ID" => $page["for"], "post_content" => $text ) ) );
	exit( $page["for"] . "\n" );
}
$old  = get_page_by_path( $slug );
$id   = wp_insert_post( wp_slash( array( "ID" => $old ? $old->ID : 0, "post_type" => "page", "post_status" => "publish", "post_name" => $slug, "post_title" => $page["title"], "post_content" => substr( $text, strlen( $m[0] ) ), "page_template" => $page["template"] ) ), true );
if ( "home" === $slug ) { update_option( "show_on_front", "page" ); update_option( "page_on_front", $id ); }
echo is_wp_error( $id ) ? $id->get_error_message() : $id, "\n";'
