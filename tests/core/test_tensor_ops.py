import numpy as np

from tensor_logic.core.tensor import Tensor
from tensor_logic.core.ops import join, project, step


def test_tensor_records_axes_and_shape():
    data = np.array([[1.0, 2.0], [3.0, 4.0]])
    tensor = Tensor(name="S", axes=("x", "y"), data=data)

    assert tensor.name == "S"
    assert tensor.axes == ("x", "y")
    assert tensor.shape == {"x": 2, "y": 2}


def test_join_and_projection_match_aunt_rule():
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

    joined = join(sister, parent)
    projected = project(joined, ("x", "z"))
    aunt = step(projected)

    expected = np.array(
        [
            [1, 0, 1],
            [0, 1, 0],
            [0, 0, 0],
        ],
        dtype=bool,
    )

    np.testing.assert_array_equal(aunt.data, expected)
    assert aunt.axes == ("x", "z")
