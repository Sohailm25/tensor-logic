import numpy as np

from tensor_logic.core import Tensor, TensorProgram, TensorStore
from tensor_logic.models.kernel import build_kernel_predictor, build_linear_kernel_program


def test_kernel_machine_prediction_matches_numpy():
    support = Tensor(
        "Support",
        ("i", "j"),
        np.array(
            [
                [1.0, 0.5],
                [-0.2, 0.3],
            ]
        ),
    )
    query = Tensor(
        "Query",
        ("q", "j"),
        np.array(
            [
                [0.1, 0.9],
                [0.5, -0.4],
            ]
        ),
    )
    alpha = Tensor("Alpha", ("i",), np.array([0.7, -0.3]))
    labels = Tensor("Label", ("i",), np.array([1.0, -1.0]))

    store = TensorStore({t.name: t for t in (support, query, alpha, labels)})

    kernel_program = build_linear_kernel_program(store, "Query", "Support")
    kernel_program.forward()

    predictor_program = build_kernel_predictor(store, "Kernel", "Alpha", "Label")
    predictor_program.forward()

    kernel = query.data @ support.data.T
    expected = kernel @ (alpha.data * labels.data)

    np.testing.assert_allclose(store.get("Score").data, expected)
