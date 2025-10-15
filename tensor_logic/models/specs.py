"""Pydantic specifications for high-level tensor logic programs."""

from __future__ import annotations

from typing import Callable, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


def _non_empty(value: str) -> str:
    if not value or not value.strip():
        raise ValueError("string fields must be non-empty")
    return value


class DenseLayerSpec(BaseModel):
    """Configuration for a dense layer in a tensor logic MLP."""

    weight_name: str = Field(..., description="Name of the weight tensor W[output,input]")
    output_name: str = Field(..., description="Name assigned to the layer output tensor")
    activation: Optional[Callable] = Field(
        default=None,
        description="Optional nonlinearity; defaults to identity if omitted",
    )

    model_config = ConfigDict(arbitrary_types_allowed=True)

    @field_validator("weight_name", "output_name")
    @classmethod
    def _validate_strings(cls, value: str) -> str:
        return _non_empty(value)


class ConvolutionSpec(BaseModel):
    """Specification for a convolution program."""

    filter_name: str = Field(..., description="Name of the filter tensor with axes (dx,dy,ch)")
    patch_name: str = Field(..., description="Name of the precomputed patch tensor")
    output_name: str = Field(..., description="Name assigned to the convolution output")

    @field_validator("filter_name", "patch_name", "output_name")
    @classmethod
    def _validate_strings(cls, value: str) -> str:
        return _non_empty(value)


class GNNLayerSpec(BaseModel):
    """Names of tensors required to build a single graph neural network layer."""

    feature_name: str
    neighbor_name: str
    message_weight_name: str
    mix_weight_name: str
    output_name: str = Field(default="Embedding")
    message_name: str = Field(default="Message")
    aggregated_name: str = Field(default="Aggregated")
    stack_name: str = Field(default="Stack")

    @field_validator(
        "feature_name",
        "neighbor_name",
        "message_weight_name",
        "mix_weight_name",
        "output_name",
        "message_name",
        "aggregated_name",
        "stack_name",
    )
    @classmethod
    def _validate_strings(cls, value: str) -> str:
        return _non_empty(value)


class AttentionSpec(BaseModel):
    """Names of tensors needed for a single-head attention block."""

    input_name: str
    wq_name: str
    wk_name: str
    wv_name: str
    comparison_name: str = Field(default="Comp")
    output_name: str = Field(default="Attention")

    @field_validator(
        "input_name",
        "wq_name",
        "wk_name",
        "wv_name",
        "comparison_name",
        "output_name",
    )
    @classmethod
    def _validate_strings(cls, value: str) -> str:
        return _non_empty(value)
