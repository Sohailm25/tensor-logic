"""Primitive tensor operations used throughout tensor logic programs."""

from __future__ import annotations

from typing import Sequence

import numpy as np

from .tensor import Tensor


def join(left: Tensor, right: Tensor, name: str | None = None) -> Tensor:
    """Tensor join as defined in the paper (Section 3.1)."""
    union_axes: list[str] = list(left.axes)
    for axis in right.axes:
        if axis not in union_axes:
            union_axes.append(axis)
    aligned_left = left.align_to(union_axes)
    aligned_right = right.align_to(union_axes)
    data = np.multiply(aligned_left, aligned_right)
    return Tensor(name, tuple(union_axes), data)


def project(tensor: Tensor, axes: Sequence[str], name: str | None = None) -> Tensor:
    """Project ``tensor`` onto ``axes`` by summing out the others."""
    keep_axes = tuple(axes)
    axes_to_sum = [idx for idx, axis in enumerate(tensor.axes) if axis not in keep_axes]
    data = tensor.data
    if axes_to_sum:
        data = data.sum(axis=tuple(axes_to_sum))
    remaining_axes = [axis for axis in tensor.axes if axis in keep_axes]
    if remaining_axes != list(keep_axes):
        permutation = [remaining_axes.index(axis) for axis in keep_axes]
        data = np.transpose(data, permutation)
    return Tensor(name, keep_axes, data)


def step(tensor: Tensor, threshold: float = 0.0, name: str | None = None) -> Tensor:
    """Elementwise Heaviside step function."""
    data = (tensor.data > threshold).astype(bool)
    return Tensor(name or tensor.name, tensor.axes, data)


def relu(tensor: Tensor, name: str | None = None) -> Tensor:
    """Elementwise rectified linear unit."""
    data = np.maximum(tensor.data, 0)
    return Tensor(name or tensor.name, tensor.axes, data)


def sigmoid(tensor: Tensor, name: str | None = None) -> Tensor:
    data = 1.0 / (1.0 + np.exp(-tensor.data))
    return Tensor(name or tensor.name, tensor.axes, data)


def softmax(tensor: Tensor, axis: str, name: str | None = None) -> Tensor:
    """Softmax along a named axis."""
    if axis not in tensor.axes:
        raise ValueError(f"Axis '{axis}' not found in tensor {tensor.axes}")
    axis_index = tensor.axes.index(axis)
    shifted = tensor.data - np.max(tensor.data, axis=axis_index, keepdims=True)
    exps = np.exp(shifted)
    sums = np.sum(exps, axis=axis_index, keepdims=True)
    data = exps / sums
    return Tensor(name or tensor.name, tensor.axes, data)
