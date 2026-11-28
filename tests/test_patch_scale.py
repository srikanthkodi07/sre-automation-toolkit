"""Tests for patch_scale.build_plan."""
from patch_scale import build_plan


def test_plan_mentions_desired_count():
    plan = build_plan("c", "s", 3)
    assert any("3" in step for step in plan)
    assert len(plan) == 5
