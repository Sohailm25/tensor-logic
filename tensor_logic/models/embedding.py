"""Embedding-space reasoning utilities (Section 5)."""

import numpy as np

from tensor_logic.core import Factor, Tensor, TensorEquation, TensorProgram, TensorStore


def random_unit_embeddings(name: str, count: int, dimension: int, rng: np.random.Generator) -> Tensor:
    vectors = rng.normal(size=(count, dimension))
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    vectors /= norms
    return Tensor(name, ("x", "d"), vectors)


def build_embedding_reasoning_program(
    store: TensorStore,
    indicator_name: str,
    embedding_name: str,
    superposition_name: str = "Superposition",
    query_name: str = "Query",
) -> TensorProgram:
    super_eq = TensorEquation(
        output=Factor(superposition_name, ("d",)),
        factors=[
            Factor(indicator_name, ("x",)),
            Factor(embedding_name, ("x", "d")),
        ],
    )
    query_eq = TensorEquation(
        output=Factor(query_name, ("x",)),
        factors=[
            Factor(superposition_name, ("d",)),
            Factor(embedding_name, ("x", "d")),
        ],
    )
    return TensorProgram(store, [super_eq, query_eq])
