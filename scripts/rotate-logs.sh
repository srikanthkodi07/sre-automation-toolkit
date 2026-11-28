#!/usr/bin/env bash
# Archive logs older than N days (default 7) into ./archive.
# Usage: ./scripts/rotate-logs.sh [log-dir] [days]
set -euo pipefail
LOG_DIR="${1:-./logs}"
DAYS="${2:-7}"
mkdir -p archive
find "$LOG_DIR" -type f -name "*.log" -mtime "+$DAYS" -exec gzip {} \; -exec mv {}.gz archive/ \; 2>/dev/null || true
echo "Archived logs older than $DAYS days from $LOG_DIR to ./archive"
