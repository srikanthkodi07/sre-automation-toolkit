#!/usr/bin/env bash
# Run every check for a service in one go. Usage:
#   ./scripts/check-all.sh <cluster> <service> <logfile>
set -euo pipefail
CLUSTER="${1:?cluster required}"
SERVICE="${2:?service required}"
LOGFILE="${3:-examples/sample.log}"
python src/ecs_health_checker.py --cluster "$CLUSTER" --service "$SERVICE" --dry-run
python src/log_parser.py --file "$LOGFILE" --top 5
python src/incident_triage.py --event examples/cloudwatch-alarm.json
