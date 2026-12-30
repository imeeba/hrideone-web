#!/usr/bin/env bash
# Local test site for one theme: sister-sites/scripts/local.sh one7ai 8901   |   … tenx 8902
# Reuses the WordPress, SQLite and WP-CLI copies fetched by scripts/local-setup.sh (folder ../hri-local).
set -euo pipefail
theme="$1"; port="$2"
repo="$(cd "$(dirname "$0")/../.." && pwd)"
from="$repo/../hri-local"; dir="$repo/../$theme-local"
mkdir -p "$dir"; cd "$dir"
if [ ! -d wp ]; then
	cp -r "$from/wp" wp
	rm -rf wp/wp-content/database wp/wp-content/themes/hri-theme wp/wp-content/plugins/hri-core wp/wp-config.php
	mkdir -p wp/wp-content/database
fi
ln -sfn "$repo/sister-sites/themes/$theme" "wp/wp-content/themes/$theme"
ln -sfn "$repo/sister-sites/plugins/hri-blocks" wp/wp-content/plugins/hri-blocks
if [ -f "$repo/sister-sites/scripts/local-$theme.php" ]; then
	mkdir -p wp/wp-content/mu-plugins
	ln -sfn "$repo/sister-sites/scripts/local-$theme.php" "wp/wp-content/mu-plugins/local-$theme.php"
fi
wp() { php "$from/wp-cli.phar" --allow-root --path="$dir/wp" "$@"; }
if [ ! -f wp/wp-config.php ]; then
	wp config create --dbname=wp --dbuser=x --dbpass=x --skip-check --quiet --extra-php <<'PHP'
define( 'DB_DIR', __DIR__ . '/wp-content/database/' );
define( 'WP_DEBUG', true );
define( 'WP_DEBUG_LOG', true );
define( 'WP_DEBUG_DISPLAY', false );
define( 'DISABLE_WP_CRON', true );
define( 'WP_HTTP_BLOCK_EXTERNAL', true );
define( 'AUTOMATIC_UPDATER_DISABLED', true );
PHP
	wp core install --url="http://127.0.0.1:$port/wp" --title="$theme" --admin_user=admin --admin_password=admin --admin_email=admin@example.com --skip-email --quiet
	wp rewrite structure '/%postname%/' --quiet
	wp theme activate "$theme" --quiet
	wp plugin activate hri-blocks --quiet
	wp option update timezone_string Asia/Bangkok --quiet
	wp rewrite flush --quiet
fi
if ! curl -s -o /dev/null "http://127.0.0.1:$port/"; then
	PHP_CLI_SERVER_WORKERS=4 nohup php -S "127.0.0.1:$port" -t "$dir" "$repo/scripts/local-router.php" >"$dir/server.log" 2>&1 </dev/null &
	sleep 1
fi
echo "http://127.0.0.1:$port/wp/ (admin / admin)"
