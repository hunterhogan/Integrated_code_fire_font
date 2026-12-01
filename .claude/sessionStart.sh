#!/bin/bash
[ "$CLAUDE_CODE_REMOTE" = "true" ] || exit 0
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

uv venv --quiet --allow-existing
uv pip install --quiet --editable . --group cloud

uv run --quiet https://raw.githubusercontent.com/hunterhogan/stubFileNotFound/main/stubFileNotFound/installStubs.py

echo "export VIRTUAL_ENV='$PWD/.venv' PATH='$PWD/.venv/bin':\"\$PATH\"" >> "${CLAUDE_ENV_FILE:-/dev/null}"
echo "This project is installed in .venv, and typings/ has the stubs that pyproject.toml lists."
