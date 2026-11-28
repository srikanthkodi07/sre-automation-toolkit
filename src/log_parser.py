"""Parse application logs and summarise them for RCA.

Finds error lines, counts them by hour and by message, and reports the
first error — usually the most useful line in a root-cause analysis.
Handles plain-text logs; the timestamp pattern is deliberately lenient
so the sample log and common app formats both parse.
"""
import argparse
import re
import sys
from collections import Counter

TIMESTAMP = re.compile(r"^(\d{4}-\d{2}-\d{2}[T ]\d{2}):\d{2}:\d{2}")
ERROR_WORDS = ("ERROR", "CRITICAL", "FATAL", "Exception", "Traceback")


def parse_lines(lines):
    errors = []
    by_hour = Counter()
    by_message = Counter()
    for line in lines:
        if not any(word in line for word in ERROR_WORDS):
            continue
        errors.append(line.rstrip("\n"))
        hour = TIMESTAMP.match(line)
        by_hour[hour.group(1) if hour else "unknown"] += 1
        # Normalise the message: strip the timestamp and the level word.
        message = re.sub(r"^\S+\s+\S+\s+", "", line).strip()
        message = re.sub(r"^(ERROR|CRITICAL|FATAL)\s+", "", message)
        by_message[message[:120]] += 1
    return {
        "total_errors": len(errors),
        "by_hour": dict(by_hour),
        "top_messages": by_message.most_common(10),
        "first_error": errors[0] if errors else None,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Summarise errors in a log file.")
    parser.add_argument("--file", required=True, help="Log file to parse.")
    parser.add_argument("--top", type=int, default=10)
    args = parser.parse_args(argv)
    with open(args.file, encoding="utf-8", errors="replace") as fh:
        summary = parse_lines(fh)
    print(f"Total errors: {summary['total_errors']}")
    print("Errors by hour:")
    for hour, count in sorted(summary["by_hour"].items()):
        print(f"  {hour}: {count}")
    print(f"Top {args.top} messages:")
    for message, count in summary["top_messages"][: args.top]:
        print(f"  {count}x  {message}")
    if summary["first_error"]:
        print(f"First error: {summary['first_error']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
