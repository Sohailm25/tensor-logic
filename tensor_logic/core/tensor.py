from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence, Tuple

import numpy as np


@dataclass(frozen=True)
class Tensor:
    """Tensor with named axes.

    The paper treats tensors as relations with explicit index names. This class stores the
    underlying ``numpy`` data along with the index ordering so that joins and projections can
    align axes by label instead of relying on positional alignment.
    """

    name: str | None
    axes: Tuple[str, ...]
    data: np.ndarray

    def __init__(self, name: str | None, axes: Sequence[str], data: Iterable):
        array = np.asarray(data)
        axes_tuple = tuple(axes)
        if array.ndim != len(axes_tuple):
            raise ValueError(
                "Number of axes must match tensor rank"
            )
        object.__setattr__(self, "name", name)
        object.__setattr__(self, "axes", axes_tuple)
        object.__setattr__(self, "data", array)

    @property
    def shape(self) -> dict[str, int]:
        return {axis: self.data.shape[idx] for idx, axis in enumerate(self.axes)}

    def align_to(self, target_axes: Sequence[str]) -> np.ndarray:
        """Return the data broadcast to ``target_axes`` ordering."""
        data = self.data
        current_axes = list(self.axes)
        # Add missing axes as singleton dimensions in the order they appear.
        for axis in target_axes:
            if axis not in current_axes:
                data = np.expand_dims(data, axis=data.ndim)
                current_axes.append(axis)
        # Reorder to match target_axes.
        permutation = [current_axes.index(axis) for axis in target_axes]
        return np.transpose(data, permutation) if permutation else data

    def with_data(self, data: np.ndarray, axes: Sequence[str] | None = None, name: str | None = None) -> "Tensor":
        """Return a new tensor sharing metadata with updated array/axes."""
        return Tensor(
            name if name is not None else self.name,
            axes if axes is not None else self.axes,
            data,
        )

    def astype(self, dtype) -> "Tensor":
        return Tensor(self.name, self.axes, self.data.astype(dtype))
