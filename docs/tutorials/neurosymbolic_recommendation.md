# Tutorial: Building a Neuro-Symbolic Recommender

This walkthrough shows how to combine symbolic reasoning with tensor-based scoring to
produce a useful recommendation system. We will build everything using the `tensor_logic`
library and end with a runnable script that suggests content for a traveller who also
needs to stay productive.

> **Goal:** Demonstrate a practical pipeline inspired by Sections 3–5 of the paper.
> We will reason over knowledge about item categories, expand user needs via tensor joins,
> and score candidates with tensor equations—all inside a single program.

## 1. Describe the Domain

We model four items (`mirrorless_camera`, `action_camera`, `smartphone`, `ultrabook`),
three categories, and three use cases. The boolean tensors below specify category
membership and the use cases each category enables:

```python
belongs = Tensor("Belongs", ("item", "cat"), [
    [1, 0, 0],
    [1, 0, 0],
    [0, 1, 0],
    [0, 0, 1],
])

category_supports = Tensor("CategorySupports", ("cat", "use"), [
    [1, 1, 0],
    [1, 0, 1],
    [0, 0, 1],
])
```

Our traveller Alex needs help with `travel` and `productivity`, represented as another
tensor `UserNeeds[user, use]`.

## 2. Expand Knowledge with Tensor Logic

We translate the relational rules into tensor equations (mirroring §3.1):

```python
supports = TensorEquation(
    output=Factor("Supports", ("item", "use")),
    factors=[Factor("Belongs", ("item", "cat")), Factor("CategorySupports", ("cat", "use"))],
    nonlinearity=step,
)

matches = TensorEquation(
    output=Factor("Matches", ("user", "item")),
    factors=[Factor("UserNeeds", ("user", "use")), Factor("Supports", ("item", "use"))],
    nonlinearity=step,
)
```

These equations are direct einsum-style rewrites of the join and projection rules in the
paper: `Supports` computes whether an item enables a use case, and `Matches` checks if a
user’s needs intersect with those capabilities.

## 3. Score Candidates with Tensor Algebra

To prioritise items, we score each one with a dot product between its feature vector and
Alex’s weight vector (Section 3.3):

```python
raw_score = TensorEquation(
    output=Factor("RawScore", ("item",)),
    factors=[
        Factor("ItemFeatures", ("item", "feat")),
        Factor("PreferenceWeights", ("feat",)),
    ],
)
```

This captures a tiny “neural” component—the dot product is a perceptron written as a
single tensor equation.

Finally, we mask out irrelevant items by multiplying the boolean match matrix with the
continuous scores:

```python
recommend = TensorEquation(
    output=Factor("Recommendation", ("user", "item")),
    factors=[Factor("Matches", ("user", "item")), Factor("RawScore", ("item",))],
)
```

## 4. Run the Program

Everything above is packaged inside `examples/neurosymbolic_recommendation.py`:

```bash
python3 examples/neurosymbolic_recommendation.py
```

Sample output:

```
Top recommendations for alex:
1. mirrorless camera (score 1.65)
2. ultrabook (score 1.33)
3. smartphone (score 0.91)
```

The script builds a `TensorStore`, executes the program with forward chaining, and prints
items sorted by their tensor-derived scores.

## 5. Experiment Further

- Tweak `PreferenceWeights` to simulate different user priorities and rerun the script.
- Add more categories or use cases—only the base tensors need updating.
- Introduce a temperature-controlled embedding rule (Section 5) to let similar items
  borrow support from each other.

All of the code is less than 100 lines, yet it uses the exact tensor logic primitives
introduced in the paper. This is the essence of the language: simple tensor equations
that cleanly compose symbolic structure with numeric scoring.
