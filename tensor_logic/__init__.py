"""Tensor Logic community learning package."""

from .core.equation import Factor, TensorEquation
from .core.ops import join, project, relu, sigmoid, softmax, step
from .core.program import TensorProgram, TensorStore
from .core.tensor import Tensor
from .models import (
    AttentionSpec,
    ConvolutionSpec,
    DenseLayerSpec,
    GNNLayerSpec,
    build_ancestor_program,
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
    "DenseLayerSpec",
    "ConvolutionSpec",
    "GNNLayerSpec",
    "AttentionSpec",
    "build_mlp_program",
    "extract_patches",
    "build_convolution_program",
    "build_gnn_program",
    "build_single_head_attention_program",
    "build_ancestor_program",
    "build_kernel_predictor",
    "build_linear_kernel_program",
    "build_two_node_bayes_net",
    "build_embedding_reasoning_program",
    "random_unit_embeddings",
]
