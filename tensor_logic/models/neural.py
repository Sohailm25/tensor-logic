"""Neural network constructions in tensor logic (Section 4.1)."""

from __future__ import annotations

from typing import Iterable, Mapping, Sequence

import numpy as np

from tensor_logic.core import (
    Factor,
    Tensor,
    TensorEquation,
    TensorProgram,
    TensorStore,
    relu,
    softmax,
)

from .specs import AttentionSpec, ConvolutionSpec, DenseLayerSpec, GNNLayerSpec


def _as_dense_spec(spec: DenseLayerSpec | Mapping[str, object]) -> DenseLayerSpec:
    return spec if isinstance(spec, DenseLayerSpec) else DenseLayerSpec.model_validate(spec)


def _as_convolution_spec(spec: ConvolutionSpec | Mapping[str, object]) -> ConvolutionSpec:
    return spec if isinstance(spec, ConvolutionSpec) else ConvolutionSpec.model_validate(spec)


def _as_gnn_spec(spec: GNNLayerSpec | Mapping[str, object]) -> GNNLayerSpec:
    return spec if isinstance(spec, GNNLayerSpec) else GNNLayerSpec.model_validate(spec)


def _as_attention_spec(spec: AttentionSpec | Mapping[str, object]) -> AttentionSpec:
    return spec if isinstance(spec, AttentionSpec) else AttentionSpec.model_validate(spec)


def build_mlp_program(
    store: TensorStore,
    input_name: str,
    input_axes: Sequence[str],
    layer_specs: Iterable[DenseLayerSpec | Mapping[str, object]],
) -> TensorProgram:
    """Construct a multilayer perceptron as a tensor logic program.

    Each layer spec names the weight tensor and the output activation. The weight tensor is
    expected to live in the store with axes ``(output, input)``. Activations default to the
    identity when omitted.
    """

    equations: list[TensorEquation] = []
    previous_name = input_name
    previous_axes = tuple(input_axes)

    for raw_spec in layer_specs:
        spec = _as_dense_spec(raw_spec)
        weight_tensor = store.get(spec.weight_name)
        weight_axes = weight_tensor.axes
        output_axes = (weight_axes[0],)
        factors = [
            Factor(spec.weight_name, weight_axes),
            Factor(previous_name, previous_axes),
        ]
        activation = spec.activation or (lambda tensor: tensor)
        equations.append(
            TensorEquation(
                output=Factor(spec.output_name, output_axes),
                factors=factors,
                nonlinearity=activation,
            )
        )
        previous_name = spec.output_name
        previous_axes = output_axes

    return TensorProgram(store, equations)


def extract_patches(image: Tensor, filter_height: int, filter_width: int) -> Tensor:
    """Create the patch tensor used by the convolution equation."""
    if image.axes != ("x", "y", "ch"):
        raise ValueError("Image tensor must have axes ('x', 'y', 'ch')")
    height, width, channels = image.data.shape
    out_height = height - filter_height + 1
    out_width = width - filter_width + 1
    patches = np.zeros((out_height, out_width, filter_height, filter_width, channels))
    for x in range(out_height):
        for y in range(out_width):
            patches[x, y] = image.data[x : x + filter_height, y : y + filter_width, :]
    return Tensor(
        name="Patch",
        axes=("x", "y", "dx", "dy", "ch"),
        data=patches,
    )


def build_convolution_program(
    store: TensorStore,
    spec: ConvolutionSpec | Mapping[str, object],
) -> TensorProgram:
    """Build a single convolutional layer program using a validated spec."""

    spec = _as_convolution_spec(spec)
    equation = TensorEquation(
        output=Factor(spec.output_name, ("x", "y")),
        factors=[
            Factor(spec.filter_name, ("dx", "dy", "ch")),
            Factor(spec.patch_name, ("x", "y", "dx", "dy", "ch")),
        ],
        nonlinearity=relu,
    )
    return TensorProgram(store, [equation])


def build_gnn_program(
    store: TensorStore,
    spec: GNNLayerSpec | Mapping[str, object],
) -> TensorProgram:
    """Single message-passing layer of a graph neural network."""

    spec = _as_gnn_spec(spec)

    if "SourceAgg" not in store:
        store.add(Tensor("SourceAgg", ("src",), np.array([1.0, 0.0])))
    if "SourceSelf" not in store:
        store.add(Tensor("SourceSelf", ("src",), np.array([0.0, 1.0])))

    features_tensor = store.get(spec.feature_name)
    feature_alias = f"{spec.feature_name}_prime"
    if feature_alias not in store:
        store.add(Tensor(feature_alias, ("n_prime", "f"), features_tensor.data))

    identity_name = "NodeIdentity"
    if identity_name not in store:
        size = features_tensor.data.shape[0]
        store.add(Tensor(identity_name, ("n", "n_prime"), np.eye(size)))

    message_target = f"{spec.message_name}_target"

    equations: list[TensorEquation] = []

    equations.append(
        TensorEquation(
            output=Factor(spec.message_name, ("n_prime", "d")),
            factors=[
                Factor(spec.message_weight_name, ("d", "f")),
                Factor(feature_alias, ("n_prime", "f")),
            ],
            nonlinearity=relu,
        )
    )

    equations.append(
        TensorEquation(
            output=Factor(spec.aggregated_name, ("n", "d")),
            factors=[
                Factor(spec.neighbor_name, ("n", "n_prime")),
                Factor(spec.message_name, ("n_prime", "d")),
            ],
        )
    )

    equations.append(
        TensorEquation(
            output=Factor(message_target, ("n", "d")),
            factors=[
                Factor(identity_name, ("n", "n_prime")),
                Factor(spec.message_name, ("n_prime", "d")),
            ],
        )
    )

    equations.append(
        TensorEquation(
            output=Factor(spec.stack_name, ("n", "src", "d")),
            factors=[
                Factor(spec.aggregated_name, ("n", "d")),
                Factor("SourceAgg", ("src",)),
            ],
            combiner="replace",
        )
    )

    equations.append(
        TensorEquation(
            output=Factor(spec.stack_name, ("n", "src", "d")),
            factors=[
                Factor(message_target, ("n", "d")),
                Factor("SourceSelf", ("src",)),
            ],
            combiner="add",
        )
    )

    equations.append(
        TensorEquation(
            output=Factor(spec.output_name, ("n", "out")),
            factors=[
                Factor(spec.mix_weight_name, ("out", "src", "d")),
                Factor(spec.stack_name, ("n", "src", "d")),
            ],
            nonlinearity=relu,
        )
    )

    return TensorProgram(store, equations)


def build_single_head_attention_program(
    store: TensorStore,
    spec: AttentionSpec | Mapping[str, object],
) -> TensorProgram:
    """Construct scaled dot-product attention with validated tensor names."""

    spec = _as_attention_spec(spec)
    input_tensor = store.get(spec.input_name)
    if input_tensor.axes != ("p", "d"):
        raise ValueError("Input must have axes ('p', 'd')")

    input_prime = f"{spec.input_name}_prime"
    if input_prime not in store:
        store.add(Tensor(input_prime, ("p_prime", "d"), input_tensor.data))

    equations: list[TensorEquation] = []

    equations.append(
        TensorEquation(
            output=Factor("Query", ("p", "dk")),
            factors=[
                Factor(spec.wq_name, ("dk", "d")),
                Factor(spec.input_name, ("p", "d")),
            ],
        )
    )

    equations.append(
        TensorEquation(
            output=Factor("Key", ("p_prime", "dk")),
            factors=[
                Factor(spec.wk_name, ("dk", "d")),
                Factor(input_prime, ("p_prime", "d")),
            ],
        )
    )

    equations.append(
        TensorEquation(
            output=Factor("Value", ("p_prime", "dv")),
            factors=[
                Factor(spec.wv_name, ("dv", "d")),
                Factor(input_prime, ("p_prime", "d")),
            ],
        )
    )

    dk_size = store.get(spec.wq_name).data.shape[0]
    scale = 1.0 / (dk_size ** 0.5)

    equations.append(
        TensorEquation(
            output=Factor(spec.comparison_name, ("p", "p_prime")),
            factors=[
                Factor("Query", ("p", "dk")),
                Factor("Key", ("p_prime", "dk")),
            ],
            nonlinearity=lambda tensor, s=scale: softmax(
                Tensor(tensor.name, tensor.axes, tensor.data * s), axis="p_prime"
            ),
        )
    )

    equations.append(
        TensorEquation(
            output=Factor(spec.output_name, ("p", "dv")),
            factors=[
                Factor(spec.comparison_name, ("p", "p_prime")),
                Factor("Value", ("p_prime", "dv")),
            ],
        )
    )

    return TensorProgram(store, equations)
