# Transparent Analogical Reasoning Demo

This tutorial reproduces the "Transparent Analogical Reasoning System" PRD using the
community implementation. The demo highlights how a single tensor-logic program powers
sound deduction, temperature-controlled analogy, and differentiable learning.

## What you will build

- **Symbolic core** – deterministic rules for `Parent`, `Grandparent`, `Sibling`,
  `Aunt`, and `Ancestor` relationships expressed as tensor equations.
- **Analogical bridge** – entity embeddings plus learned relation prototypes that
  produce similarity scores. The temperature parameter `T` blends symbolic truth with
  analogical confidence (`T=0 → pure logic`, `T=1 → pure analogy`).
- **Transparency tooling** – per-answer traces describing rule firings, plus nearest
  analogical neighbours that explain similarity-based completions.
- **Training loop** – gradients flow through the prototype scorer so the entire program
  can learn from supervision without changing the rule structure.

## Running the demo

```bash
# zsh users: quote the extras to avoid glob expansion
pip install -e '.[examples]'
# or, without installing, export PYTHONPATH so that `examples/` is importable
# PYTHONPATH=. python3 -m examples.transparent_analogical_reasoning

python3 -m examples.transparent_analogical_reasoning
```

What happens when you run the script:

1. Instantiates `TransparentAnalogicalReasoner` via `build_family_reasoner()`.
2. Executes the three probe queries at `T ∈ {0.0, 0.5, 1.0}` to establish a baseline.
3. Computes the symbolic ground-truth answers directly from the tensor store (`T=0`).
4. Optimises the analogical prototypes against a curated supervision set while keeping
   the tensor equations fixed (default `240` steps, `lr=0.05`).
5. Re-runs the queries with the trained embeddings and prints **goal-focused tables**
   that spell out, for each candidate:
   - goal type (`ground_truth`, `lift`, `suppress`)
   - baseline vs trained confidence (combined + analogical)
   - deltas and a short rationale linking back to the paper’s intuition.
6. Streams the same artefacts to Weights & Biases **and** Weave-friendly channels:
   per-query snapshots, comparison bars, temperature sweeps, training monitor scalars,
   and ready-to-embed tables. Set `WANDB_MODE=offline` to capture runs locally.
7. Prints the detailed reasoning traces and nearest-neighbour analogical contributions
   so you can narrate the deduction→analogy transition on the spot.

### Sweeping multiple training schedules

Want to compare several training lengths and learning rates in one shot? Use sweep mode:

```bash
# Five step counts × five learning rates × 10 passes per combo (default grid)
python3 -m examples.transparent_analogical_reasoning --mode sweep

# Custom sweep grid (zsh-safe quoting shown)
python3 -m examples.transparent_analogical_reasoning \
  --mode sweep \
  --steps 120 180 240 360 480 \
  --lrs 0.03 0.04 0.05 0.06 0.08 \
  --passes 10
```

The sweep runner produces:

- Console summaries per configuration (final loss + Eve @ T=0.5 lift).
- Per-pass tables logged to WandB/Weave (`sweep/pass_table`).
- Aggregate tables and bar charts (`sweep/aggregate_table`, `sweep/charts/*`) so you
  can spot the sweet spot instantly.

## Inspecting results

Each `QueryResult` contains:

- Combined, symbolic, and analogical confidences per candidate answer.
- `RuleTrace` records showing exactly which facts satisfied each rule instance.
- `AnalogicalContribution` entries listing the nearest supervised tuples that informed
  the similarity score.

Example (abridged) output:

```
=== BASELINE ===
grandparent:
  T=0.0: [('alice', 1.0, 1.0, 0.661), ...]
descendants:
  T=0.0: [('charlie', 1.0, 1.0, 0.493), ('diana', 1.0, 1.0, 0.491), ...]

Symbolic ground truth (T=0):
  Who is Charlie's grandparent? -> alice
  Who are Bob's descendants? -> charlie, diana
  Are Charlie and Diana siblings? -> diana

Goal-focused comparison for grandparent at T=0.5
   Candidate          Type    Baseline     Trained   ΔCombined    ΔAnalog  Rationale
------------------------------------------------------------------------------------
       alice  ground_truth       0.831       0.842       0.011      0.022  Deductive rule proves Alice via Bob.
         eve          lift       0.232       0.342       0.110      0.220  Mirror Alice's pattern (Eve->Frank->George) onto Charlie.
       frank          lift       0.115       0.333       0.218      0.436  Grandparent-by-analogy through Eve and generational shift.
         bob      suppress       0.000       0.000       0.000      0.000  Bob should stay 0: no rule permits self-grandparent.

Δ confidence after training (Grandparent, T=0.5):
  alice: +0.011
  eve: +0.110
  frank: +0.218
  george: +0.307

Final training loss: 0.5126 (min=0.5088)
```

The hybrid temperature keeps logically proven facts at high confidence while surfacing
analogy-driven candidates with lower confidence—and the printed traces explain the "why"
behind every candidate.

## Next steps

- Toggle temperatures interactively in a notebook to visualise the reliability knob.
- Extend the supervision set to emphasise different analogies (e.g. cousins or in-laws).
- Feed the logged traces into your own visualisation or monitoring pipeline.

### WandB + Weave logging checklist

| Artefact | Where to look | Notes |
| --- | --- | --- |
| Training loss + temperature sweep | `training/*`, `monitor/*` | Scalar series ready for line plots |
| Query snapshots with traces | `{baseline,trained}/{query}/T=*` | Full tables + rule traces |
| Goal-focused tables | `analysis/{query}/T=*` | Each row carries goal type + rationale |
| Comparison bars | `charts/*` | Quick side-by-side glance |
| Weave-ready records | `weave/*` | Structured JSON blocks for dashboards |

To try Weave dashboards, install `wandb` in your environment and run:

```bash
WANDB_PROJECT=tensor-logic \
WANDB_MODE=offline \
PYTHONPATH=. python3 -m examples.transparent_analogical_reasoning
```

Then launch `wandb weave ui` in the repository root and point the table / line
widgets at the pre-populated `weave/*` records (e.g. filter by `goal_type == "lift"` to
visualise only the analogy-driven lifts).

This demo now serves as a compact, reproducible showcase that tensor logic delivers
reliable reasoning with a single abstraction, that gradients propagate through rules
without any special-case glue code, and that the analogical lift is both **quantified**
and **explained** end-to-end.
