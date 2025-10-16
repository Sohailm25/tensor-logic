import pytest

from examples.transparent_analogical_reasoning import DemoConfig, SweepConfig, run_demo, run_sweep


def _confidence_lookup(entries, entity):
    for name, combined, symbolic, analogical in entries:
        if name == entity:
            return combined, symbolic, analogical
    raise AssertionError(f"Entity {entity} not found in {entries}")


def test_transparent_reasoning_baseline_and_training():
    config = DemoConfig(analogical_steps=80, analogical_learning_rate=0.05, monitor_interval=40)
    summaries = run_demo(config=config, enable_wandb=False)

    baseline_grandparent_zero = summaries["baseline"]["grandparent"][0.0]
    alice_entry = _confidence_lookup(baseline_grandparent_zero, "alice")
    assert alice_entry[0] == pytest.approx(1.0)
    assert alice_entry[1] == pytest.approx(1.0)

    baseline_cousins_zero = summaries["baseline"]["cousins"][0.0]
    charlie_entry = _confidence_lookup(baseline_cousins_zero, "charlie")
    assert charlie_entry[0] == pytest.approx(1.0)
    assert charlie_entry[1] == pytest.approx(1.0)

    trained_cousins_half = summaries["trained"]["cousins"][0.5]
    mia_entry = _confidence_lookup(trained_cousins_half, "mia")
    assert mia_entry[0] > 0.25
    assert mia_entry[1] == pytest.approx(0.0)

    trained_goal_cousins = summaries["goal_analysis"]["trained"]["cousins"][0.5]
    mia_goal = next(row for row in trained_goal_cousins if row[0] == "mia")
    assert mia_goal[2] > 0.25
    assert mia_goal[4] > 0.55


def test_transparent_reasoning_wandb_offline(monkeypatch):
    monkeypatch.setenv("WANDB_MODE", "offline")
    config = DemoConfig(analogical_steps=20, analogical_learning_rate=0.02, monitor_interval=10)
    summaries = run_demo(config=config, enable_wandb=True)
    assert "baseline" in summaries
    assert "trained" in summaries


def test_transparent_reasoning_sweep_smoke():
    base_config = DemoConfig(analogical_steps=40, analogical_learning_rate=0.05, monitor_interval=20)
    sweep = SweepConfig(step_options=(40,), learning_rates=(0.05,), passes_per_combo=2)
    results = run_sweep(base_config=base_config, sweep=sweep, enable_wandb=False, print_progress=False)
    assert len(results["passes"]) == 2
    assert len(results["aggregate"]) == 1
