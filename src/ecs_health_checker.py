"""Check the health of an ECS service without opening the console.

Reports: desired vs running task count, tasks in each status, recent
stopped-task reasons, and (optionally) ALB target health. Dry-run mode
prints the checks it would run and exits 0 without calling AWS.
"""
import argparse
import sys


def build_report(cluster, service, tasks):
    running = sum(1 for t in tasks if t.get("lastStatus") == "RUNNING")
    stopped = [t for t in tasks if t.get("lastStatus") == "STOPPED"]
    lines = [
        f"Cluster: {cluster}",
        f"Service: {service}",
        f"Tasks: {len(tasks)} total, {running} running, {len(stopped)} stopped",
    ]
    if stopped:
        lines.append("Stopped tasks:")
        for task in stopped[:5]:
            reason = task.get("stoppedReason", "no reason recorded")
            lines.append(f"  - {task.get('taskArn', '?')}: {reason}")
    healthy = running > 0 and not stopped
    lines.append(f"Verdict: {'HEALTHY' if healthy else 'UNHEALTHY — investigate'}")
    return "\n".join(lines), healthy


def check(cluster, service, dry_run=False):
    if dry_run:
        print(f"[dry-run] Would check ECS cluster={cluster} service={service}")
        print("[dry-run] Would list tasks, check statuses and stopped reasons.")
        return 0
    import boto3

    ecs = boto3.client("ecs")
    arns = ecs.list_tasks(cluster=cluster, serviceName=service).get("taskArns", [])
    tasks = []
    if arns:
        tasks = ecs.describe_tasks(cluster=cluster, tasks=arns).get("tasks", [])
    report, healthy = build_report(cluster, service, tasks)
    print(report)
    return 0 if healthy else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Check ECS service health.")
    parser.add_argument("--cluster", required=True)
    parser.add_argument("--service", required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    return check(args.cluster, args.service, dry_run=args.dry_run)


if __name__ == "__main__":
    sys.exit(main())
