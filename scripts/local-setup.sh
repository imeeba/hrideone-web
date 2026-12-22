#!/usr/bin/env bash
# Local test site: WordPress (from GitHub) + SQLite + WP-CLI + PHP built-in server.
# Theme and plugin are symlinked from this repo, so edits show up immediately.
#
# Usage: scripts/local-setup.sh [target-dir] [port]
#   then open http://127.0.0.1:<port>/wp/  (admin / admin)
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
DIR="${1:-$REPO/../hri-local}"
PORT="${2:-8899}"
WP_VERSION="${WP_VERSION:-7.1.3}"
URL="http://127.0.0.1:$PORT/wp"

mkdir -p "$DIR" && DIR="$(cd "$DIR" && pwd)"
cd "$DIR"

[ -d wp ] || git clone -q --depth 1 --branch "$WP_VERSION" https://github.com/WordPress/WordPress wp
[ -d sqlite ] || git clone -q --depth 1 https://github.com/WordPress/sqlite-database-integration sqlite
# The release-asset URL answers 504 at times; the builds repo serves the same stable phar.
if ! php wp-cli.phar --allow-root --version >/dev/null 2>&1; then
	curl -fsSL -o wp-cli.phar https://raw.githubusercontent.com/wp-cli/builds/gh-pages/phar/wp-cli.phar
	php wp-cli.phar --allow-root --version >/dev/null || { echo "wp-cli.phar download failed" >&2; exit 1; }
fi

PLUG=wp/wp-content/plugins/sqlite-database-integration
[ -d "$PLUG" ] || cp -rL sqlite/packages/plugin-sqlite-database-integration "$PLUG"
[ -f wp/wp-content/db.php ] || cp "$PLUG/db.copy" wp/wp-content/db.php
ln -sfn "$REPO/wp-content/themes/hri-theme" wp/wp-content/themes/hri-theme
ln -sfn "$REPO/wp-content/plugins/hri-core" wp/wp-content/plugins/hri-core
mkdir -p wp/wp-content/database wp/wp-content/mu-plugins
# In a folder called "wp" WordPress strips "wp" from /wp-json/ too, and the REST API answers 404.
echo "<?php add_filter( 'rest_url_prefix', static fn() => 'rest' );" > wp/wp-content/mu-plugins/rest-prefix.php

WP="php $DIR/wp-cli.phar --allow-root --path=$DIR/wp"
if [ ! -f wp/wp-config.php ]; then
	$WP config create --dbname=wp --dbuser=x --dbpass=x --skip-check --quiet --extra-php <<'PHP'
define( 'DB_DIR', __DIR__ . '/wp-content/database/' );
define( 'WP_DEBUG', true );
define( 'WP_DEBUG_LOG', true );
define( 'WP_DEBUG_DISPLAY', false );
// PHP's built-in server answers one request at a time: WP-Cron's loopback request would block page loads.
define( 'DISABLE_WP_CRON', true );
define( 'WPLANG', 'th' );
PHP
fi

if ! $WP core is-installed 2>/dev/null; then
	$WP core install --url="$URL" --title="HRI DeOne" --admin_user=admin --admin_password=admin --admin_email=admin@example.com --skip-email --quiet
	$WP option update blogdescription "สถาบันฝึกอบรม Executive Training ชั้นนำ" --quiet
	$WP rewrite structure '/%postname%/' --quiet
	$WP theme activate hri-theme --quiet
	$WP plugin activate hri-core --quiet
	$WP option update timezone_string Asia/Bangkok --quiet
	for page in "$REPO"/content/pages/*.html; do
		[ -f "$page" ] && $WP eval "print_r( hri_import_page( '$(basename "$page" .html)' ) );" --user=admin
	done
	$WP rewrite flush --quiet
	$WP eval 'function_exists( "hri_a11y_statement_create" ) && hri_a11y_statement_create();'
fi

# Serve $DIR so the site lives at /wp/ (same as the original test setup).
if ! curl -s -o /dev/null "http://127.0.0.1:$PORT/"; then
	# The router sends /wp/robots.txt, /wp/sitemap.xml, /wp/llms.txt … to WordPress.
	(cd "$DIR" && nohup php -S "127.0.0.1:$PORT" -t "$DIR" "$REPO/scripts/local-router.php" >"$DIR/server.log" 2>&1 </dev/null &)
	sleep 1
fi
echo "Ready: $URL/  (admin / admin)   WP-CLI: $WP"
