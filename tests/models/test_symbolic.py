import numpy as np

from tensor_logic.core import Tensor, TensorStore
from tensor_logic.models.symbolic import build_ancestor_program


def test_ancestor_transitive_closure():
    parent = Tensor(
        "Parent",
        ("x", "z"),
        np.array(
            [
                [0, 1, 0, 0],
                [0, 0, 1, 0],
                [0, 0, 0, 1],
                [0, 0, 0, 0],
            ],
            dtype=bool,
        ),
    )

    store = TensorStore({"Parent": parent})
    program = build_ancestor_program(store)

    program.forward(max_iterations=5)

    expected = np.array(
        [
            [0, 1, 1, 1],
            [0, 0, 1, 1],
            [0, 0, 0, 1],
            [0, 0, 0, 0],
        ],
        dtype=bool,
    )

    np.testing.assert_array_equal(store.get("Ancestor").data, expected)
