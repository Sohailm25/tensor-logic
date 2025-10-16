# Tutorial: MLX-Powered XOR Classifier with Tensor Logic

This tutorial demonstrates how to combine Apple’s MLX deep learning toolkit with tensor
logic specifications to train a simple neural network. We will solve the XOR problem, a
classic non-linear classification task that requires at least one hidden layer.

## 1. Declare the Network Structure

Tensor logic describes neural layers as tensor equations. We reuse the existing
`DenseLayerSpec` dataclass to declare a two-layer perceptron:

```python
from tensor_logic import relu, sigmoid
from tensor_logic.models.neural import DenseLayerSpec

LAYER_SPECS = [
    DenseLayerSpec(weight_name="W1", output_name="Hidden", activation=relu),
    DenseLayerSpec(weight_name="W2", output_name="Output", activation=sigmoid),
]
```

The first layer uses a ReLU nonlinearity while the second layer applies a sigmoid so that
outputs can be interpreted as probabilities.

## 2. Train with MLX

MLX provides GPU-accelerated arrays and automatic differentiation on Apple silicon. We
create random weight tensors, define a binary cross-entropy loss, and update the weights
using gradient descent:

```python
import mlx.core as mx

params = {
    "W1": mx.random.normal((hidden_dim, 2), stddev=0.4),
    "W2": mx.random.normal((1, hidden_dim), stddev=0.4),
}

def forward(params, inputs):
    activation = inputs
    for spec in LAYER_SPECS:
        weight = params[spec.weight_name]
        activation = mx.matmul(activation, mx.transpose(weight))
        if spec.activation is relu:
            activation = mx.maximum(activation, 0)
        elif spec.activation is sigmoid:
            activation = mx.sigmoid(activation)
    return activation

inputs = mx.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=mx.float32)
targets = mx.array([[0], [1], [1], [0]], dtype=mx.float32)

for step in range(1500):
    loss, grads = mx.value_and_grad(loss_fn)(params)
    params = {k: params[k] - lr * grads[k] for k in params}
    for tensor in params.values():
        mx.eval(tensor)
```

The full implementation lives in `examples/mlx_xor_classifier.py`. After training, the
model reaches 100% accuracy on the XOR truth table.

## 3. Bridge Back to Tensor Logic

To verify that the trained MLX model matches the tensor logic runtime, convert the learned
weights to NumPy and evaluate a tensor program:

```python
from tensor_logic import Factor, Tensor, TensorEquation, TensorProgram, TensorStore

store = TensorStore({
    "Input": Tensor("Input", ("example", "feat"), inputs_np),
    "W1": Tensor("W1", ("hidden", "feat"), weights_np["W1"]),
    "W2": Tensor("W2", ("out", "hidden"), weights_np["W2"]),
})

program = TensorProgram(
    store,
    [
        TensorEquation(
            output=Factor("Hidden", ("example", "hidden")),
            factors=[Factor("Input", ("example", "feat")), Factor("W1", ("hidden", "feat"))],
            nonlinearity=relu,
        ),
        TensorEquation(
            output=Factor("Output", ("example", "out")),
            factors=[Factor("Hidden", ("example", "hidden")), Factor("W2", ("out", "hidden"))],
            nonlinearity=sigmoid,
        ),
    ],
)
program.forward()
```

The tensor logic outputs match the MLX predictions to numerical precision, illustrating
how learned parameters can be moved seamlessly between symbolic tensor equations and
hardware-accelerated neural execution.

## 4. Next Steps

- Extend the network with additional layers by adding more `DenseLayerSpec` entries.
- Replace the XOR table with a larger synthetic dataset to observe gradient dynamics.
- Combine this MLX module with the neuro-symbolic recommendation example to produce
  learned weights for preference scoring.


> **Logging tip:** Pass `enable_wandb=False` to `main()` during automated tests or when you don't have credentials handy. With the default settings, the script logs training loss curves, final accuracy, and weight histograms to Weights & Biases.

Run the full example:

```bash
python3 examples/mlx_xor_classifier.py
```
