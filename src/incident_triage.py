"""Incident triage: turn an alarm/event payload into a one-page summary.

Reads a CloudWatch-style alarm JSON (or a dict) and produces a
structured triage report: severity, likely area, suggested runbook,
and the first checks to run. Pure logic — no AWS calls — so it is
testable offline and reusable as a Lambda (see lambda_handler.py).
"""
import argparse
import json
import sys
from dataclasses import dataclass


@dataclass
class Triage:
    severity: str
    service: str
    alarm: str
    likely_area: str
    runbook: str
    next_steps: list


SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}

RUNBOOKS = {
    "error-rate": "runbooks/high-error-rate.md",
    "health-check": "runbooks/ecs-service-unhealthy.md",
    "cpu-memory": "runbooks/high-cpu-memory.md",
}


def classify(event: dict) -> Triage:
    alarm = event.get("alarm_name", "unknown-alarm")
    service = event.get("service", "unknown-service")
    metric = (event.get("metric", "") or "").lower()
    value = event.get("value")
    threshold = event.get("threshold")

    if "5xx" in metric or "error" in metric:
        area, runbook = "error-rate", RUNBOOKS["error-rate"]
        severity = "critical" if (value is not None and threshold and value >= threshold * 2) else "high"
        steps = [
            "Check the service dashboard for the error-rate spike start time.",
            "Check recent deployments — did the spike start with a release?",
            "Check downstream dependencies and the ALB target health.",
            "If user-facing errors persist, consider a rollback.",
        ]
    elif "health" in metric or "target" in metric:
        area, runbook = "health-check", RUNBOOKS["health-check"]
        severity = "high"
        steps = [
            "List ECS tasks and their stopped reasons.",
            "Check task logs for the first error after start.",
            "Verify the health-check path returns 200 from inside the task.",
        ]
    elif "cpu" in metric or "memory" in metric:
        area, runbook = "cpu-memory", RUNBOOKS["cpu-memory"]
        severity = "medium"
        steps = [
            "Check whether autoscaling is keeping up or has hit max capacity.",
            "Look for a traffic spike or a runaway process in the logs.",
            "Consider a temporary scale-out while investigating.",
        ]
    else:
        area, runbook = "unknown", "runbooks/high-error-rate.md"
        severity = "medium"
        steps = ["Identify the metric and service, then pick the matching runbook."]

    return Triage(
        severity=severity,
        service=service,
        alarm=alarm,
        likely_area=area,
        runbook=runbook,
        next_steps=steps,
    )


def render(triage: Triage) -> str:
    lines = [
        f"Severity: {triage.severity}",
        f"Service:  {triage.service}",
        f"Alarm:    {triage.alarm}",
        f"Likely area: {triage.likely_area}",
        f"Runbook: {triage.runbook}",
        "",
        "Next steps:",
    ]
    lines += [f"  {i}. {step}" for i, step in enumerate(triage.next_steps, 1)]
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Triage an incident from an alarm JSON file.")
    parser.add_argument("--event", required=True, help="Path to a JSON alarm/event file.")
    args = parser.parse_args(argv)
    with open(args.event, encoding="utf-8") as fh:
        event = json.load(fh)
    print(render(classify(event)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
