import numpy as np

from tensor_logic.core.tensor import Tensor
from tensor_logic.core.ops import step
from tensor_logic.core.program import TensorStore
from tensor_logic.core.equation import Factor, TensorEquation


def make_aunt_dataset():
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
    return sister, parent


def test_equation_evaluates_logical_rule():
    sister, parent = make_aunt_dataset()
    store = TensorStore({
        sister.name: sister,
        parent.name: parent,
    })

    equation = TensorEquation(
        output=Factor("Aunt", ("x", "z")),
        factors=[
            Factor("Sister", ("x", "y")),
            Factor("Parent", ("y", "z")),
        ],
        nonlinearity=step,
    )

    result = equation.evaluate(store)

    expected = np.array(
        [
            [1, 0, 1],
            [0, 1, 0],
            [0, 0, 0],
        ],
        dtype=bool,
    )

    np.testing.assert_array_equal(result.data, expected)
    np.testing.assert_array_equal(store.get("Aunt").data, expected)


def test_equation_handles_perceptron():
    weights = Tensor(name="W", axes=("i",), data=np.array([0.2, 1.0, -0.5]))
    inputs = Tensor(name="X", axes=("i",), data=np.array([1.0, 0.5, 2.0]))

    store = TensorStore({"W": weights, "X": inputs})

    equation = TensorEquation(
        output=Factor("Y", ()),
        factors=[
            Factor("W", ("i",)),
            Factor("X", ("i",)),
        ],
        nonlinearity=None,
    )

    result = equation.evaluate(store)
    expected_value = np.dot(weights.data, inputs.data)

    assert result.axes == ()
    assert result.data.shape == ()
    np.testing.assert_allclose(result.data, expected_value)


def test_equation_derivative_matches_inputs():
    weights = Tensor(name="W", axes=("i",), data=np.array([0.2, 1.0, -0.5]))
    inputs = Tensor(name="X", axes=("i",), data=np.array([1.0, 0.5, 2.0]))
    store = TensorStore({"W": weights, "X": inputs})
    equation = TensorEquation(
        output=Factor("Y", ()),
        factors=[Factor("W", ("i",)), Factor("X", ("i",))],
    )
    equation.evaluate(store)

    derivative = equation.derivative("W", store)

    np.testing.assert_allclose(derivative.data, inputs.data)
    assert derivative.axes == ("i",)
