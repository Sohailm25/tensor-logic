import numpy as np

from tensor_logic.core import Tensor, TensorStore
from tensor_logic.models.embedding import build_embedding_reasoning_program, random_unit_embeddings


def test_embedding_superposition_recovers_membership():
    rng = np.random.default_rng(42)
    embeddings = random_unit_embeddings("Emb", count=5, dimension=64, rng=rng)
    indicator = Tensor("Indicator", ("x",), np.array([1, 0, 1, 0, 0]))

    store = TensorStore({"Emb": embeddings, "Indicator": indicator})

    program = build_embedding_reasoning_program(store, "Indicator", "Emb")
    program.forward()

    scores = store.get("Query").data

    in_set = scores[[0, 2]]
    out_set = scores[[1, 3, 4]]

    assert np.all(in_set > out_set.mean())
