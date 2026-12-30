#!/usr/bin/env bash
# Copies the shared files into both themes and writes the .min files. Run after every edit under shared/ or themes/.
set -euo pipefail
cd "$(dirname "$0")/.."
for theme in one7ai tenx; do
	cp shared/base.css "themes/$theme/assets/css/base.css"
	cp shared/dark.js "themes/$theme/assets/js/dark.js"
	cp shared/cookie.css "themes/$theme/assets/css/cookie.css"
	cp shared/cookie.js "themes/$theme/assets/js/cookie.js"
	cp shared/functions.php "themes/$theme/functions.php"
	find "themes/$theme/assets" -name '*.min.*' -delete
	files=$(find "themes/$theme/assets/css" "themes/$theme/assets/js" \( -name '*.css' -o -name '*.js' \) ! -name 'editor.css')
	npx --yes esbuild@0.24.2 $files --minify --outdir="themes/$theme/assets" --outbase="themes/$theme/assets" --out-extension:.css=.min.css --out-extension:.js=.min.js --log-level=warning
done
