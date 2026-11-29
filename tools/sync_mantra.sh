#!/usr/bin/env bash
# Rebuild /mantra (unlisted sheets page) from the reels repo: tools/sync_mantra.sh [REELS_REPO]; then git add mantra && commit && push.
set -euo pipefail
exec python3 -I "$(dirname "$0")/sync_mantra.py" "$@"
