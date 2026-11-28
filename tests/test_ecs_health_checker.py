"""Tests for ecs_health_checker.build_report."""
from ecs_health_checker import build_report


def test_healthy_when_running():
    report, healthy = build_report("c", "s", [{"lastStatus": "RUNNING"}, {"lastStatus": "RUNNING"}])
    assert healthy is True
    assert "2 running" in report


def test_unhealthy_when_stopped():
    report, healthy = build_report(
        "c", "s", [{"lastStatus": "RUNNING", "taskArn": "a"}, {"lastStatus": "STOPPED", "taskArn": "b", "stoppedReason": "OOM"}]
    )
    assert healthy is False
    assert "OOM" in report
