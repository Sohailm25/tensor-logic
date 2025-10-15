"""End-to-end recommendation demo combining symbolic reasoning and tensor scoring."""

from __future__ import annotations

import numpy as np

from tensor_logic import (
    Factor,
    Tensor,
    TensorEquation,
    TensorProgram,
    TensorStore,
    step,
)

USERS = ("alex",)
ITEMS = ("mirrorless_camera", "action_camera", "smartphone", "ultrabook")
CATEGORIES = ("camera", "mobile", "computer")
USES = ("travel", "vlogging", "productivity")
FEATURES = ("battery", "image_quality", "processing_power")


def build_store() -> TensorStore:
    """Create the base tensors describing items, categories, and user needs."""

    belongs = np.array(
        [
            [1, 0, 0],
            [1, 0, 0],
            [0, 1, 0],
            [0, 0, 1],
        ],
        dtype=bool,
    )

    category_supports = np.array(
        [
            [1, 1, 0],
            [1, 0, 1],
            [0, 0, 1],
        ],
        dtype=bool,
    )

    user_needs = np.array([[1, 0, 1]], dtype=bool)

    item_features = np.array(
        [
            [0.8, 0.95, 0.4],
            [0.9, 0.85, 0.3],
            [0.7, 0.70, 0.6],
            [0.6, 0.40, 0.95],
        ],
        dtype=float,
    )

    preference_weights = np.array([0.5, 1.0, 0.7], dtype=float)

    tensors = {
        "Belongs": Tensor("Belongs", ("item", "cat"), belongs),
        "CategorySupports": Tensor("CategorySupports", ("cat", "use"), category_supports),
        "UserNeeds": Tensor("UserNeeds", ("user", "use"), user_needs),
        "ItemFeatures": Tensor("ItemFeatures", ("item", "feat"), item_features),
        "PreferenceWeights": Tensor("PreferenceWeights", ("feat",), preference_weights),
    }

    return TensorStore(tensors)


def build_program(store: TensorStore) -> TensorProgram:
    """Create tensor equations for support reasoning and scoring."""

    equations = [
        TensorEquation(
            output=Factor("Supports", ("item", "use")),
            factors=[
                Factor("Belongs", ("item", "cat")),
                Factor("CategorySupports", ("cat", "use")),
            ],
            nonlinearity=step,
        ),
        TensorEquation(
            output=Factor("Matches", ("user", "item")),
            factors=[
                Factor("UserNeeds", ("user", "use")),
                Factor("Supports", ("item", "use")),
            ],
            nonlinearity=step,
        ),
        TensorEquation(
            output=Factor("RawScore", ("item",)),
            factors=[
                Factor("ItemFeatures", ("item", "feat")),
                Factor("PreferenceWeights", ("feat",)),
            ],
        ),
        TensorEquation(
            output=Factor("Recommendation", ("user", "item")),
            factors=[
                Factor("Matches", ("user", "item")),
                Factor("RawScore", ("item",)),
            ],
        ),
    ]

    return TensorProgram(store, equations)


def run_recommendation() -> list[tuple[str, float]]:
    """Run the tensor program and return ranked recommendations."""

    store = build_store()
    program = build_program(store)
    program.forward(max_iterations=5)

    scores = store.get("Recommendation").data
    user_index = 0
    ranking = [
        (ITEMS[idx], float(scores[user_index, idx]))
        for idx in range(len(ITEMS))
        if scores[0, idx] > 0
    ]
    ranking.sort(key=lambda pair: pair[1], reverse=True)
    return ranking


def main() -> list[tuple[str, float]]:
    ranking = run_recommendation()
    print(f"Top recommendations for {USERS[0]}:")
    for pos, (item, score) in enumerate(ranking, 1):
        friendly_name = item.replace("_", " ")
        print(f"{pos}. {friendly_name} (score {score:.2f})")
    return ranking


if __name__ == "__main__":
    main()
