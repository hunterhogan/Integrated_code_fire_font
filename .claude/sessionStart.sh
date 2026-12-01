#!/bin/bash
[ "$CLAUDE_CODE_REMOTE" = "true" ] || exit 0
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

uv venv --quiet --allow-existing --python 3.14
uv pip install --quiet --editable . --group cloud

stubs="$(dirname "$PWD")/stubFileNotFound"
[ -d "$stubs" ] || git clone --quiet --depth 1 https://github.com/hunterhogan/stubFileNotFound.git "$stubs"
for package in afdko fontTools fontbakery fontmake glyphsLib ttfautohint uharfbuzz; do
	ln -sfn "$stubs/stubs/$package" "typings/$package"
done

echo "export VIRTUAL_ENV='$PWD/.venv' PATH='$PWD/.venv/bin':\"\$PATH\"" >> "${CLAUDE_ENV_FILE:-/dev/null}"
echo "Integrated_Code_Fire is installed in .venv, and typings/ links to the shared stubs."
