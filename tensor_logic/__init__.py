"""Tensor Logic community learning package."""

from .core.equation import Factor, TensorEquation
from .core.ops import join, project, relu, sigmoid, softmax, step
from .core.program import TensorProgram, TensorStore
from .core.tensor import Tensor
from .models.symbolic import build_ancestor_program
from .reasoning import (
    AnalogicalContribution,
    QueryAnswer,
    QueryResult,
    RuleTrace,
    TransparentAnalogicalReasoner,
    build_family_reasoner,
)

_MODEL_EXPORTS = []
try:  # Optional neural/probabilistic helpers depend on Pydantic.
    from .models import (
        AttentionSpec,
        ConvolutionSpec,
        DenseLayerSpec,
        GNNLayerSpec,
        build_convolution_program,
        build_embedding_reasoning_program,
        build_gnn_program,
        build_kernel_predictor,
        build_linear_kernel_program,
        build_mlp_program,
        build_single_head_attention_program,
        build_two_node_bayes_net,
        extract_patches,
        random_unit_embeddings,
    )
except ModuleNotFoundError:  # pragma: no cover
    AttentionSpec = ConvolutionSpec = DenseLayerSpec = GNNLayerSpec = None  # type: ignore
    build_convolution_program = build_embedding_reasoning_program = None  # type: ignore
    build_gnn_program = build_kernel_predictor = None  # type: ignore
    build_linear_kernel_program = build_mlp_program = None  # type: ignore
    build_single_head_attention_program = build_two_node_bayes_net = None  # type: ignore
    extract_patches = random_unit_embeddings = None  # type: ignore
else:
    _MODEL_EXPORTS = [
        "DenseLayerSpec",
        "ConvolutionSpec",
        "GNNLayerSpec",
        "AttentionSpec",
        "build_mlp_program",
        "extract_patches",
        "build_convolution_program",
        "build_gnn_program",
        "build_single_head_attention_program",
        "build_kernel_predictor",
        "build_linear_kernel_program",
        "build_two_node_bayes_net",
        "build_embedding_reasoning_program",
        "random_unit_embeddings",
    ]

__all__ = [
    "Tensor",
    "join",
    "project",
    "step",
    "relu",
    "sigmoid",
    "softmax",
    "Factor",
    "TensorEquation",
    "TensorProgram",
    "TensorStore",
    "build_ancestor_program",
    "TransparentAnalogicalReasoner",
    "build_family_reasoner",
    "RuleTrace",
    "AnalogicalContribution",
    "QueryResult",
    "QueryAnswer",
    *_MODEL_EXPORTS,
]
