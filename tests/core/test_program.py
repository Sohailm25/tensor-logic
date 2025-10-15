import numpy as np

from tensor_logic.core.equation import Factor, TensorEquation
from tensor_logic.core.ops import step
from tensor_logic.core.program import TensorProgram, TensorStore
from tensor_logic.core.tensor import Tensor


def build_base_store():
    sister = Tensor(
        name="Sister",
        axes=("x", "y"),
        data=np.array(
            [
                [0, 1, 0],
                [0, 0, 1],
                [0, 0, 0],
            ],
            dtype=bool,
        ),
    )
    parent = Tensor(
        name="Parent",
        axes=("y", "z"),
        data=np.array(
            [
                [0, 0, 0],
                [1, 0, 1],
                [0, 1, 0],
            ],
            dtype=bool,
        ),
    )
    return TensorStore({"Sister": sister, "Parent": parent})


def aunt_equation():
    return TensorEquation(
        output=Factor("Aunt", ("x", "z")),
        factors=[
            Factor("Sister", ("x", "y")),
            Factor("Parent", ("y", "z")),
        ],
        nonlinearity=step,
    )


def expected_aunt():
    return np.array(
        [
            [1, 0, 1],
            [0, 1, 0],
            [0, 0, 0],
        ],
        dtype=bool,
    )


def test_forward_chaining_computes_rule_result():
    store = build_base_store()
    program = TensorProgram(store, [aunt_equation()])

    program.forward(max_iterations=2)

    np.testing.assert_array_equal(store.get("Aunt").data, expected_aunt())


def test_backward_query_returns_same_tensor():
    store = build_base_store()
    program = TensorProgram(store, [aunt_equation()])

    result = program.backward_query(Factor("Aunt", ("x", "z")))

    np.testing.assert_array_equal(result.data, expected_aunt())
    np.testing.assert_array_equal(store.get("Aunt").data, expected_aunt())
