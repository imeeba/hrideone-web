#!/usr/bin/env bash
# Builds the zips for a host without WP-CLI/SSH (wp-admin upload or FTP):
#   hri-theme.zip  theme
#   hri-core.zip   plugin + setup/pages/ (a copy of content/pages/), read by the page importer (inc/importer.php)
# Usage: scripts/package-staging.sh [output-dir]   (default: dist/, ignored by git)
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${1:-$REPO/dist}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$OUT" && OUT="$(cd "$OUT" && pwd)"

cp -r "$REPO/wp-content/themes/hri-theme" "$TMP/hri-theme"
cp -r "$REPO/wp-content/plugins/hri-core" "$TMP/hri-core"

S="$TMP/hri-core/setup"
mkdir -p "$S"
cp -r "$REPO/content/pages" "$S/pages"
cp -r "$REPO/content/posts" "$S/posts"
# Nothing in setup/ may be served as a page: block direct requests on Apache.
printf 'Require all denied\n' > "$S/.htaccess"
printf '<?php // Silence is golden.\n' > "$S/index.php"

# The FTP deploy (.github/workflows/deploy-staging.yml) keeps its list of uploaded files next to them.
for d in "$TMP/hri-theme" "$TMP/hri-core"; do
	printf '<Files ".ftp-deploy-sync-state.json">\n\tRequire all denied\n</Files>\n' > "$d/.htaccess"
done

find "$TMP" -name '.DS_Store' -delete
rm -f "$OUT/hri-theme.zip" "$OUT/hri-core.zip"
(cd "$TMP" && zip -qr "$OUT/hri-theme.zip" hri-theme && zip -qr "$OUT/hri-core.zip" hri-core)
ls -lh "$OUT"/hri-theme.zip "$OUT"/hri-core.zip
