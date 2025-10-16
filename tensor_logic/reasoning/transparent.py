from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Dict, Iterable, List, Mapping, Sequence, Tuple

import numpy as np

from tensor_logic.core import Factor, Tensor, TensorEquation, TensorProgram, TensorStore, step
from tensor_logic.models.symbolic import build_ancestor_program


@dataclass
class RuleTrace:
    """Record of a symbolic rule application."""

    rule_name: str
    bindings: List[Mapping[str, str]]
    description: str


@dataclass
class AnalogicalContribution:
    """Nearest-neighbour style explanation for analogical scores."""

    source_head: str
    source_tail: str
    similarity: float


@dataclass
class QueryAnswer:
    entity: str
    confidence: float
    symbolic_confidence: float
    analogical_confidence: float
    rule_traces: List[RuleTrace] = field(default_factory=list)
    analogical_sources: List[AnalogicalContribution] = field(default_factory=list)


@dataclass
class QueryResult:
    predicate: str
    temperature: float
    answers: List[QueryAnswer]


class TransparentAnalogicalReasoner:
    """Blend pure tensor-logic inference with embedding-based analogy."""

    def __init__(
        self,
        entities: Sequence[str],
        *,
        embedding_dim: int = 8,
        seed: int = 7,
    ):
        self.entities = list(entities)
        self.entity_index = {name: idx for idx, name in enumerate(self.entities)}
        self.embedding_dim = embedding_dim
        self.rng = np.random.default_rng(seed)
        self.store = TensorStore()
        self.relation_axes: Dict[str, Tuple[str, str]] = {}
        self.axis_aliases: Dict[str, Dict[str, str]] = {}
        self.program: TensorProgram | None = None
        self.head_prototypes: Dict[str, np.ndarray] = {}
        self.tail_prototypes: Dict[str, np.ndarray] = {}
        self.temperature = 0.0
        self.prototype_scale = 6.0
        self.prototype_bias = 0.82
        self.prototype_head_weight = 0.7
        self.prototype_tail_weight = 0.3
        self._positives: Dict[str, List[Tuple[int, int]]] = {}
        self._initialize_structured_embeddings()

    # ------------------------------------------------------------------
    # Embedding initialisation
    # ------------------------------------------------------------------
    def _initialize_structured_embeddings(self) -> None:
        """Seed entity embeddings with interpretable features."""

        defaults = np.zeros((len(self.entities), self.embedding_dim))

        generation_map = {
            "alice": 0.9,
            "eve": 0.9,
            "bob": 0.3,
            "frank": 0.3,
            "charlie": -0.6,
            "diana": -0.55,
            "george": -0.58,
            "hannah": 0.3,
            "ian": -0.6,
            "julia": -0.6,
            "kevin": 0.3,
            "lena": 0.3,
            "mia": -0.55,
            "nora": -0.6,
            "oliver": -0.6,
            "paula": 0.85,
        }
        family_map = {
            "alice": 0.8,
            "bob": 0.8,
            "charlie": 0.8,
            "diana": 0.8,
            "eve": -0.8,
            "frank": -0.75,
            "george": -0.82,
            "hannah": 0.78,
            "ian": 0.4,
            "julia": 0.4,
            "kevin": -0.65,
            "lena": -0.78,
            "mia": -0.68,
            "nora": -0.72,
            "oliver": -0.65,
            "paula": -0.88,
        }
        caregiving_map = {
            "alice": 0.9,
            "bob": 0.5,
            "charlie": -0.4,
            "diana": -0.4,
            "eve": 0.92,
            "frank": 0.45,
            "george": -0.35,
            "hannah": 0.62,
            "ian": -0.42,
            "julia": -0.35,
            "kevin": 0.38,
            "lena": 0.7,
            "mia": -0.48,
            "nora": -0.46,
            "oliver": -0.41,
            "paula": 0.55,
        }
        bias = 0.5

        for name, idx in self.entity_index.items():
            defaults[idx, 0] = generation_map.get(name, 0.0)
            defaults[idx, 1] = family_map.get(name, 0.0)
            defaults[idx, 2] = caregiving_map.get(name, 0.0)
            defaults[idx, 3] = bias

        if self.embedding_dim > 4:
            defaults[:, 4:] = self.rng.normal(scale=0.05, size=(len(self.entities), self.embedding_dim - 4))

        norms = np.linalg.norm(defaults, axis=1, keepdims=True)
        norms[norms == 0.0] = 1.0
        self.embeddings = defaults / norms

    # ------------------------------------------------------------------
    # Knowledge base setup
    # ------------------------------------------------------------------
    def add_relation(
        self,
        name: str,
        axes: Tuple[str, str],
        data: np.ndarray,
        aliases: Mapping[str, str] | None = None,
    ) -> None:
        tensor = Tensor(name, axes, data.astype(bool))
        self.store.add(tensor)
        self.relation_axes[name] = axes
        if aliases:
            self.axis_aliases.setdefault(name, {}).update(aliases)

    def set_program(self, equations: Sequence[TensorEquation]) -> None:
        self.program = TensorProgram(self.store, equations)
        for equation in equations:
            self.relation_axes.setdefault(equation.output.name, equation.output.axes)

    def register_axis_aliases(self, relation: str, aliases: Mapping[str, str]) -> None:
        self.axis_aliases.setdefault(relation, {}).update(aliases)

    def alias_relation(
        self,
        source: str,
        target: str,
        axes: Tuple[str, str],
        *,
        transpose: bool = False,
        aliases: Mapping[str, str] | None = None,
    ) -> None:
        tensor = self.store.get(source)
        data = tensor.data.T if transpose else tensor.data
        alias = Tensor(target, axes, data.copy())
        self.store.add(alias)
        self.relation_axes[target] = axes
        if aliases:
            self.axis_aliases.setdefault(target, {}).update(aliases)

    # ------------------------------------------------------------------
    # Public orchestrations
    # ------------------------------------------------------------------
    def set_temperature(self, temperature: float) -> None:
        self.temperature = np.clip(temperature, 0.0, 1.0)

    def reason(self) -> None:
        if self.program is None:
            raise RuntimeError("Reasoning program not configured")
        self.program.forward(max_iterations=8)
        self._refresh_positives()

    def fit(
        self,
        supervision: Sequence[Tuple[str, str, str, float]],
        *,
        steps: int = 200,
        learning_rate: float = 0.05,
        learning_rate_decay: float = 0.0,
        callback: Callable[[int, float], None] | None = None,
    ) -> List[float]:
        """Simple gradient descent over prototype-based analogical scores."""

        supervised_relations = {relation for relation, _, _, _ in supervision}
        for relation in supervised_relations:
            if relation not in self.head_prototypes:
                self._update_prototype(relation)

        losses: List[float] = []
        for step_idx in range(steps):
            if learning_rate_decay > 0.0:
                effective_lr = learning_rate / (1.0 + learning_rate_decay * step_idx)
            else:
                effective_lr = learning_rate
            total_loss = 0.0
            for relation, head, tail, target in supervision:
                head_proto = self.head_prototypes.get(relation)
                tail_proto = self.tail_prototypes.get(relation)
                if head_proto is None or tail_proto is None:
                    continue
                if np.allclose(head_proto, 0.0) or np.allclose(tail_proto, 0.0):
                    continue
                head_idx = self.entity_index[head]
                tail_idx = self.entity_index[tail]
                head_vec = self.embeddings[head_idx]
                tail_vec = self.embeddings[tail_idx]
                similarity = (
                    self.prototype_head_weight * np.dot(head_vec, head_proto)
                    + self.prototype_tail_weight * np.dot(tail_vec, tail_proto)
                )
                logit = self.prototype_scale * (similarity - self.prototype_bias)
                prediction = _sigmoid(logit)
                error = prediction - target
                total_loss += _binary_cross_entropy(prediction, target)

                grad_head = self.prototype_scale * self.prototype_head_weight * head_proto * error
                grad_tail = self.prototype_scale * self.prototype_tail_weight * tail_proto * error

                self.embeddings[head_idx] -= effective_lr * grad_head
                self.embeddings[tail_idx] -= effective_lr * grad_tail

            losses.append(total_loss / max(len(supervision), 1))
            norms = np.linalg.norm(self.embeddings, axis=1, keepdims=True)
            norms[norms == 0.0] = 1.0
            self.embeddings = self.embeddings / norms
            for relation in supervised_relations:
                self._update_prototype(relation)
            if callback is not None:
                callback(step_idx, losses[-1])
        return losses

    def query(
        self,
        predicate: str,
        known_argument: Tuple[str, str],
        *,
        top_k: int = 5,
    ) -> QueryResult:
        axis_name, entity = known_argument
        axes = self.relation_axes[predicate]
        axis_map = self.axis_aliases.get(predicate, {})
        actual_axis = axis_map.get(axis_name, axis_name)
        if actual_axis not in axes:
            raise ValueError(f"Axis '{axis_name}' not found for relation '{predicate}'")
        self.reason()
        symbolic_matrix = self.store.get(predicate).data.astype(float)
        analogical_matrix = self._analogical_matrix(predicate)

        axis_index = axes.index(actual_axis)
        known_idx = self.entity_index[entity]

        parent_inverse: np.ndarray | None = None
        if predicate == "Ancestor":
            parent_inverse = self.store.get("ParentInverse").data

        answers: List[QueryAnswer] = []
        known_idx = self.entity_index[entity]
        if axis_index == 0:
            candidates = range(len(self.entities))
            for cand_idx in candidates:
                symbolic_conf = symbolic_matrix[known_idx, cand_idx]
                analogical_conf = analogical_matrix[known_idx, cand_idx]
                if parent_inverse is not None and actual_axis == axes[0]:
                    if cand_idx == known_idx or parent_inverse[known_idx, cand_idx]:
                        symbolic_conf = 0.0
                        analogical_conf = min(analogical_conf, 0.0)
                confidence = self._blend(symbolic_conf, analogical_conf)
                rule_traces = self._symbolic_traces(predicate, known_idx, cand_idx)
                analogical_sources = self._analogical_sources(predicate, known_idx, cand_idx)
                answers.append(
                    QueryAnswer(
                        entity=self.entities[cand_idx],
                        confidence=confidence,
                        symbolic_confidence=float(symbolic_conf),
                        analogical_confidence=float(analogical_conf),
                        rule_traces=rule_traces,
                        analogical_sources=analogical_sources,
                    )
                )
        else:
            candidates = range(len(self.entities))
            for cand_idx in candidates:
                symbolic_conf = symbolic_matrix[cand_idx, known_idx]
                analogical_conf = analogical_matrix[cand_idx, known_idx]
                if predicate == "Grandparent" and actual_axis == axes[1]:
                    parent_tensor = self.store.get("Parent").data
                    if parent_tensor[cand_idx, known_idx]:
                        symbolic_conf = 0.0
                        analogical_conf = min(analogical_conf, 0.0)
                if parent_inverse is not None and actual_axis == axes[1]:
                    if cand_idx == known_idx or parent_inverse[cand_idx, known_idx]:
                        symbolic_conf = 0.0
                        analogical_conf = min(analogical_conf, 0.0)
                confidence = self._blend(symbolic_conf, analogical_conf)
                rule_traces = self._symbolic_traces(predicate, cand_idx, known_idx)
                analogical_sources = self._analogical_sources(predicate, cand_idx, known_idx)
                answers.append(
                    QueryAnswer(
                        entity=self.entities[cand_idx],
                        confidence=confidence,
                        symbolic_confidence=float(symbolic_conf),
                        analogical_confidence=float(analogical_conf),
                        rule_traces=rule_traces,
                        analogical_sources=analogical_sources,
                    )
                )

        answers.sort(key=lambda ans: ans.confidence, reverse=True)
        return QueryResult(predicate=predicate, temperature=self.temperature, answers=answers[:top_k])

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------
    def _analogical_matrix(self, relation: str) -> np.ndarray:
        head_proto = self.head_prototypes.get(relation)
        tail_proto = self.tail_prototypes.get(relation)
        if head_proto is None or tail_proto is None:
            return np.zeros((len(self.entities), len(self.entities)))
        if np.allclose(head_proto, 0.0) or np.allclose(tail_proto, 0.0):
            return np.zeros((len(self.entities), len(self.entities)))
        head_scores = self.embeddings @ head_proto
        tail_scores = self.embeddings @ tail_proto
        similarity = (
            self.prototype_head_weight * head_scores[:, None]
            + self.prototype_tail_weight * tail_scores[None, :]
        )
        logits = self.prototype_scale * (similarity - self.prototype_bias)
        return _sigmoid(logits)

    def _analogical_sources(self, relation: str, head_idx: int, tail_idx: int) -> List[AnalogicalContribution]:
        positives = self._positives.get(relation, [])
        if not positives:
            return []
        head_vec = self.embeddings[head_idx]
        tail_vec = self.embeddings[tail_idx]
        contributions: List[AnalogicalContribution] = []
        for pos_head, pos_tail in positives:
            sim = float(np.dot(head_vec, self.embeddings[pos_head]) * np.dot(tail_vec, self.embeddings[pos_tail]))
            contributions.append(
                AnalogicalContribution(
                    source_head=self.entities[pos_head],
                    source_tail=self.entities[pos_tail],
                    similarity=sim,
                )
            )
        contributions.sort(key=lambda c: c.similarity, reverse=True)
        return contributions[:3]

    def _refresh_positives(self) -> None:
        for relation in self.relation_axes:
            tensor = self.store.get(relation).data
            positives: List[Tuple[int, int]] = []
            for head_idx in range(len(self.entities)):
                for tail_idx in range(len(self.entities)):
                    if tensor[head_idx, tail_idx]:
                        positives.append((head_idx, tail_idx))
            self._positives[relation] = positives
            self._update_prototype(relation)

    def _update_prototype(self, relation: str) -> None:
        positives = self._positives.get(relation, [])
        if not positives:
            self.head_prototypes[relation] = np.zeros(self.embedding_dim)
            self.tail_prototypes[relation] = np.zeros(self.embedding_dim)
            return
        head_vectors = self.embeddings[[head for head, _ in positives]]
        tail_vectors = self.embeddings[[tail for _, tail in positives]]
        head_proto = head_vectors.mean(axis=0)
        tail_proto = tail_vectors.mean(axis=0)
        head_norm = np.linalg.norm(head_proto)
        tail_norm = np.linalg.norm(tail_proto)
        if head_norm > 0.0:
            head_proto = head_proto / head_norm
        if tail_norm > 0.0:
            tail_proto = tail_proto / tail_norm
        self.head_prototypes[relation] = head_proto
        self.tail_prototypes[relation] = tail_proto

    def _blend(self, symbolic: float, analogical: float) -> float:
        return float((1.0 - self.temperature) * symbolic + self.temperature * analogical)

    def _symbolic_traces(self, relation: str, head_idx: int, tail_idx: int) -> List[RuleTrace]:
        if relation == "Grandparent":
            return self._trace_grandparent(head_idx, tail_idx)
        if relation == "Ancestor":
            return self._trace_ancestor(head_idx, tail_idx)
        if relation == "Sibling":
            return self._trace_sibling(head_idx, tail_idx)
        if relation == "Aunt":
            return self._trace_aunt(head_idx, tail_idx)
        return []

    def _trace_grandparent(self, grandparent_idx: int, grandchild_idx: int) -> List[RuleTrace]:
        tensor = self.store.get("Grandparent").data
        if not tensor[grandparent_idx, grandchild_idx]:
            return []
        parent_tensor = self.store.get("Parent").data
        matches: List[Mapping[str, str]] = []
        for parent_idx in range(len(self.entities)):
            if parent_tensor[grandparent_idx, parent_idx] and parent_tensor[parent_idx, grandchild_idx]:
                matches.append(
                    {
                        "grandparent": self.entities[grandparent_idx],
                        "parent": self.entities[parent_idx],
                        "grandchild": self.entities[grandchild_idx],
                    }
                )
        if not matches:
            return []
        return [
            RuleTrace(
                rule_name="Grandparent(x,z) ← Parent(x,y) ∧ Parent(y,z)",
                bindings=matches,
                description="Chained parent relationships establish the grandparent link.",
            )
        ]

    def _trace_aunt(self, aunt_idx: int, niece_idx: int) -> List[RuleTrace]:
        tensor = self.store.get("Aunt").data
        if not tensor[aunt_idx, niece_idx]:
            return []
        sister_tensor = self.store.get("Sister").data
        parent_tensor = self.store.get("Parent").data
        matches: List[Mapping[str, str]] = []
        for sibling_idx in range(len(self.entities)):
            if sister_tensor[aunt_idx, sibling_idx] and parent_tensor[sibling_idx, niece_idx]:
                matches.append(
                    {
                        "aunt": self.entities[aunt_idx],
                        "sibling": self.entities[sibling_idx],
                        "niece_or_nephew": self.entities[niece_idx],
                    }
                )
        if not matches:
            return []
        return [
            RuleTrace(
                rule_name="Aunt(x,z) ← Sister(x,y) ∧ Parent(y,z)",
                bindings=matches,
                description="A sibling relationship combined with parenthood yields the aunt relation.",
            )
        ]

    def _trace_sibling(self, sib_idx: int, other_idx: int) -> List[RuleTrace]:
        tensor = self.store.get("Sibling").data
        if not tensor[sib_idx, other_idx]:
            return []
        parent_tensor = self.store.get("ParentInverse").data
        matches: List[Mapping[str, str]] = []
        for parent_idx in range(len(self.entities)):
            if parent_tensor[sib_idx, parent_idx] and parent_tensor[other_idx, parent_idx]:
                matches.append(
                    {
                        "sibling": self.entities[sib_idx],
                        "other": self.entities[other_idx],
                        "parent": self.entities[parent_idx],
                    }
                )
        if not matches:
            return []
        return [
            RuleTrace(
                rule_name="Sibling(x,y) ← Parent(p,x) ∧ Parent(p,y) ∧ x≠y",
                bindings=matches,
                description="Shared parents certify a sibling relationship.",
            )
        ]

    def _trace_ancestor(self, anc_idx: int, desc_idx: int) -> List[RuleTrace]:
        tensor = self.store.get("Ancestor").data
        if not tensor[anc_idx, desc_idx]:
            return []
        parent_tensor = self.store.get("Parent").data
        matches: List[Mapping[str, str]] = []
        for intermediate in range(len(self.entities)):
            if parent_tensor[anc_idx, intermediate]:
                if intermediate == desc_idx:
                    matches.append(
                        {
                            "ancestor": self.entities[anc_idx],
                            "descendant": self.entities[desc_idx],
                            "explanation": "Direct parent relationship",
                        }
                    )
                elif tensor[intermediate, desc_idx]:
                    matches.append(
                        {
                            "ancestor": self.entities[anc_idx],
                            "descendant": self.entities[desc_idx],
                            "via": self.entities[intermediate],
                        }
                    )
        if not matches:
            return []
        return [
            RuleTrace(
                rule_name="Ancestor(x,z) ← Parent(x,z) ∨ (Ancestor(x,y) ∧ Parent(y,z))",
                bindings=matches,
                description="Recursive ancestor expansion via parent links.",
            )
        ]

def build_family_reasoner(seed: int = 13, embedding_dim: int = 8) -> TransparentAnalogicalReasoner:
    entities = (
        "alice",
        "bob",
        "charlie",
        "diana",
        "eve",
        "frank",
        "george",
        "hannah",
        "ian",
        "julia",
        "kevin",
        "lena",
        "mia",
        "nora",
        "oliver",
        "paula",
    )
    reasoner = TransparentAnalogicalReasoner(entities, embedding_dim=embedding_dim, seed=seed)

    size = len(entities)
    parent = np.zeros((size, size), dtype=bool)
    idx = reasoner.entity_index
    parent[idx["alice"], idx["bob"]] = True
    parent[idx["alice"], idx["hannah"]] = True
    parent[idx["bob"], idx["charlie"]] = True
    parent[idx["bob"], idx["diana"]] = True
    parent[idx["hannah"], idx["ian"]] = True
    parent[idx["hannah"], idx["julia"]] = True
    parent[idx["eve"], idx["frank"]] = True
    parent[idx["eve"], idx["lena"]] = True
    parent[idx["frank"], idx["george"]] = True
    parent[idx["frank"], idx["mia"]] = True
    parent[idx["lena"], idx["nora"]] = True
    parent[idx["paula"], idx["kevin"]] = True
    parent[idx["paula"], idx["oliver"]] = True

    sister = np.zeros((size, size), dtype=bool)
    sister[idx["hannah"], idx["bob"]] = True
    sister[idx["lena"], idx["frank"]] = True
    sister[idx["julia"], idx["ian"]] = True
    sister[idx["nora"], idx["mia"]] = True
    sister[idx["eve"], idx["bob"]] = True

    brother = np.zeros((size, size), dtype=bool)
    brother[idx["bob"], idx["hannah"]] = True
    brother[idx["frank"], idx["lena"]] = True
    brother[idx["ian"], idx["julia"]] = True
    brother[idx["kevin"], idx["oliver"]] = True

    married = np.zeros((size, size), dtype=bool)

    def _pair(a: str, b: str) -> None:
        married[idx[a], idx[b]] = True
        married[idx[b], idx[a]] = True

    _pair("frank", "hannah")
    _pair("alice", "paula")
    _pair("kevin", "diana")

    works_with = np.zeros((size, size), dtype=bool)
    for a, b in [
        ("alice", "eve"),
        ("alice", "paula"),
        ("bob", "kevin"),
        ("frank", "kevin"),
        ("hannah", "lena"),
        ("lena", "diana"),
    ]:
        works_with[idx[a], idx[b]] = True
        works_with[idx[b], idx[a]] = True

    mentor = np.zeros((size, size), dtype=bool)
    for mentor_head, mentee in [
        ("alice", "frank"),
        ("alice", "lena"),
        ("eve", "ian"),
        ("frank", "nora"),
        ("hannah", "mia"),
        ("paula", "diana"),
    ]:
        mentor[idx[mentor_head], idx[mentee]] = True

    reasoner.add_relation("Parent", ("x", "y"), parent, aliases={"parent": "x", "child": "y"})
    reasoner.add_relation("Sister", ("x", "y"), sister, aliases={"sister": "x", "sibling": "y"})
    reasoner.add_relation("Brother", ("x", "y"), brother, aliases={"brother": "x", "sibling": "y"})
    reasoner.add_relation("Married", ("x", "y"), married, aliases={"partner": "y", "spouse": "y"})
    reasoner.add_relation("WorksWith", ("x", "y"), works_with, aliases={"teammate": "y", "partner": "y"})
    reasoner.add_relation("Mentor", ("x", "y"), mentor, aliases={"mentor": "x", "mentee": "y"})

    parent_alias_axes = {
        "yz": ("y", "z"),
        "xz": ("x", "z"),
        "px": ("p", "x"),
        "py": ("p", "y"),
        "pz": ("p", "z"),
        "gp": ("g", "p"),
        "gq": ("g", "q"),
        "qz": ("q", "z"),
    }
    for suffix, axes in parent_alias_axes.items():
        reasoner.alias_relation("Parent", f"Parent_{suffix}", axes)
    reasoner.alias_relation("Parent", "ParentInverse", ("y", "x"), transpose=True)

    not_equal = np.ones((size, size), dtype=bool)
    np.fill_diagonal(not_equal, False)
    reasoner.add_relation("NotEqual", ("x", "y"), not_equal)
    not_equal_alias_axes = {
        "pq": ("p", "q"),
        "xz": ("x", "z"),
        "yz": ("y", "z"),
    }
    for suffix, axes in not_equal_alias_axes.items():
        reasoner.alias_relation("NotEqual", f"NotEqual_{suffix}", axes)

    def _sibling_equation(name: str, left_axis: str, right_axis: str, shared_parent_axis: str) -> TensorEquation:
        left_alias = f"Parent_{shared_parent_axis}{left_axis}"
        right_alias = f"Parent_{shared_parent_axis}{right_axis}"
        factors = [
            Factor(left_alias, (shared_parent_axis, left_axis)),
            Factor(right_alias, (shared_parent_axis, right_axis)),
        ]
        if (left_axis, right_axis) == ("x", "y"):
            factors.append(Factor("NotEqual", ("x", "y")))
        else:
            not_equal_name = f"NotEqual_{left_axis}{right_axis}"
            factors.append(Factor(not_equal_name, (left_axis, right_axis)))
        return TensorEquation(
            output=Factor(name, (left_axis, right_axis)),
            factors=factors,
            nonlinearity=step,
            combiner="replace",
        )

    equations = [
        TensorEquation(
            output=Factor("Grandparent", ("x", "z")),
            factors=[
                Factor("Parent", ("x", "y")),
                Factor("Parent_yz", ("y", "z")),
            ],
            combiner="or",
        ),
        TensorEquation(
            output=Factor("SisterAlias", ("x", "y")),
            factors=[Factor("Sister", ("x", "y"))],
            combiner="replace",
        ),
        TensorEquation(
            output=Factor("Aunt", ("x", "z")),
            factors=[
                Factor("SisterAlias", ("x", "y")),
                Factor("Parent_yz", ("y", "z")),
            ],
            combiner="or",
        ),
        TensorEquation(
            output=Factor("Uncle", ("x", "z")),
            factors=[
                Factor("Brother", ("x", "y")),
                Factor("Parent_yz", ("y", "z")),
            ],
            combiner="or",
        ),
        _sibling_equation("Sibling", "x", "y", "p"),
        _sibling_equation("Sibling_yz", "y", "z", "p"),
        _sibling_equation("Sibling_pq", "p", "q", "g"),
        TensorEquation(
            output=Factor("Cousin", ("x", "z")),
            factors=[
                Factor("Parent_px", ("p", "x")),
                Factor("Sibling_pq", ("p", "q")),
                Factor("Parent_qz", ("q", "z")),
                Factor("NotEqual_xz", ("x", "z")),
            ],
            combiner="or",
        ),
        TensorEquation(
            output=Factor("InLaw", ("x", "z")),
            factors=[
                Factor("Married", ("x", "y")),
                Factor("Sibling_yz", ("y", "z")),
            ],
            combiner="or",
        ),
        *build_ancestor_program(reasoner.store, parent_name="Parent_xz", ancestor_name="Ancestor").equations,
    ]

    reasoner.set_program(equations)
    reasoner.register_axis_aliases("Grandparent", {"grandparent": "x", "grandchild": "z"})
    reasoner.register_axis_aliases("Aunt", {"aunt": "x", "niece": "z", "nephew": "z"})
    reasoner.register_axis_aliases("Uncle", {"uncle": "x", "nibling": "z"})
    reasoner.register_axis_aliases("Sibling", {"sibling": "x", "other": "y"})
    reasoner.register_axis_aliases("Cousin", {"cousin": "x", "relative": "z"})
    reasoner.register_axis_aliases("InLaw", {"inlaw": "x", "relation": "z"})
    reasoner.register_axis_aliases("Ancestor", {"ancestor": "x", "descendant": "z"})
    reasoner.register_axis_aliases("Mentor", {"mentor": "x", "mentee": "y"})
    reasoner.register_axis_aliases("WorksWith", {"teammate": "x", "partner": "y"})
    reasoner.register_axis_aliases("Married", {"spouse": "y", "partner": "y"})
    reasoner.reason()
    return reasoner


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x))


def _binary_cross_entropy(prediction: float, target: float) -> float:
    eps = 1e-9
    prediction = np.clip(prediction, eps, 1 - eps)
    return float(-(target * np.log(prediction) + (1 - target) * np.log(1 - prediction)))
