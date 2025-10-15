from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Iterable, Sequence, TYPE_CHECKING

import numpy as np

from .ops import project
from .tensor import Tensor

if TYPE_CHECKING:
    from .program import TensorStore


@dataclass(frozen=True)
class Factor:
    name: str
    axes: tuple[str, ...]

    def __init__(self, name: str, axes: Sequence[str]):
        object.__setattr__(self, "name", name)
        object.__setattr__(self, "axes", tuple(axes))


Nonlinearity = Callable[[Tensor], Tensor]


class TensorEquation:
    """Represents a tensor equation as described in Section 3 of the paper."""

    def __init__(
        self,
        output: Factor,
        factors: Iterable[Factor],
        nonlinearity: Nonlinearity | None = None,
        combiner: str = "replace",
    ):
        self.output = output
        self.factors = tuple(factors)
        self.nonlinearity = nonlinearity
        self.combiner = combiner
        if not self.factors:
            raise ValueError("TensorEquation requires at least one factor")

    def evaluate(self, store: TensorStore) -> Tensor:
        factor_tensors: list[Tensor] = []
        union_axes: list[str] = []
        for factor in self.factors:
            tensor = store.get(factor.name)
            tensor = ensure_axes(tensor, factor.axes)
            factor_tensors.append(tensor)
            for axis in factor.axes:
                if axis not in union_axes:
                    union_axes.append(axis)

        data = factor_tensors[0].align_to(union_axes)
        for tensor in factor_tensors[1:]:
            data = data * tensor.align_to(union_axes)

        joined = Tensor(name=None, axes=tuple(union_axes), data=data)
        projected = project(joined, self.output.axes)
        result = projected
        if self.nonlinearity is not None:
            result = self.nonlinearity(projected)

        final = Tensor(self.output.name, result.axes, result.data)
        combined = combine(self.combiner, store, final)
        store.set(combined)
        return combined

    def derivative(self, target_name: str, store: TensorStore) -> Tensor:
        matches = [factor for factor in self.factors if factor.name == target_name]
        if not matches:
            raise KeyError(f"Factor '{target_name}' not found in equation")
        if len(matches) > 1:
            raise NotImplementedError("Repeated factors not supported in derivative")
        if self.nonlinearity is not None:
            raise NotImplementedError("Derivative with nonlinearity is not implemented")

        target = matches[0]
        target_tensor = ensure_axes(store.get(target.name), target.axes)
        other_factors = [factor for factor in self.factors if factor is not target]

        if not other_factors:
            ones = np.ones_like(target_tensor.data, dtype=float)
            return Tensor(f"d{self.output.name}_d{target.name}", target.axes, ones)

        union_axes: list[str] = list(target.axes)
        for factor in other_factors:
            for axis in factor.axes:
                if axis not in union_axes:
                    union_axes.append(axis)

        base = target_tensor.align_to(union_axes).astype(float)
        product = np.ones_like(base)
        for factor in other_factors:
            tensor = ensure_axes(store.get(factor.name), factor.axes)
            product *= tensor.align_to(union_axes)

        derivative_tensor = Tensor(name=None, axes=tuple(union_axes), data=product)
        projected = project(derivative_tensor, target.axes)
        return Tensor(f"d{self.output.name}_d{target.name}", projected.axes, projected.data.astype(float))


def combine(strategy: str, store: "TensorStore", candidate: Tensor) -> Tensor:
    if strategy == "replace" or candidate.name not in store:
        return candidate
    existing = store.get(candidate.name)
    if existing.axes != candidate.axes:
        raise ValueError("Cannot combine tensors with different axes")
    if strategy == "add":
        data = existing.data + candidate.data
        return Tensor(existing.name, existing.axes, data)
    if strategy == "or":
        data = np.logical_or(existing.data.astype(bool), candidate.data.astype(bool))
        return Tensor(existing.name, existing.axes, data)
    raise ValueError(f"Unknown combiner '{strategy}'")


def ensure_axes(tensor: Tensor, axes: Sequence[str]) -> Tensor:
    if tensor.axes == tuple(axes):
        return tensor
    if set(tensor.axes) != set(axes):
        raise ValueError(
            f"Tensor '{tensor.name}' axes {tensor.axes} are not compatible with required axes {axes}"
        )
    data = tensor.align_to(axes)
    return Tensor(tensor.name, tuple(axes), data)
