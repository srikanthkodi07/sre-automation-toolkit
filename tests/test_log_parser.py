"""Tests for log_parser.parse_lines."""
from log_parser import parse_lines


def test_counts_errors_and_first_error():
    lines = [
        "2026-11-27 09:01:12 ERROR database connection timeout after 30s\n",
        "2026-11-27 09:01:13 ERROR database connection timeout after 30s\n",
        "2026-11-27 09:02:00 INFO ok\n",
    ]
    summary = parse_lines(lines)
    assert summary["total_errors"] == 2
    assert summary["by_hour"] == {"2026-11-27 09": 2}
    assert "database connection timeout" in summary["first_error"]


def test_no_errors():
    assert parse_lines(["2026-11-27 09:00:00 INFO ok\n"])["total_errors"] == 0
