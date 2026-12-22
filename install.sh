#!/bin/sh
# User-local install; no sudo, network download, or edits to shell startup files.
set -eu
cd "$(dirname "$0")"
command -v python3 >/dev/null 2>&1 || { echo "Python 3.9+ is required." >&2; exit 1; }
exec python3 -m runtime.cli install
