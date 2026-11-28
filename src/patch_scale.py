"""Patching / scaling plan in the style of Systems Manager automation.

Builds a plan (list the tasks, drain one at a time, scale, verify) and
prints it. Nothing is changed unless --apply is passed, and even then
only the ECS desired-count update is performed — patching itself is
represented as the ordered plan, because real patching belongs in a
Systems Manager maintenance window, not in a demo script.
"""
import argparse
import sys


def build_plan(cluster, service, desired_count):
    return [
        f"1. Verify service {service} in cluster {cluster} is healthy before changes.",
        f"2. Set desired count to {desired_count} (rolling update, one task at a time).",
        "3. Wait for new tasks to pass ALB health checks before draining old ones.",
        "4. Verify CloudWatch: error rate and latency back to baseline.",
        "5. If errors rise, roll back to the previous task definition.",
    ]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Plan (and optionally apply) an ECS scale-out.")
    parser.add_argument("--cluster", required=True)
    parser.add_argument("--service", required=True)
    parser.add_argument("--desired-count", type=int, required=True)
    parser.add_argument("--apply", action="store_true", help="Actually update the service. Default is dry-run.")
    parser.add_argument("--dry-run", action="store_true", help="Print the plan without changing anything (the default).")
    args = parser.parse_args(argv)
    for step in build_plan(args.cluster, args.service, args.desired_count):
        print(step)
    if not args.apply:
        print("\n[dry-run] No changes made. Re-run with --apply to update the service.")
        return 0
    import boto3

    boto3.client("ecs").update_service(
        cluster=args.cluster, service=args.service, desiredCount=args.desired_count
    )
    print(f"Updated {args.service} desired count to {args.desired_count}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
