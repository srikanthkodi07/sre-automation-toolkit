# Runbook — ECS service unhealthy

**Alert:** tasks failing health checks / tasks repeatedly stopping.

## 1. List tasks
- `aws ecs list-tasks --cluster <cluster> --service-name <service>`
- Note the stopped reason — it is usually the answer.

## 2. Read the logs
- `aws logs tail /ecs/<service> --follow` (or run
  `python src/log_parser.py --file <logfile>` on a downloaded log).
- Look at the *first* error after task start, not the last.

## 3. Common causes
- Health-check path wrong or app not listening yet (increase start period).
- Task out of memory (check the memory alarm; raise task memory).
- Image pull failure (ECR permissions / image tag).
- Port mismatch between task definition and ALB target group.

## 4. Fix and verify
- Fix the task definition, deploy, and watch tasks reach RUNNING
  and pass the ALB health check before closing the incident.
