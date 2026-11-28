# Runbook — High error rate

**Alert:** `HighErrorRate` — success ratio below 95% for 1 minute.
**Severity:** page (critical if 5xx rate doubled vs threshold).

## 1. Confirm
- Open the service dashboard; note when the error rate started.
- Check whether the spike is on one endpoint or all of them.

## 2. Recent changes
- Was there a deployment, config change, or scaling event at that time?
- If yes, and errors are user-facing: roll back first, investigate after.

## 3. Dependencies
- Check downstream services, the database, and ALB target health.
- A downstream failure looks like an app failure — check the dependency
  dashboard before restarting the app.

## 4. Mitigate, then fix
- Scale out temporarily if the cause is capacity.
- Apply the fix, watch the success ratio recover for 10 minutes.
- File an RCA using `templates/rca-template.md`.
