# SRE Automation Toolkit

Python + Bash automation for the repetitive parts of SRE work: incident
triage, ECS service health checks, log parsing for root-cause analysis,
and patching / scaling routines in the style of AWS Systems Manager
automation. Every script is runnable locally, has unit tests, and is
checked by GitHub Actions.

## What it demonstrates (mapped to my resume)

| Resume skill / experience | Where it shows up here |
|---|---|
| Incident investigation from alerts, logs, utilisation, dependencies (BNY Mellon) | `src/incident_triage.py` — gathers signals into one triage summary |
| ECS services, ALB, Auto Scaling, CloudWatch (Wells Fargo) | `src/ecs_health_checker.py` — service / task / target health |
| Lambda + Systems Manager automation (Wells Fargo) | `src/lambda_handler.py` (triage as a Lambda) and `src/patch_scale.py` |
| Python automation for patching / scaling / maintenance (Accenture) | `src/patch_scale.py`, `scripts/` |
| Incident management and RCA from metrics, logs, events, changes | `src/log_parser.py`, `templates/rca-template.md`, `runbooks/` |
| Bash / AWS CLI automation (BNY Mellon) | `scripts/*.sh` |
| Reducing manual effort through automation (20–50% in resume roles) | The whole toolkit: one command instead of five console clicks |

## Prerequisites

- Python 3.11+, `pip install -r requirements.txt`
- AWS CLI + credentials only for the scripts that call AWS
  (`ecs_health_checker.py`, `patch_scale.py` in `--dry-run` need none).
  **Never commit credentials.**

## Quickstart

```bash
pip install -r requirements.txt
python -m pytest -v

# Triage a (simulated) incident from a JSON event
python src/incident_triage.py --event examples/cloudwatch-alarm.json

# Check an ECS service (dry-run prints what it would check)
python src/ecs_health_checker.py --cluster my-cluster --service my-service --dry-run

# Parse a log file and summarise errors by hour
python src/log_parser.py --file examples/sample.log --top 10

# Patch/scale plan (dry-run by default — nothing is changed)
python src/patch_scale.py --cluster my-cluster --service my-service --desired-count 3 --dry-run
```

## Project structure

```
src/
  incident_triage.py     Triage summary from an alarm/event payload
  lambda_handler.py      Same triage logic as an AWS Lambda handler
  ecs_health_checker.py  ECS service, task, and target-group health
  log_parser.py          Parse logs, count errors, find the first failure
  patch_scale.py         Patching / scaling plan (dry-run safe)
runbooks/
  high-error-rate.md     Runbook: error-rate alert
  ecs-service-unhealthy.md  Runbook: ECS tasks failing health checks
  high-cpu-memory.md     Runbook: CPU / memory pressure
templates/
  rca-template.md        Root-cause analysis template
scripts/
  check-all.sh           Run every check for a service in one go
  rotate-logs.sh         Archive logs older than N days
tests/                   pytest unit tests for every module
examples/                Sample alarm JSON + sample log file
.github/workflows/ci.yml  pytest + ruff on every push
```

## Safety

- All AWS-mutating scripts default to `--dry-run`. A real change
  requires an explicit `--apply` flag.
- No script writes credentials, and none hard-codes account IDs,
  ARNs, or cluster names — everything is a CLI argument.

## Scope note

This is a **portfolio demo**, built from scratch for learning and
demonstration. It is **not** production code from any former employer
(BNY Mellon, Wells Fargo, or Accenture), and it contains no employer
code, internal data, credentials, or secrets. Resource names, numbers,
and thresholds are illustrative defaults — tune them before any real use.

