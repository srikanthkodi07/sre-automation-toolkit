"""Tests for incident_triage.classify."""
from incident_triage import classify


def test_5xx_is_critical_when_doubled():
    triage = classify(
        {"alarm_name": "a", "service": "s", "metric": "HTTPCode_Target_5XX_Count", "value": 25, "threshold": 10}
    )
    assert triage.severity == "critical"
    assert triage.likely_area == "error-rate"


def test_cpu_is_medium():
    triage = classify({"alarm_name": "a", "service": "s", "metric": "CPUUtilization", "value": 90, "threshold": 80})
    assert triage.likely_area == "cpu-memory"
    assert triage.severity == "medium"
