import numpy as np

from tensor_logic.core import Tensor, TensorStore, relu
from tensor_logic.models import (
    AttentionSpec,
    ConvolutionSpec,
    DenseLayerSpec,
    GNNLayerSpec,
    build_convolution_program,
    build_gnn_program,
    build_mlp_program,
    build_single_head_attention_program,
    extract_patches,
)


def test_two_layer_mlp_matches_numpy():
    store = TensorStore()
    input_tensor = Tensor("X", ("i",), np.array([1.0, -2.0, 0.5]))
    w1 = Tensor("W1", ("h", "i"), np.array([[0.5, -0.3, 0.8], [-0.2, 0.4, 0.1]]))
    w2 = Tensor("W2", ("o", "h"), np.array([[1.0, -1.5]]))

    for tensor in (input_tensor, w1, w2):
        store.add(tensor)

    program = build_mlp_program(
        store=store,
        input_name="X",
        input_axes=("i",),
        layer_specs=[
            DenseLayerSpec(weight_name="W1", output_name="Hidden", activation=relu),
            {"weight_name": "W2", "output_name": "Output"},  # dict validation path
        ],
    )

    program.forward()

    hidden_expected = np.maximum(w1.data @ input_tensor.data, 0)
    output_expected = w2.data @ hidden_expected

    np.testing.assert_allclose(store.get("Hidden").data, hidden_expected)
    np.testing.assert_allclose(store.get("Output").data, output_expected)


def test_convolution_layer_matches_manual():
    image = Tensor(
        "Image",
        ("x", "y", "ch"),
        np.array(
            [
                [[1.0], [2.0], [0.0]],
                [[0.0], [1.0], [3.0]],
                [[2.0], [1.0], [0.0]],
            ]
        ),
    )
    filt = Tensor(
        "Filter",
        ("dx", "dy", "ch"),
        np.array(
            [
                [[1.0], [0.5]],
                [[-1.0], [2.0]],
            ]
        ),
    )

    store = TensorStore()
    for tensor in (image, filt):
        store.add(tensor)
    patches = extract_patches(image, filter_height=2, filter_width=2)
    store.add(patches)

    program = build_convolution_program(
        store,
        ConvolutionSpec(filter_name="Filter", patch_name="Patch", output_name="Conv"),
    )
    program.forward()

    expected = []
    for x in range(2):
        row = []
        for y in range(2):
            patch = image.data[x : x + 2, y : y + 2, :]
            row.append(np.maximum(np.sum(patch * filt.data), 0))
        expected.append(row)
    expected = np.array(expected)

    np.testing.assert_allclose(store.get("Conv").data, expected)


def test_single_gnn_layer_matches_reference():
    features = Tensor(
        "Features",
        ("n", "f"),
        np.array(
            [
                [1.0, 0.0],
                [0.5, 1.0],
                [0.0, 1.5],
            ]
        ),
    )
    neighbors = Tensor(
        "Neigh",
        ("n", "n_prime"),
        np.array(
            [
                [0, 1, 0],
                [1, 0, 1],
                [0, 1, 0],
            ],
            dtype=bool,
        ),
    )
    w_msg = Tensor(
        "Wmsg",
        ("d", "f"),
        np.array(
            [
                [0.6, -0.4],
                [0.2, 0.8],
            ]
        ),
    )
    w_mix = Tensor(
        "Wmix",
        ("out", "src", "d"),
        np.array(
            [
                [[1.0, 0.5], [0.3, -0.1]],
                [[-0.2, 0.4], [0.6, 0.7]],
            ]
        ),
    )

    store = TensorStore()
    for tensor in (features, neighbors, w_msg, w_mix):
        store.add(tensor)

    program = build_gnn_program(
        store,
        GNNLayerSpec(
            feature_name="Features",
            neighbor_name="Neigh",
            message_weight_name="Wmsg",
            mix_weight_name="Wmix",
            output_name="EmbNext",
        ),
    )

    program.forward(max_iterations=2)

    message = np.maximum(w_msg.data @ features.data.T, 0).T
    aggregated = neighbors.data.astype(float) @ message
    stack = np.zeros((3, 2, 2))
    stack[:, 0, :] = aggregated
    stack[:, 1, :] = message
    expected = np.maximum(np.einsum("osd,nsd->no", w_mix.data, stack), 0)

    np.testing.assert_allclose(store.get("EmbNext").data, expected)


def test_attention_matches_scaled_dot_product():
    X = Tensor(
        "X",
        ("p", "d"),
        np.array(
            [
                [0.2, -0.1, 0.5],
                [0.0, 0.3, -0.2],
            ]
        ),
    )
    WQ = Tensor("WQ", ("dk", "d"), np.array([[0.1, 0.2, 0.3], [-0.2, 0.0, 0.1]]))
    WK = Tensor("WK", ("dk", "d"), np.array([[0.05, -0.1, 0.4], [0.3, 0.2, -0.3]]))
    WV = Tensor("WV", ("dv", "d"), np.array([[0.2, 0.1, -0.2], [0.0, 0.3, 0.4]]))

    store = TensorStore({tensor.name: tensor for tensor in (X, WQ, WK, WV)})
    program = build_single_head_attention_program(
        store,
        {
            "input_name": "X",
            "wq_name": "WQ",
            "wk_name": "WK",
            "wv_name": "WV",
            "comparison_name": "Comp",
            "output_name": "Attention",
        },
    )
    program.forward()

    X_arr = X.data
    Q = X_arr @ WQ.data.T
    K = X_arr @ WK.data.T
    V = X_arr @ WV.data.T
    scale = 1.0 / (WQ.data.shape[0] ** 0.5)
    scores = Q @ K.T * scale
    exp_scores = np.exp(scores - scores.max(axis=1, keepdims=True))
    weights = exp_scores / exp_scores.sum(axis=1, keepdims=True)
    expected = weights @ V

    np.testing.assert_allclose(store.get("Attention").data, expected)
