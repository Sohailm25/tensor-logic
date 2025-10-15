import numpy as np

from tensor_logic.core import Tensor, TensorStore
from tensor_logic.models.graphical import build_two_node_bayes_net


def test_bayes_net_marginal_matches_reference():
    prior = Tensor("Prior", ("a",), np.array([0.7, 0.3]))
    cpt = Tensor(
        "CPT",
        ("a", "b"),
        np.array(
            [
                [0.2, 0.8],
                [0.6, 0.4],
            ]
        ),
    )

    store = TensorStore({"Prior": prior, "CPT": cpt})
    program = build_two_node_bayes_net(store, "Prior", "CPT")
    program.forward()

    joint = np.outer(prior.data, np.ones(cpt.data.shape[1]))
    joint *= cpt.data
    expected_marginal = joint.sum(axis=0)

    np.testing.assert_allclose(store.get("Marginal").data, expected_marginal)
