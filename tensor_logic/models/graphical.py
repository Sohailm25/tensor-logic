"""Probabilistic graphical models in tensor logic (Section 4.4)."""

import numpy as np

from tensor_logic.core import Factor, Tensor, TensorEquation, TensorProgram, TensorStore


def build_two_node_bayes_net(
    store: TensorStore,
    prior_name: str,
    cpt_name: str,
    joint_name: str = "Joint",
    marginal_name: str = "Marginal",
) -> TensorProgram:
    prior = store.get(prior_name)
    cpt = store.get(cpt_name)
    if prior.axes != ("a",):
        raise ValueError("Prior must have axes ('a',)")
    if cpt.axes != ("a", "b"):
        raise ValueError("Conditional must have axes ('a','b')")

    all_a_name = "AllA"
    if all_a_name not in store:
        store.add(Tensor(all_a_name, ("a",), np.ones_like(prior.data)))

    joint_eq = TensorEquation(
        output=Factor(joint_name, ("a", "b")),
        factors=[
            Factor(prior_name, ("a",)),
            Factor(cpt_name, ("a", "b")),
        ],
    )

    marginal_eq = TensorEquation(
        output=Factor(marginal_name, ("b",)),
        factors=[
            Factor(joint_name, ("a", "b")),
            Factor(all_a_name, ("a",)),
        ],
    )

    return TensorProgram(store, [joint_eq, marginal_eq])
