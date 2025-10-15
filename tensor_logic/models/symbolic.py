"""Symbolic reasoning constructs (Section 4.2)."""

import numpy as np

from tensor_logic.core import Factor, Tensor, TensorEquation, TensorProgram, TensorStore


def build_ancestor_program(
    store: TensorStore,
    parent_name: str = "Parent",
    ancestor_name: str = "Ancestor",
) -> TensorProgram:
    parent_tensor = store.get(parent_name)
    parent_xy = f"{parent_name}_xy"
    if parent_xy not in store:
        store.add(Tensor(parent_xy, ("x", "y"), parent_tensor.data))

    size = parent_tensor.data.shape[0]
    identity_yx = "Identity_yx"
    if identity_yx not in store:
        store.add(Tensor(identity_yx, ("y", "x"), np.eye(size, dtype=bool)))

    ancestor_yz = f"{ancestor_name}_yz"

    base = TensorEquation(
        output=Factor(ancestor_name, ("x", "z")),
        factors=[Factor(parent_name, ("x", "z"))],
        combiner="or",
    )
    alias = TensorEquation(
        output=Factor(ancestor_yz, ("y", "z")),
        factors=[
            Factor(identity_yx, ("y", "x")),
            Factor(ancestor_name, ("x", "z")),
        ],
        combiner="replace",
    )
    recursive = TensorEquation(
        output=Factor(ancestor_name, ("x", "z")),
        factors=[
            Factor(parent_xy, ("x", "y")),
            Factor(ancestor_yz, ("y", "z")),
        ],
        combiner="or",
    )
    return TensorProgram(store, [base, alias, recursive])
