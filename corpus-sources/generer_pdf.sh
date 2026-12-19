#!/bin/sh
# Fabrique les procédures PDF du corpus depuis leurs sources HTML.
# Prérequis sur macOS : brew install pango
set -eu
cd "$(dirname "$0")/.."

# macOS efface DYLD_* en passant par certains lanceurs : on la définit après uv.
for source in corpus-sources/procedures/*.html; do
    nom=$(basename "$source" .html)
    uv run --no-project --with weasyprint \
        env DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib \
        python -m weasyprint "$source" "corpus/interne/procedures/$nom.pdf"
done
