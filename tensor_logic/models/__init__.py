"""Public model-building helpers and their specifications."""

from .embedding import build_embedding_reasoning_program, random_unit_embeddings
from .graphical import build_two_node_bayes_net
from .kernel import build_kernel_predictor, build_linear_kernel_program
from .symbolic import build_ancestor_program

_MODEL_EXPORTS = []
try:  # Optional neural helpers rely on pydantic.
    from .neural import (
        build_convolution_program,
        build_gnn_program,
        build_mlp_program,
        build_single_head_attention_program,
        extract_patches,
    )
    from .specs import AttentionSpec, ConvolutionSpec, DenseLayerSpec, GNNLayerSpec
except ModuleNotFoundError:  # pragma: no cover
    AttentionSpec = ConvolutionSpec = DenseLayerSpec = GNNLayerSpec = None  # type: ignore
    build_convolution_program = build_gnn_program = None  # type: ignore
    build_mlp_program = build_single_head_attention_program = None  # type: ignore
    extract_patches = None  # type: ignore
else:
    _MODEL_EXPORTS = [
        "AttentionSpec",
        "ConvolutionSpec",
        "DenseLayerSpec",
        "GNNLayerSpec",
        "build_convolution_program",
        "build_gnn_program",
        "build_mlp_program",
        "build_single_head_attention_program",
        "extract_patches",
    ]

__all__ = [
    "build_ancestor_program",
    "build_kernel_predictor",
    "build_linear_kernel_program",
    "build_two_node_bayes_net",
    "build_embedding_reasoning_program",
    "random_unit_embeddings",
    *_MODEL_EXPORTS,
]
