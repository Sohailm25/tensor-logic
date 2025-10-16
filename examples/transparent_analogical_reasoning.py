"""Transparent analogical reasoning demo combining tensor logic and embeddings.

This script runs the PRD highlight end-to-end, producing:
- Baseline vs trained query results at multiple temperatures
- Per-answer rule traces and nearest analogical neighbours
- Confidence deltas after training
- Rich tables logged to Weights & Biases (and Weave-friendly records)
"""

from __future__ import annotations

import argparse
import math
from collections import defaultdict
from contextlib import nullcontext
from dataclasses import dataclass, replace
from statistics import fmean, pstdev
from typing import Any, Dict, Iterable, List, Sequence, Tuple

try:  # Optional plotting for the reasoning figure
    import matplotlib.pyplot as plt
except ModuleNotFoundError:  # pragma: no cover
    plt = None  # type: ignore
import numpy as np

from tensor_logic import (
    QueryAnswer,
    QueryResult,
    RuleTrace,
    TransparentAnalogicalReasoner,
    build_family_reasoner,
)
from tensor_logic.integrations.wandb import to_histogram, wandb_logging

try:  # WandB + Weave integration
    import wandb as _wandb
except ModuleNotFoundError:  # pragma: no cover
    _wandb = None


@dataclass(frozen=True)
class AnalogicalGoal:
    """Expectation for a specific candidate in a query result."""

    candidate: str
    goal_type: str  # one of {"ground_truth", "lift", "suppress"}
    rationale: str


@dataclass(frozen=True)
class ProbeSpec:
    """Query configuration plus the analogical goals we want to track."""

    name: str
    predicate: str
    axis: str
    entity: str
    question: str
    analogical_goals: Tuple[AnalogicalGoal, ...]


DEFAULT_PROBES: Tuple[ProbeSpec, ...] = (
    ProbeSpec(
        name="grandparent",
        predicate="Grandparent",
        axis="grandchild",
        entity="charlie",
        question="Who is Charlie's grandparent?",
        analogical_goals=(
            AnalogicalGoal("alice", "ground_truth", "Alice→Bob→Charlie is a proven grandparent chain."),
            AnalogicalGoal("diana", "suppress", "Descendants should stay low at T=0."),
            AnalogicalGoal("eve", "lift", "Eve mirrors Alice's pattern via Frank and George."),
            AnalogicalGoal("frank", "lift", "Two-hop analogy from Eve's branch strengthens Frank."),
        ),
    ),
    ProbeSpec(
        name="descendants",
        predicate="Ancestor",
        axis="ancestor",
        entity="bob",
        question="Who are Bob's descendants?",
        analogical_goals=(
            AnalogicalGoal("charlie", "ground_truth", "Direct child of Bob."),
            AnalogicalGoal("diana", "ground_truth", "Direct child of Bob."),
            AnalogicalGoal("ian", "lift", "Analogy through sibling Hannah's branch."),
            AnalogicalGoal("mia", "lift", "Eve→Frank branch extends recall at higher T."),
            AnalogicalGoal("alice", "suppress", "Ancestors must remain low in descendant queries."),
        ),
    ),
    ProbeSpec(
        name="siblings",
        predicate="Sibling",
        axis="sibling",
        entity="charlie",
        question="Who are Charlie's siblings?",
        analogical_goals=(
            AnalogicalGoal("diana", "ground_truth", "Shared parent Bob certifies the sibling relation."),
            AnalogicalGoal("ian", "lift", "Analogy to Hannah's children via cross-branch pattern."),
            AnalogicalGoal("mia", "lift", "Transfer sibling template from Eve→Frank lineage."),
            AnalogicalGoal("bob", "suppress", "Parents are filtered by the NotEqual constraint."),
        ),
    ),
    ProbeSpec(
        name="aunts",
        predicate="Aunt",
        axis="niece",
        entity="charlie",
        question="Who are Charlie's aunts?",
        analogical_goals=(
            AnalogicalGoal("hannah", "ground_truth", "Sister of Bob with parental evidence for Charlie's cousins."),
            AnalogicalGoal("lena", "lift", "Eve's branch provides a structurally similar aunt figure."),
            AnalogicalGoal("eve", "lift", "Cross-family sister fact mirrors the aunt rule."),
            AnalogicalGoal("bob", "suppress", "Parents should not appear as aunts."),
        ),
    ),
    ProbeSpec(
        name="uncles",
        predicate="Uncle",
        axis="nibling",
        entity="ian",
        question="Who are Ian's uncles?",
        analogical_goals=(
            AnalogicalGoal("bob", "ground_truth", "Brother of Hannah; parent of Ian's cousins."),
            AnalogicalGoal("frank", "lift", "Brother relationship in Eve's branch projects onto Ian."),
            AnalogicalGoal("kevin", "lift", "Paula's branch offers an analogical uncle template."),
            AnalogicalGoal("alice", "suppress", "Grandparents should remain zero-confidence here."),
        ),
    ),
    ProbeSpec(
        name="cousins",
        predicate="Cousin",
        axis="relative",
        entity="ian",
        question="Who are Ian's cousins?",
        analogical_goals=(
            AnalogicalGoal("charlie", "ground_truth", "Parents Bob and Hannah are siblings."),
            AnalogicalGoal("diana", "ground_truth", "Shares Bob as parent with the same sibling structure."),
            AnalogicalGoal("mia", "lift", "Frank and Lena mirror the sibling-parent pattern."),
            AnalogicalGoal("nora", "lift", "Second cousin-style match from Eve's branch."),
            AnalogicalGoal("oliver", "suppress", "Paula's branch should not surface without evidence."),
        ),
    ),
    ProbeSpec(
        name="inlaws",
        predicate="InLaw",
        axis="relation",
        entity="bob",
        question="Who are Bob's in-laws?",
        analogical_goals=(
            AnalogicalGoal("frank", "ground_truth", "Frank marries Hannah, Bob's sister."),
            AnalogicalGoal("alice", "lift", "Alice's partnership with Paula mirrors in-law structure."),
            AnalogicalGoal("kevin", "lift", "Marriage into Bob's branch supplies an analogical lift."),
            AnalogicalGoal("nora", "suppress", "Younger generation should remain low."),
        ),
    ),
    ProbeSpec(
        name="mentors",
        predicate="Mentor",
        axis="mentee",
        entity="nora",
        question="Who mentors Nora?",
        analogical_goals=(
            AnalogicalGoal("frank", "ground_truth", "Explicit mentorship record."),
            AnalogicalGoal("alice", "lift", "Cross-family mentorship through shared collaborators."),
            AnalogicalGoal("hannah", "lift", "Caregiver analogue extending from Alice's branch."),
            AnalogicalGoal("bob", "suppress", "No mentorship link recorded to Bob."),
        ),
    ),
    ProbeSpec(
        name="collaborators",
        predicate="WorksWith",
        axis="teammate",
        entity="alice",
        question="Who collaborates with Alice?",
        analogical_goals=(
            AnalogicalGoal("eve", "ground_truth", "Documented co-project partner."),
            AnalogicalGoal("paula", "ground_truth", "Leadership collaboration with Paula."),
            AnalogicalGoal("frank", "lift", "Mentor relationships induce analogical collaboration."),
            AnalogicalGoal("charlie", "suppress", "Direct descendants should not surface here."),
        ),
    ),
)


@dataclass
class DemoConfig:
    temperatures: Tuple[float, ...] = (0.0, 0.5, 1.0)
    analogical_steps: int = 240
    analogical_learning_rate: float = 0.05
    learning_rate_decay: float = 0.0
    monitor_temperatures: Tuple[float, ...] = (0.5, 1.0)
    monitor_interval: int = 12
    display_top_k: int = 5
    probes: Tuple[ProbeSpec, ...] = DEFAULT_PROBES
    reasoner_seed: int = 13
    wandb_project: str = "tensor-logic"
    wandb_run_name: str = "transparent_analogical_reasoning"


@dataclass
class SweepConfig:
    """Grid over training steps and learning rates."""

    step_options: Tuple[int, ...] = (120, 180, 240, 360, 480)
    learning_rates: Tuple[float, ...] = (0.03, 0.04, 0.05, 0.06, 0.08)
    passes_per_combo: int = 10
    wandb_project: str | None = None
    run_name: str | None = None


def _family_supervision() -> List[Tuple[str, str, str, float]]:
    """Supervision covering positive and negative kinship tuples."""

    return [
        ("Grandparent", "alice", "charlie", 1.0),
        ("Grandparent", "alice", "diana", 1.0),
        ("Grandparent", "eve", "george", 1.0),
        ("Grandparent", "eve", "mia", 1.0),
        ("Grandparent", "paula", "oliver", 1.0),
        ("Grandparent", "alice", "mia", 0.0),
        ("Grandparent", "eve", "charlie", 0.0),
        ("Grandparent", "frank", "nora", 0.0),
        ("Ancestor", "alice", "ian", 1.0),
        ("Ancestor", "alice", "charlie", 1.0),
        ("Ancestor", "eve", "nora", 1.0),
        ("Ancestor", "paula", "oliver", 1.0),
        ("Ancestor", "hannah", "julia", 1.0),
        ("Ancestor", "charlie", "alice", 0.0),
        ("Ancestor", "diana", "alice", 0.0),
        ("Ancestor", "george", "eve", 0.0),
        ("Aunt", "hannah", "charlie", 1.0),
        ("Aunt", "lena", "george", 1.0),
        ("Aunt", "hannah", "mia", 0.0),
        ("Aunt", "lena", "charlie", 0.0),
        ("Uncle", "bob", "ian", 1.0),
        ("Uncle", "frank", "nora", 1.0),
        ("Uncle", "bob", "nora", 0.0),
        ("Uncle", "kevin", "charlie", 0.0),
        ("Sibling", "charlie", "diana", 1.0),
        ("Sibling", "diana", "charlie", 1.0),
        ("Sibling", "bob", "hannah", 1.0),
        ("Sibling", "hannah", "bob", 1.0),
        ("Sibling", "frank", "lena", 1.0),
        ("Sibling", "lena", "frank", 1.0),
        ("Sibling", "george", "mia", 1.0),
        ("Sibling", "mia", "george", 1.0),
        ("Sibling", "ian", "julia", 1.0),
        ("Sibling", "julia", "ian", 1.0),
        ("Sibling", "kevin", "oliver", 1.0),
        ("Sibling", "oliver", "kevin", 1.0),
        ("Cousin", "charlie", "ian", 1.0),
        ("Cousin", "diana", "ian", 1.0),
        ("Cousin", "mia", "nora", 1.0),
        ("Cousin", "ian", "mia", 1.0),
        ("Cousin", "charlie", "nora", 0.0),
        ("Cousin", "nora", "ian", 0.0),
        ("Cousin", "lena", "ian", 0.0),
        ("Cousin", "hannah", "ian", 0.0),
        ("Cousin", "oliver", "charlie", 0.0),
        ("Cousin", "bob", "ian", 0.0),
        ("Cousin", "julia", "ian", 0.0),
        ("InLaw", "frank", "bob", 1.0),
        ("InLaw", "alice", "hannah", 1.0),
        ("InLaw", "kevin", "bob", 0.0),
        ("InLaw", "frank", "eve", 0.0),
        ("Ancestor", "bob", "charlie", 1.0),
        ("Ancestor", "bob", "diana", 1.0),
        ("Ancestor", "bob", "alice", 0.0),
        ("Mentor", "alice", "frank", 1.0),
        ("Mentor", "alice", "lena", 1.0),
        ("Mentor", "frank", "nora", 1.0),
        ("Mentor", "paula", "diana", 1.0),
        ("Mentor", "alice", "charlie", 0.0),
        ("Mentor", "hannah", "charlie", 0.0),
        ("WorksWith", "alice", "eve", 1.0),
        ("WorksWith", "alice", "paula", 1.0),
        ("WorksWith", "frank", "kevin", 1.0),
        ("WorksWith", "hannah", "lena", 1.0),
        ("WorksWith", "charlie", "ian", 0.0),
        ("WorksWith", "nora", "diana", 0.0),
    ]


def _run_queries(
    reasoner: TransparentAnalogicalReasoner,
    probes: Sequence[ProbeSpec],
    temperatures: Sequence[float],
    *,
    top_k: int,
) -> Dict[str, Dict[float, QueryResult]]:
    results: Dict[str, Dict[float, QueryResult]] = {probe.name: {} for probe in probes}
    for temp in temperatures:
        reasoner.set_temperature(temp)
        for probe in probes:
            results[probe.name][temp] = reasoner.query(
                probe.predicate,
                (probe.axis, probe.entity),
                top_k=top_k,
            )
    return results


def _render_reasoning_plot(initial: QueryResult, mixed: QueryResult):  # pragma: no cover - plotting is optional
    if plt is None:
        raise RuntimeError("matplotlib is required to render the reasoning plot")
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    axes[0].set_title("Deductive Trace (T=0)")
    axes[0].axis("off")

    nodes = {
        "alice": (0.1, 0.8),
        "bob": (0.5, 0.5),
        "charlie": (0.9, 0.2),
    }
    axes[0].scatter([nodes[n][0] for n in nodes], [nodes[n][1] for n in nodes], s=300, c="#4C72B0")
    for name, (x, y) in nodes.items():
        axes[0].text(x, y + 0.08, name.title(), ha="center", va="bottom", fontsize=11)
    axes[0].annotate("", xy=nodes["bob"], xytext=nodes["alice"], arrowprops=dict(arrowstyle="->", lw=2))
    axes[0].annotate("", xy=nodes["charlie"], xytext=nodes["bob"], arrowprops=dict(arrowstyle="->", lw=2))
    axes[0].text(0.3, 0.65, "Parent", fontsize=10, color="#2B8CBE")
    axes[0].text(0.7, 0.35, "Parent", fontsize=10, color="#2B8CBE")
    axes[0].text(0.5, 0.8, "Rule: Grandparent(x,z)", ha="center", fontsize=10)

    axes[1].set_title("Hybrid Confidence (T=0.5)")
    answers = mixed.answers[:3]
    labels = [answer.entity.title() for answer in answers]
    symbolic = [answer.symbolic_confidence for answer in answers]
    analogical = [answer.analogical_confidence for answer in answers]
    indices = np.arange(len(labels))
    axes[1].bar(indices - 0.15, symbolic, width=0.3, label="Symbolic", color="#4C72B0")
    axes[1].bar(indices + 0.15, analogical, width=0.3, label="Analogical", color="#DD8452")
    axes[1].set_xticks(indices)
    axes[1].set_xticklabels(labels)
    axes[1].set_ylim(0.0, 1.05)
    axes[1].legend()
    axes[1].set_ylabel("Confidence")
    fig.tight_layout()
    return fig


def _result_summary(result: QueryResult, *, limit: int | None = None) -> List[Tuple[str, float, float, float]]:
    answers = result.answers if limit is None else result.answers[:limit]
    return [
        (
            answer.entity,
            round(answer.confidence, 3),
            round(answer.symbolic_confidence, 3),
            round(answer.analogical_confidence, 3),
        )
        for answer in answers
    ]


def _result_delta(baseline: QueryResult, trained: QueryResult, *, limit: int | None = None) -> List[Tuple[str, float]]:
    base_map = {answer.entity: answer.confidence for answer in baseline.answers}
    deltas: List[Tuple[str, float]] = []
    answers = trained.answers if limit is None else trained.answers[:limit]
    for answer in answers:
        prior = base_map.get(answer.entity, 0.0)
        deltas.append((answer.entity, round(answer.confidence - prior, 3)))
    return deltas


def _ground_truth_for_probe(
    reasoner: TransparentAnalogicalReasoner,
    probe: ProbeSpec,
) -> List[str]:
    axes = reasoner.relation_axes[probe.predicate]
    axis_map = reasoner.axis_aliases.get(probe.predicate, {})
    actual_axis = axis_map.get(probe.axis, probe.axis)
    tensor = reasoner.store.get(probe.predicate).data
    known_idx = reasoner.entity_index[probe.entity]
    if axes.index(actual_axis) == 0:
        slice_values = tensor[known_idx, :]
    else:
        slice_values = tensor[:, known_idx]
    return [reasoner.entities[idx] for idx, value in enumerate(slice_values) if value]


def _goal_rows(result: QueryResult, goals: Sequence[AnalogicalGoal]) -> List[Tuple[str, str, float, float, float, str]]:
    answer_map = {answer.entity: answer for answer in result.answers}
    rows: List[Tuple[str, str, float, float, float, str]] = []
    for goal in goals:
        answer = answer_map.get(goal.candidate)
        if answer is None:
            rows.append((goal.candidate, goal.goal_type, 0.0, 0.0, 0.0, goal.rationale))
        else:
            rows.append(
                (
                    answer.entity,
                    goal.goal_type,
                    round(answer.confidence, 3),
                    round(answer.symbolic_confidence, 3),
                    round(answer.analogical_confidence, 3),
                    goal.rationale,
                )
            )
    return rows


def _collect_goal_analysis(
    dataset: Dict[str, Dict[float, QueryResult]],
    probes: Sequence[ProbeSpec],
) -> Dict[str, Dict[float, List[Tuple[str, str, float, float, float, str]]]]:
    analysis: Dict[str, Dict[float, List[Tuple[str, str, float, float, float, str]]]] = {}
    for probe in probes:
        per_temp: Dict[float, List[Tuple[str, str, float, float, float, str]]] = {}
        for temperature, result in dataset[probe.name].items():
            per_temp[temperature] = _goal_rows(result, probe.analogical_goals)
        analysis[probe.name] = per_temp
    return analysis


def _lookup_goal_row(
    goal_data: Dict[str, Dict[float, List[Tuple[str, str, float, float, float, str]]]],
    probe_name: str,
    temperature: float,
    candidate: str,
) -> Tuple[str, str, float, float, float, str] | None:
    temp_map = goal_data.get(probe_name, {})
    rows = temp_map.get(float(temperature))
    if not rows:
        return None
    for row in rows:
        if row[0] == candidate:
            return row
    return None


def _add_goal_metrics(
    store: Dict[str, float | int | str],
    goal_data: Dict[str, Dict[float, List[Tuple[str, str, float, float, float, str]]]],
    probe_name: str,
    temperature: float,
    candidate: str,
    prefix: str,
) -> None:
    row = _lookup_goal_row(goal_data, probe_name, temperature, candidate)
    if row is None:
        store[f"{prefix}_combined"] = float("nan")
        store[f"{prefix}_symbolic"] = float("nan")
        store[f"{prefix}_analogical"] = float("nan")
        return
    _, _, combined, symbolic, analogical, _ = row
    store[f"{prefix}_combined"] = float(combined)
    store[f"{prefix}_symbolic"] = float(symbolic)
    store[f"{prefix}_analogical"] = float(analogical)


def _extract_key_metrics(
    summaries: Dict[str, Any],
    steps: int,
    learning_rate: float,
    pass_index: int,
    seed: int,
) -> Dict[str, float | int | str]:
    metrics: Dict[str, float | int | str] = {
        "combo": f"steps={steps}_lr={learning_rate:.3f}",
        "steps": steps,
        "learning_rate": learning_rate,
        "pass_index": pass_index,
        "seed": seed,
    }
    losses = summaries.get("losses") or []
    if losses:
        metrics["loss_final"] = float(losses[-1])
        metrics["loss_min"] = float(min(losses))
    else:
        metrics["loss_final"] = float("nan")
        metrics["loss_min"] = float("nan")

    goal_analysis = summaries.get("goal_analysis", {})
    trained_goal = goal_analysis.get("trained", {})
    baseline_goal = goal_analysis.get("baseline", {})

    _add_goal_metrics(metrics, baseline_goal, "grandparent", 0.0, "alice", "baseline_gp_alice_T0.0")
    _add_goal_metrics(metrics, trained_goal, "grandparent", 0.0, "alice", "trained_gp_alice_T0.0")
    _add_goal_metrics(metrics, trained_goal, "grandparent", 0.5, "eve", "trained_gp_eve_T0.5")
    _add_goal_metrics(metrics, trained_goal, "grandparent", 0.5, "frank", "trained_gp_frank_T0.5")
    _add_goal_metrics(metrics, trained_goal, "descendants", 0.5, "ian", "trained_desc_ian_T0.5")
    _add_goal_metrics(metrics, trained_goal, "descendants", 1.0, "mia", "trained_desc_mia_T1.0")
    _add_goal_metrics(metrics, trained_goal, "siblings", 0.5, "ian", "trained_sib_ian_T0.5")
    _add_goal_metrics(metrics, trained_goal, "aunts", 0.5, "lena", "trained_aunt_lena_T0.5")
    _add_goal_metrics(metrics, trained_goal, "uncles", 0.5, "frank", "trained_uncle_frank_T0.5")
    _add_goal_metrics(metrics, trained_goal, "cousins", 0.5, "charlie", "trained_cousin_charlie_T0.5")
    _add_goal_metrics(metrics, trained_goal, "cousins", 0.5, "mia", "trained_cousin_mia_T0.5")
    _add_goal_metrics(metrics, trained_goal, "inlaws", 0.5, "frank", "trained_inlaw_frank_T0.5")
    _add_goal_metrics(metrics, trained_goal, "mentors", 0.5, "alice", "trained_mentor_alice_T0.5")
    _add_goal_metrics(metrics, trained_goal, "collaborators", 0.5, "frank", "trained_collab_frank_T0.5")

    return metrics


def _aggregate_metrics(
    rows: Sequence[Dict[str, float | int | str]],
    steps: int,
    learning_rate: float,
) -> Dict[str, float | int | str]:
    summary: Dict[str, float | int | str] = {
        "combo": f"steps={steps}_lr={learning_rate:.3f}",
        "steps": steps,
        "learning_rate": learning_rate,
        "passes": len(rows),
    }
    if not rows:
        return summary
    metric_keys = [
        key
        for key in rows[0].keys()
        if key not in {"combo", "steps", "learning_rate", "pass_index", "seed"}
    ]
    for key in metric_keys:
        values: List[float] = []
        for row in rows:
            value = row.get(key)
            if isinstance(value, (int, float)):
                numeric = float(value)
                if math.isnan(numeric):
                    continue
                values.append(numeric)
        if not values:
            summary[f"{key}_mean"] = float("nan")
            summary[f"{key}_std"] = float("nan")
            continue
        summary[f"{key}_mean"] = float(fmean(values))
        summary[f"{key}_std"] = float(pstdev(values)) if len(values) > 1 else 0.0
    return summary


def run_sweep(
    base_config: DemoConfig = DemoConfig(),
    sweep: SweepConfig = SweepConfig(),
    *,
    enable_wandb: bool = True,
    print_progress: bool = True,
) -> Dict[str, List[Dict[str, float | int | str]]]:
    """Execute multiple training configurations and aggregate their metrics."""

    project = sweep.wandb_project or base_config.wandb_project
    run_name = sweep.run_name or f"{base_config.wandb_run_name}_sweep"
    run_config = {
        "project": project,
        "task": "transparent_analogical_reasoning_sweep",
        "temperatures": base_config.temperatures,
        "step_grid": sweep.step_options,
        "learning_rate_grid": sweep.learning_rates,
        "passes_per_combo": sweep.passes_per_combo,
    }

    context = wandb_logging(run_config, run_name=run_name) if enable_wandb else nullcontext(None)

    pass_rows: List[Dict[str, float | int | str]] = []
    aggregate_rows: List[Dict[str, float | int | str]] = []
    metrics_by_combo: Dict[str, List[Dict[str, float | int | str]]] = defaultdict(list)

    with context as run:
        for steps in sweep.step_options:
            for learning_rate in sweep.learning_rates:
                combo_key = f"steps={steps}_lr={learning_rate:.3f}"
                if print_progress:
                    print(f"\n=== Sweep combo {combo_key} ===")
                for pass_index in range(sweep.passes_per_combo):
                    seed_offset = pass_index + steps * 17 + int(round(learning_rate * 1000))
                    combo_config = replace(
                        base_config,
                        analogical_steps=steps,
                        analogical_learning_rate=learning_rate,
                        reasoner_seed=base_config.reasoner_seed + seed_offset,
                        wandb_run_name=f"{run_name}_steps{steps}_lr{str(learning_rate).replace('.', 'p')}_pass{pass_index}",
                    )
                    summaries = run_demo(config=combo_config, enable_wandb=False)
                    metrics = _extract_key_metrics(
                        summaries,
                        steps,
                        learning_rate,
                        pass_index,
                        combo_config.reasoner_seed,
                    )
                    metrics_by_combo[combo_key].append(metrics)
                    pass_rows.append(metrics)
                    if print_progress:
                        loss_val = metrics.get("loss_final", float("nan"))
                        eve_val = metrics.get("trained_gp_eve_T0.5_combined", float("nan"))
                        print(f"  pass {pass_index:02d}: loss_final={loss_val:.4f} Eve@0.5={eve_val:.3f}")
                combo_summary = _aggregate_metrics(metrics_by_combo[combo_key], steps, learning_rate)
                aggregate_rows.append(combo_summary)
                if print_progress:
                    loss_mean = combo_summary.get("loss_final_mean", float("nan"))
                    eve_mean = combo_summary.get("trained_gp_eve_T0.5_combined_mean", float("nan"))
                    print(f"  aggregate: loss_mean={loss_mean:.4f}, Eve@0.5_mean={eve_mean:.3f}")

        def _safe(value: object) -> object:
            if isinstance(value, float) and math.isnan(value):
                return None
            return value

        if run is not None and _wandb is not None and pass_rows:
            pass_columns = sorted(pass_rows[0].keys())
            pass_table = _wandb.Table(
                columns=pass_columns,
                data=[
                    [_safe(row.get(col, float("nan"))) for col in pass_columns] for row in pass_rows
                ],
            )
            run.log({"sweep/pass_table": pass_table})

        if run is not None and _wandb is not None and aggregate_rows:
            aggregate_columns = sorted(aggregate_rows[0].keys())
            aggregate_table = _wandb.Table(
                columns=aggregate_columns,
                data=[
                    [_safe(row.get(col, float("nan"))) for col in aggregate_columns] for row in aggregate_rows
                ],
            )
            run.log({"sweep/aggregate_table": aggregate_table})

            chart_metrics = [
                ("trained_gp_eve_T0.5_combined_mean", "Grandparent Eve @ T=0.5 (combined)"),
                ("trained_gp_frank_T0.5_combined_mean", "Grandparent Frank @ T=0.5 (combined)"),
                ("trained_desc_ian_T0.5_combined_mean", "Descendant Ian @ T=0.5 (combined)"),
                ("trained_cousin_charlie_T0.5_combined_mean", "Cousin Charlie @ T=0.5 (combined)"),
                ("trained_cousin_mia_T0.5_combined_mean", "Cousin Mia @ T=0.5 (combined)"),
                ("trained_uncle_frank_T0.5_combined_mean", "Uncle Frank @ T=0.5 (combined)"),
                ("trained_inlaw_frank_T0.5_combined_mean", "In-law Frank @ T=0.5 (combined)"),
                ("trained_mentor_alice_T0.5_combined_mean", "Mentor Alice @ T=0.5 (combined)"),
                ("trained_collab_frank_T0.5_combined_mean", "Collaborator Frank @ T=0.5 (combined)"),
                ("loss_final_mean", "Final loss"),
            ]
            for metric_key, title in chart_metrics:
                metric_table = _wandb.Table(
                    columns=["combo", "value"],
                    data=[
                        [row["combo"], _safe(row.get(metric_key, float("nan")))] for row in aggregate_rows
                    ],
                )
                run.log({f"sweep/charts/{metric_key}": _wandb.plot.bar(metric_table, "combo", "value", title=title)})

    return {"passes": pass_rows, "aggregate": aggregate_rows}


def _print_ground_truth(
    ground_truth: Dict[str, List[str]],
    probes: Sequence[ProbeSpec],
) -> None:
    print("\nSymbolic ground truth (T=0):")
    for probe in probes:
        facts = ground_truth.get(probe.name, [])
        rendered = ", ".join(facts) if facts else "∅"
        print(f"  {probe.question} -> {rendered}")


def _print_goal_table(
    probe: ProbeSpec,
    temperature: float,
    baseline_rows: List[Tuple[str, str, float, float, float, str]],
    trained_rows: List[Tuple[str, str, float, float, float, str]],
) -> None:
    baseline_map = {row[0]: row for row in baseline_rows}
    trained_map = {row[0]: row for row in trained_rows}
    print(f"\nGoal-focused comparison for {probe.name} at T={temperature:.1f}")
    header = (
        f"{'Candidate':>12}  {'Type':>12}  {'Baseline':>10}  {'Trained':>10}  {'ΔCombined':>10}  {'ΔAnalog':>9}  {'Rationale'}"
    )
    print(header)
    print("-" * len(header))
    for goal in probe.analogical_goals:
        base = baseline_map.get(goal.candidate, (goal.candidate, goal.goal_type, 0.0, 0.0, 0.0, goal.rationale))
        trained = trained_map.get(goal.candidate, (goal.candidate, goal.goal_type, 0.0, 0.0, 0.0, goal.rationale))
        base_comb, trained_comb = base[2], trained[2]
        base_analog, trained_analog = base[4], trained[4]
        delta_comb = trained_comb - base_comb
        delta_analog = trained_analog - base_analog
        print(
            f"{goal.candidate:>12}  {goal.goal_type:>12}  {base_comb:10.3f}  {trained_comb:10.3f}"
            f"  {delta_comb:10.3f}  {delta_analog:9.3f}  {goal.rationale}"
        )


def _collect_monitor_metrics(
    reasoner: TransparentAnalogicalReasoner,
    probes: Sequence[ProbeSpec],
    temperatures: Sequence[float],
) -> Dict[float, List[Dict[str, float | str]]]:
    current_temp = reasoner.temperature
    metrics: Dict[float, List[Dict[str, float | str]]] = {}
    try:
        for temperature in temperatures:
            reasoner.set_temperature(temperature)
            rows: List[Dict[str, float | str]] = []
            for probe in probes:
                result = reasoner.query(
                    probe.predicate,
                    (probe.axis, probe.entity),
                    top_k=len(reasoner.entities),
                )
                answer_map = {answer.entity: answer for answer in result.answers}
                for goal in probe.analogical_goals:
                    answer = answer_map.get(goal.candidate)
                    if answer is None:
                        rows.append(
                            {
                                "probe": probe.name,
                                "candidate": goal.candidate,
                                "goal_type": goal.goal_type,
                                "combined": 0.0,
                                "symbolic": 0.0,
                                "analogical": 0.0,
                            }
                        )
                        continue
                    rows.append(
                        {
                            "probe": probe.name,
                            "candidate": goal.candidate,
                            "goal_type": goal.goal_type,
                            "combined": float(answer.confidence),
                            "symbolic": float(answer.symbolic_confidence),
                            "analogical": float(answer.analogical_confidence),
                        }
                    )
            metrics[float(temperature)] = rows
    finally:
        reasoner.set_temperature(current_temp)
    return metrics


def _format_trace(trace: RuleTrace) -> str:
    if not trace.bindings:
        return trace.rule_name
    binding = trace.bindings[0]
    formatted = ", ".join(f"{k}={v}" for k, v in binding.items())
    return f"{trace.rule_name} ({formatted})"


def _trace_summary(answer: QueryAnswer) -> str:
    if not answer.rule_traces:
        return "—"
    return " | ".join(_format_trace(trace) for trace in answer.rule_traces)


def _analogical_summary(answer: QueryAnswer) -> str:
    if not answer.analogical_sources:
        return "—"
    return ", ".join(
        f"{src.source_head}->{src.source_tail} ({src.similarity:.2f})"
        for src in answer.analogical_sources
    )


def _print_reasoning(label: str, result: QueryResult, limit: int = 3) -> None:
    print(f"\n{label}")
    for answer in result.answers[:limit]:
        print(f"  Candidate: {answer.entity}")
        print(
            f"    confidence={answer.confidence:.3f}"
            f" (symbolic={answer.symbolic_confidence:.3f}, analogical={answer.analogical_confidence:.3f})"
        )
        print(f"    rule trace: {_trace_summary(answer)}")
        print(f"    analogical sources: {_analogical_summary(answer)}")


def _print_comparison_table(
    query: str,
    temperature: float,
    baseline_result: QueryResult,
    trained_result: QueryResult,
    top_k: int = 5,
) -> None:
    print(f"\nComparison for {query} at T={temperature:.1f}")
    header = (
        f"{'Entity':>12}  {'Baseline':>12}  {'Trained':>12}  {'ΔCombined':>10}  {'ΔAnalog':>10}"
    )
    print(header)
    print("-" * len(header))
    baseline_map = {ans.entity: ans for ans in baseline_result.answers[:top_k]}
    trained_map = {ans.entity: ans for ans in trained_result.answers[:top_k]}
    entities: List[str] = []
    entities.extend(trained_map.keys())
    for entity in baseline_map:
        if entity not in entities:
            entities.append(entity)
    for entity in entities:
        base = baseline_map.get(entity)
        train = trained_map.get(entity)
        base_comb = base.confidence if base else 0.0
        train_comb = train.confidence if train else 0.0
        base_analog = base.analogical_confidence if base else 0.0
        train_analog = train.analogical_confidence if train else 0.0
        print(
            f"{entity:>12}  {base_comb:12.3f}  {train_comb:12.3f}"
            f"  {train_comb - base_comb:10.3f}  {train_analog - base_analog:10.3f}"
        )


def _wandb_log_snapshot(
    run: "_wandb.sdk.wandb_run.Run",
    phase: str,
    query: str,
    temperature: float,
    result: QueryResult,
) -> None:
    table = _wandb.Table(
        columns=[
            "entity",
            "combined",
            "symbolic",
            "analogical",
            "rule_trace",
            "analogical_sources",
        ],
        data=[
            [
                ans.entity,
                ans.confidence,
                ans.symbolic_confidence,
                ans.analogical_confidence,
                _trace_summary(ans),
                _analogical_summary(ans),
            ]
            for ans in result.answers
        ],
    )
    weave_rows = [
        {
            "run_phase": phase,
            "query": query,
            "temperature": float(temperature),
            "entity": ans.entity,
            "confidence": float(ans.confidence),
            "symbolic_confidence": float(ans.symbolic_confidence),
            "analogical_confidence": float(ans.analogical_confidence),
            "rule_trace": _trace_summary(ans),
            "analogical_sources": _analogical_summary(ans),
        }
        for ans in result.answers
    ]
    run.log(
        {
            f"{phase}/{query}/T={temperature}": table,
            "weave/query_snapshot": weave_rows,
        }
    )


def _wandb_log_delta(
    run: "_wandb.sdk.wandb_run.Run",
    query: str,
    temperature: float,
    deltas: Iterable[Tuple[str, float]],
) -> None:
    deltas_list = list(deltas)
    run.log(
        {
            f"delta/{query}/T={temperature}": {
                "columns": ["entity", "delta"],
                "data": deltas_list,
            },
            "weave/confidence_delta": [
                {
                    "run_phase": "trained",
                    "query": query,
                    "temperature": float(temperature),
                    "entity": entity,
                    "delta": float(delta),
                }
                for entity, delta in deltas_list
            ],
        }
    )

def _wandb_log_comparison(
    run: "_wandb.sdk.wandb_run.Run",
    query: str,
    temperature: float,
    baseline_result: QueryResult,
    trained_result: QueryResult,
) -> None:
    comparison_rows = [
        [
            "baseline",
            ans.entity,
            ans.confidence,
            ans.symbolic_confidence,
            ans.analogical_confidence,
        ]
        for ans in baseline_result.answers
    ] + [
        [
            "trained",
            ans.entity,
            ans.confidence,
            ans.symbolic_confidence,
            ans.analogical_confidence,
        ]
        for ans in trained_result.answers
    ]
    comparison_table = _wandb.Table(
        columns=["phase", "entity", "combined", "symbolic", "analogical"],
        data=comparison_rows,
    )
    run.log({f"comparison/{query}/T={temperature}": comparison_table})

    baseline_bar = _wandb.Table(
        columns=["entity", "confidence"],
        data=[[ans.entity, ans.confidence] for ans in baseline_result.answers],
    )
    trained_bar = _wandb.Table(
        columns=["entity", "confidence"],
        data=[[ans.entity, ans.confidence] for ans in trained_result.answers],
    )
    run.log(
        {
            f"charts/baseline/{query}/T={temperature}": _wandb.plot.bar(
                baseline_bar,
                "entity",
                "confidence",
                title=f"Baseline {query} at T={temperature}",
            ),
            f"charts/trained/{query}/T={temperature}": _wandb.plot.bar(
                trained_bar,
                "entity",
                "confidence",
                title=f"Trained {query} at T={temperature}",
            ),
        }
    )


def _wandb_log_goal_analysis(
    run: "_wandb.sdk.wandb_run.Run",
    probe: ProbeSpec,
    temperature: float,
    baseline_rows: List[Tuple[str, str, float, float, float, str]],
    trained_rows: List[Tuple[str, str, float, float, float, str]],
) -> None:
    goal_table = _wandb.Table(
        columns=[
            "phase",
            "candidate",
            "goal_type",
            "combined",
            "symbolic",
            "analogical",
            "rationale",
        ],
        data=[
            ["baseline", *row] for row in baseline_rows
        ]
        + [
            ["trained", *row] for row in trained_rows
        ],
    )
    run.log(
        {
            f"analysis/{probe.name}/T={temperature}": goal_table,
            "weave/goal_analysis": [
                {
                    "probe": probe.name,
                    "question": probe.question,
                    "temperature": float(temperature),
                    "phase": phase,
                    "candidate": row[0],
                    "goal_type": row[1],
                    "combined": row[2],
                    "symbolic": row[3],
                    "analogical": row[4],
                    "rationale": row[5],
                }
                for phase, rows in (("baseline", baseline_rows), ("trained", trained_rows))
                for row in rows
            ],
        }
    )


def _wandb_log_ground_truth(
    run: "_wandb.sdk.wandb_run.Run",
    probes: Sequence[ProbeSpec],
    ground_truth: Dict[str, List[str]],
) -> None:
    table = _wandb.Table(
        columns=["probe", "question", "answers"],
        data=[
            [probe.name, probe.question, ", ".join(ground_truth.get(probe.name, []))]
            for probe in probes
        ],
    )
    run.log(
        {
            "ground_truth/symbolic": table,
            "weave/ground_truth": [
                {
                    "probe": probe.name,
                    "question": probe.question,
                    "answers": ground_truth.get(probe.name, []),
                }
                for probe in probes
            ],
        }
    )


def run_demo(
    config: DemoConfig = DemoConfig(),
    enable_wandb: bool = True,
) -> Dict[str, Dict[str, Dict[float, List[Tuple[str, float, float, float]]]]]:
    """Run the highlight demo, returning summary tables for inspection/tests."""

    reasoner = build_family_reasoner(seed=config.reasoner_seed)
    supervision = _family_supervision()
    run_config = {
        "project": config.wandb_project,
        "task": "transparent_analogical_reasoning",
        "temperatures": config.temperatures,
        "analogical_steps": config.analogical_steps,
        "analogical_learning_rate": config.analogical_learning_rate,
        "learning_rate_decay": config.learning_rate_decay,
        "reasoner_seed": config.reasoner_seed,
        "monitor_temperatures": config.monitor_temperatures,
        "monitor_interval": config.monitor_interval,
        "probe_names": [probe.name for probe in config.probes],
    }

    context = wandb_logging(run_config, run_name=config.wandb_run_name) if enable_wandb else nullcontext(None)

    summaries: Dict[str, Dict[str, Dict[float, List[Tuple[str, float, float, float]]]]] = {
        "baseline": {},
        "trained": {},
    }
    ground_truth: Dict[str, List[str]] = {}
    goal_analysis: Dict[str, Dict[str, Dict[float, List[Tuple[str, str, float, float, float, str]]]]] = {
        "baseline": {},
        "trained": {},
    }
    monitor_history: List[Dict[str, object]] = []
    losses: List[float] = []
    baseline: Dict[str, Dict[float, QueryResult]] = {}
    trained: Dict[str, Dict[float, QueryResult]] = {}

    with context as run:
        top_k = len(reasoner.entities)
        baseline = _run_queries(reasoner, config.probes, config.temperatures, top_k=top_k)
        ground_truth = {probe.name: _ground_truth_for_probe(reasoner, probe) for probe in config.probes}
        baseline_goal_analysis = _collect_goal_analysis(baseline, config.probes)
        if run is not None and _wandb is not None:
            _wandb_log_ground_truth(run, config.probes, ground_truth)

        baseline_monitor = _collect_monitor_metrics(reasoner, config.probes, config.monitor_temperatures)
        monitor_history.append({"step": -1, "loss": None, "metrics": baseline_monitor})

        def _training_callback(step_idx: int, loss_value: float) -> None:
            record: Dict[str, object] = {"step": step_idx, "loss": loss_value}
            log_payload: Dict[str, object] = {"training/loss": loss_value}
            should_log_metrics = (
                step_idx % config.monitor_interval == 0 or step_idx == config.analogical_steps - 1
            )
            if should_log_metrics:
                metrics = _collect_monitor_metrics(reasoner, config.probes, config.monitor_temperatures)
                record["metrics"] = metrics
                if run is not None and _wandb is not None:
                    for temperature, rows in metrics.items():
                        for row in rows:
                            base_key = f"monitor/{row['probe']}/{row['candidate']}/T={temperature}"
                            log_payload[f"{base_key}/combined"] = float(row["combined"])
                            log_payload[f"{base_key}/analogical"] = float(row["analogical"])
                            log_payload[f"{base_key}/symbolic"] = float(row["symbolic"])
                    log_payload["weave/training_monitor"] = [
                        {
                            "step": step_idx,
                            "temperature": temperature,
                            **row,
                        }
                        for temperature, rows in metrics.items()
                        for row in rows
                    ]
            monitor_history.append(record)
            if run is not None and _wandb is not None:
                run.log(log_payload, step=step_idx)

        losses = reasoner.fit(
            supervision,
            steps=config.analogical_steps,
            learning_rate=config.analogical_learning_rate,
            learning_rate_decay=config.learning_rate_decay,
            callback=_training_callback,
        )
        trained = _run_queries(reasoner, config.probes, config.temperatures, top_k=top_k)
        trained_goal_analysis = _collect_goal_analysis(trained, config.probes)

        deltas: Dict[str, Dict[float, List[Tuple[str, float]]]] = {
            key: {
                temp: _result_delta(
                    baseline[key][temp],
                    trained[key][temp],
                    limit=config.display_top_k,
                )
                for temp in config.temperatures
            }
            for key in baseline
        }
        goal_analysis["baseline"] = baseline_goal_analysis
        goal_analysis["trained"] = trained_goal_analysis

        for phase, dataset in (("baseline", baseline), ("trained", trained)):
            summaries[phase] = {}
            for key, temp_map in dataset.items():
                summaries[phase][key] = {}
                for temperature, result in temp_map.items():
                    summaries[phase][key][temperature] = _result_summary(
                        result,
                        limit=config.display_top_k,
                    )
                    if run is not None and _wandb is not None:
                        _wandb_log_snapshot(run, phase, key, temperature, result)
                    if phase == "trained" and run is not None and _wandb is not None:
                        _wandb_log_delta(run, key, temperature, deltas[key][temperature])

        if run is not None and _wandb is not None:
            for key in baseline:
                for temperature in config.temperatures:
                    _wandb_log_comparison(
                        run,
                        key,
                        temperature,
                        baseline[key][temperature],
                        trained[key][temperature],
                    )
            for probe in config.probes:
                for temperature in config.temperatures:
                    _wandb_log_goal_analysis(
                        run,
                        probe,
                        temperature,
                        baseline_goal_analysis[probe.name][temperature],
                        trained_goal_analysis[probe.name][temperature],
                    )

        if run is not None and _wandb is not None and plt is not None:
            reasoner.set_temperature(0.0)
            t0 = trained["grandparent"][0.0]
            reasoner.set_temperature(0.5)
            t05 = trained["grandparent"][0.5]
            figure = _render_reasoning_plot(t0, t05)
            run.log({"figures/grandparent_temperature": _wandb.Image(figure)})
            plt.close(figure)

            head_proto = reasoner.head_prototypes["Grandparent"]
            tail_proto = reasoner.tail_prototypes["Grandparent"]
            run.log(
                {
                    "analogical/head_prototype": to_histogram(head_proto),
                    "analogical/tail_prototype": to_histogram(tail_proto),
                }
            )

    deltas: Dict[str, Dict[float, List[Tuple[str, float]]]] = {
        key: {
            temp: _result_delta(
                baseline[key][temp],
                trained[key][temp],
                limit=config.display_top_k,
            )
            for temp in config.temperatures
        }
        for key in baseline
    }

    summaries["delta"] = deltas
    summaries["_raw"] = {"baseline": baseline, "trained": trained}
    summaries["ground_truth"] = ground_truth
    summaries["goal_analysis"] = goal_analysis
    summaries["losses"] = losses
    summaries["monitor_history"] = monitor_history
    return summaries


def main(
    *,
    config: DemoConfig | None = None,
    enable_wandb: bool = True,
) -> Dict[str, Dict[str, Dict[float, List[Tuple[str, float, float, float]]]]]:
    config = config or DemoConfig()
    summaries = run_demo(config=config, enable_wandb=enable_wandb)

    baseline_results = summaries["baseline"]
    trained_results = summaries["trained"]
    delta_results = summaries.get("delta", {})
    raw_results = summaries.get("_raw", {})
    baseline_raw = raw_results.get("baseline", {})
    trained_raw = raw_results.get("trained", {})
    ground_truth = summaries.get("ground_truth", {})
    goal_analysis = summaries.get("goal_analysis", {})
    baseline_goal = goal_analysis.get("baseline", {})
    trained_goal = goal_analysis.get("trained", {})
    losses = summaries.get("losses", [])

    for phase in ("baseline", "trained"):
        dataset = summaries.get(phase, {})
        if not isinstance(dataset, dict):
            continue
        print(f"\n=== {phase.upper()} ===")
        for probe in config.probes:
            temp_results = dataset.get(probe.name, {})
            if not temp_results:
                continue
            print(f"{probe.name}:")
            for temp in config.temperatures:
                answers = temp_results.get(temp)
                if answers is None:
                    continue
                print(f"  T={temp:.1f}: {answers}")

    _print_ground_truth(ground_truth, config.probes)

    for probe in config.probes:
        for temp in config.temperatures:
            base_result = baseline_raw.get(probe.name, {}).get(temp)
            trained_result = trained_raw.get(probe.name, {}).get(temp)
            if base_result and trained_result:
                _print_comparison_table(
                    probe.name,
                    temp,
                    base_result,
                    trained_result,
                    top_k=config.display_top_k,
                )
                baseline_rows = baseline_goal.get(probe.name, {}).get(temp, [])
                trained_rows = trained_goal.get(probe.name, {}).get(temp, [])
                if baseline_rows and trained_rows:
                    _print_goal_table(probe, temp, baseline_rows, trained_rows)

    _print_reasoning(
        "Reasoning trace @ T=0.0 for Grandparent(charlie)",
        baseline_raw.get("grandparent", {}).get(0.0, baseline_results["grandparent"][0.0]),
    )
    _print_reasoning(
        "Hybrid reasoning @ T=0.5 (trained) for Grandparent(charlie)",
        trained_raw.get("grandparent", {}).get(0.5, trained_results["grandparent"][0.5]),
    )
    for probe in config.probes:
        deltas_for_probe = delta_results.get(probe.name, {})
        if 0.5 in deltas_for_probe:
            print(f"\nΔ confidence after training ({probe.name}, T=0.5):")
            for entity, delta in deltas_for_probe[0.5]:
                print(f"  {entity}: {delta:+.3f}")

    if losses:
        print(f"\nFinal training loss: {losses[-1]:.4f} (min={min(losses):.4f})")

    return summaries


def _cli() -> None:  # pragma: no cover - manual execution helper
    parser = argparse.ArgumentParser(description="Transparent analogical reasoning demo.")
    parser.add_argument("--mode", choices=["single", "sweep"], default="single", help="Run a single highlight demo or a multi-pass sweep.")
    parser.add_argument("--analogical-steps", type=int, help="Override analogical training steps in single mode.")
    parser.add_argument("--analogical-learning-rate", type=float, help="Override analogical learning rate in single mode.")
    parser.add_argument("--display-top-k", type=int, help="Answers to print per probe in single mode.")
    parser.add_argument("--steps", nargs="+", type=int, help="Override the sweep step grid (requires --mode sweep).")
    parser.add_argument("--lrs", nargs="+", type=float, help="Override the sweep learning-rate grid (requires --mode sweep).")
    parser.add_argument("--passes", type=int, default=10, help="Passes per configuration in sweep mode.")
    parser.add_argument("--disable-wandb", action="store_true", help="Disable WandB/Weave logging.")
    parser.add_argument("--no-progress", action="store_true", help="Silence per-pass progress printing.")
    args = parser.parse_args()

    wandb_enabled = not args.disable_wandb

    if args.mode == "sweep":
        defaults = SweepConfig()
        step_grid = tuple(args.steps) if args.steps else defaults.step_options
        lr_grid = tuple(args.lrs) if args.lrs else defaults.learning_rates
        sweep = SweepConfig(
            step_options=step_grid,
            learning_rates=lr_grid,
            passes_per_combo=args.passes,
            wandb_project=defaults.wandb_project,
            run_name=defaults.run_name,
        )
        run_sweep(
            base_config=DemoConfig(),
            sweep=sweep,
            enable_wandb=wandb_enabled,
            print_progress=not args.no_progress,
        )
    else:
        config = DemoConfig()
        overrides = {}
        if args.analogical_steps is not None:
            overrides["analogical_steps"] = args.analogical_steps
        if args.analogical_learning_rate is not None:
            overrides["analogical_learning_rate"] = args.analogical_learning_rate
        if args.display_top_k is not None:
            overrides["display_top_k"] = args.display_top_k
        if overrides:
            config = replace(config, **overrides)
        main(config=config, enable_wandb=wandb_enabled)


if __name__ == "__main__":  # pragma: no cover - manual execution
    _cli()
