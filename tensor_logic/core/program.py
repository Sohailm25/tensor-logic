"""Execution engine for tensor logic equations."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, Iterator, Mapping, Sequence, Set

import numpy as np

from .equation import Factor, TensorEquation, ensure_axes
from .tensor import Tensor


class TensorStore:
    """In-memory mapping from tensor names to tensors."""

    def __init__(self, tensors: Mapping[str, Tensor] | None = None):
        self._tensors: Dict[str, Tensor] = {}
        if tensors:
            for tensor in tensors.values():
                self.add(tensor)

    def add(self, tensor: Tensor) -> None:
        if tensor.name is None:
            raise ValueError("Cannot add anonymous tensor to store")
        self._tensors[tensor.name] = tensor

    def get(self, name: str) -> Tensor:
        if name not in self._tensors:
            raise KeyError(f"Tensor '{name}' not found")
        return self._tensors[name]

    def set(self, tensor: Tensor) -> None:
        self.add(tensor)

    def items(self) -> Iterable[tuple[str, Tensor]]:
        return self._tensors.items()

    def __contains__(self, name: str) -> bool:
        return name in self._tensors

    def __getitem__(self, name: str) -> Tensor:
        return self.get(name)

    def __iter__(self) -> Iterator[str]:
        return iter(self._tensors)


class TensorProgram:
    """Collection of tensor equations with forward/backward inference."""

    def __init__(self, store: TensorStore, equations: Sequence[TensorEquation]):
        self.store = store
        self.equations = tuple(equations)
        self._equations_by_output: Dict[str, list[TensorEquation]] = {}
        for equation in self.equations:
            self._equations_by_output.setdefault(equation.output.name, []).append(equation)

    def forward(self, max_iterations: int | None = None) -> None:
        iteration = 0
        while True:
            any_changed = False
            iteration += 1
            for equation in self.equations:
                prev = self.store.get(equation.output.name) if equation.output.name in self.store else None
                result = equation.evaluate(self.store)
                if prev is None or not np.array_equal(prev.data, result.data):
                    any_changed = True
            if not any_changed or (max_iterations is not None and iteration >= max_iterations):
                break

    def backward_query(self, target: Factor) -> Tensor:
        return self._backward_query(target, seen=set())

    def _backward_query(self, target: Factor, seen: Set[str]) -> Tensor:
        if target.name in self.store:
            tensor = ensure_axes(self.store.get(target.name), target.axes)
            self.store.set(tensor)
            return tensor

        if target.name in seen:
            raise RecursionError(f"Recursive dependency detected for '{target.name}'")
        seen.add(target.name)

        equations = self._equations_by_output.get(target.name, [])
        if not equations:
            raise KeyError(f"No rule or fact available for tensor '{target.name}'")

        result_tensor: Tensor | None = None
        for equation in equations:
            for factor in equation.factors:
                if factor.name == target.name:
                    continue
                if factor.name not in self.store:
                    self._backward_query(factor, seen)
            result_tensor = equation.evaluate(self.store)

        seen.remove(target.name)
        if result_tensor is None:
            raise KeyError(f"Failed to derive tensor '{target.name}'")
        return result_tensor
