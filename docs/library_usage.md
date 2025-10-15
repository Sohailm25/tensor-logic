# Tensor Logic Library Usage Guide

This guide offers copy-paste snippets showcasing common workflows. All examples assume
`from tensor_logic import Tensor, TensorStore, TensorProgram`.

## 1. Multilayer Perceptron
```python
from tensor_logic.models.neural import DenseLayerSpec, build_mlp_program

store = TensorStore()
store.add(Tensor("X", ("i",), [1.0, -2.0, 0.5]))
store.add(Tensor("W1", ("h", "i"), [[0.5, -0.3, 0.8], [-0.2, 0.4, 0.1]]))
store.add(Tensor("W2", ("o", "h"), [[1.0, -1.5]]))

program = build_mlp_program(
    store=store,
    input_name="X",
    input_axes=("i",),
    layer_specs=[
        {"weight_name": "W1", "output_name": "Hidden"},
        {"weight_name": "W2", "output_name": "Output"},
    ],
)
program.forward()
print(store.get("Output").data)
```

## 2. Convolutional Layer
```python
from tensor_logic.models.neural import ConvolutionSpec, build_convolution_program, extract_patches

image = Tensor("Image", ("x", "y", "ch"), [[[1], [2], [0]], [[0], [1], [3]], [[2], [1], [0]]])
filter_bank = Tensor("Filter", ("dx", "dy", "ch"), [[[1], [0.5]], [[-1], [2]]])
store = TensorStore({"Image": image, "Filter": filter_bank})
store.add(extract_patches(image, filter_height=2, filter_width=2))

conv_program = build_convolution_program(store, ConvolutionSpec(filter_name="Filter", patch_name="Patch", output_name="Conv"))
conv_program.forward()
print(store.get("Conv").data)
```

## 3. Graph Neural Network Layer
```python
from tensor_logic.models.neural import GNNLayerSpec, build_gnn_program

store = TensorStore({
    "Features": Tensor("Features", ("n", "f"), [[1.0, 0.0], [0.5, 1.0], [0.0, 1.5]]),
    "Neigh": Tensor("Neigh", ("n", "n_prime"), [[0, 1, 0], [1, 0, 1], [0, 1, 0]]),
    "Wmsg": Tensor("Wmsg", ("d", "f"), [[0.6, -0.4], [0.2, 0.8]]),
    "Wmix": Tensor("Wmix", ("out", "src", "d"), [[[1.0, 0.5], [0.3, -0.1]], [[-0.2, 0.4], [0.6, 0.7]]]),
})

gnn_program = build_gnn_program(store, GNNLayerSpec(feature_name="Features", neighbor_name="Neigh", message_weight_name="Wmsg", mix_weight_name="Wmix", output_name="EmbNext"))
gnn_program.forward(max_iterations=2)
print(store.get("EmbNext").data)
```

## 4. Symbolic Ancestor Reasoning
```python
from tensor_logic.models.symbolic import build_ancestor_program

parent = Tensor("Parent", ("x", "z"), [[0, 1, 0], [0, 0, 1], [0, 0, 0]])
store = TensorStore({"Parent": parent})
ancestor_program = build_ancestor_program(store)
ancestor_program.forward(max_iterations=5)
print(store.get("Ancestor").data)
```

## 5. Kernel Machine Prediction
```python
from tensor_logic.models.kernel import build_kernel_predictor, build_linear_kernel_program

store = TensorStore({
    "Support": Tensor("Support", ("i", "j"), [[1.0, 0.5], [-0.2, 0.3]]),
    "Query": Tensor("Query", ("q", "j"), [[0.1, 0.9], [0.5, -0.4]]),
    "Alpha": Tensor("Alpha", ("i",), [0.7, -0.3]),
    "Label": Tensor("Label", ("i",), [1.0, -1.0]),
})

kernel_program = build_linear_kernel_program(store, "Query", "Support")
kernel_program.forward()
predictor_program = build_kernel_predictor(store, "Kernel", "Alpha", "Label")
predictor_program.forward()
print(store.get("Score").data)
```

## 6. Bayesian Marginal Inference
```python
from tensor_logic.models.graphical import build_two_node_bayes_net

store = TensorStore({
    "Prior": Tensor("Prior", ("a",), [0.7, 0.3]),
    "CPT": Tensor("CPT", ("a", "b"), [[0.2, 0.8], [0.6, 0.4]]),
})

bayes_program = build_two_node_bayes_net(store, "Prior", "CPT")
bayes_program.forward()
print(store.get("Marginal").data)
```

## 7. Embedding-Space Membership
```python
from tensor_logic.models.embedding import build_embedding_reasoning_program, random_unit_embeddings

rng = np.random.default_rng(42)
store = TensorStore({
    "Emb": random_unit_embeddings("Emb", count=5, dimension=64, rng=rng),
    "Indicator": Tensor("Indicator", ("x",), [1, 0, 1, 0, 0]),
})

embed_program = build_embedding_reasoning_program(store, "Indicator", "Emb")
embed_program.forward()
print(store.get("Query").data)
```

## Tips
- Specs accept either Pydantic model instances or dictionaries (validated automatically).
- `TensorStore` holds the current state; call `program.forward()` repeatedly to reach a fixed point when using recursive equations.
- Many helper functions return `TensorProgram` instances—compose them by adding additional `TensorEquation`s or chaining calls.
