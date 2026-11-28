# Runbook — High CPU / memory

**Alert:** CPU above 80% for 10 minutes, or memory utilisation high.

## 1. Confirm scope
- One task or all tasks? One task points at a bad request / hot
  partition; all tasks points at traffic or a bad release.

## 2. Mitigate
- Scale out (see `src/patch_scale.py --desired-count N --apply`)
  to buy headroom while investigating.

## 3. Investigate
- Check for a traffic spike, a new expensive query, or a memory leak
  (memory climbing steadily across deploys is a leak signature).

## 4. Fix
- Fix the query / code, or right-size the task CPU and memory in
  Terraform — do not leave a temporary scale-out as the permanent fix.
