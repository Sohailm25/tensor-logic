"""Train an XOR classifier with MLX using tensor logic layer specifications."""

from __future__ import annotations

from dataclasses import dataclass
from contextlib import nullcontext
from typing import Any, Dict, Iterable

import numpy as np
import mlx.core as mx

from tensor_logic import (
    Factor,
    Tensor,
    TensorEquation,
    TensorProgram,
    TensorStore,
    relu,
    sigmoid,
)
from tensor_logic.models.neural import DenseLayerSpec
from tensor_logic.integrations.wandb import to_histogram, wandb_logging


@dataclass
class TrainingConfig:
    hidden_dim: int = 8
    learning_rate: float = 0.3
    epochs: int = 1500
    seed: int = 0


def _xor_dataset() -> tuple[mx.ArrayLike, mx.ArrayLike]:
    inputs = mx.array(
        [
            [0.0, 0.0],
            [0.0, 1.0],
            [1.0, 0.0],
            [1.0, 1.0],
        ],
        dtype=mx.float32,
    )
    targets = mx.array(
        [[0.0], [1.0], [1.0], [0.0]],
        dtype=mx.float32,
    )
    return inputs, targets


def _layer_specs() -> list[DenseLayerSpec]:
    return [
        DenseLayerSpec(weight_name="W1", output_name="Hidden", activation=relu),
        DenseLayerSpec(weight_name="W2", output_name="Output", activation=sigmoid),
    ]


def _activation(spec: DenseLayerSpec, value: mx.ArrayLike) -> mx.ArrayLike:
    if spec.activation is relu:
        return mx.maximum(value, 0)
    if spec.activation is sigmoid:
        return mx.sigmoid(value)
    return value


def _forward(
    params: dict[str, mx.ArrayLike],
    inputs: mx.ArrayLike,
    layer_specs: Iterable[DenseLayerSpec],
) -> mx.core.array:
    activation = inputs
    for spec in layer_specs:
        weight = params[spec.weight_name]
        activation = mx.matmul(activation, mx.transpose(weight))
        activation = _activation(spec, activation)
    return activation


def train_xor(
    config: TrainingConfig = TrainingConfig(),
    *,
    wandb_run: Any | None = None,
) -> dict[str, mx.ArrayLike]:
    """Train the XOR classifier and optionally log progress to Weights & Biases."""
    layer_specs = _layer_specs()
    inputs, targets = _xor_dataset()
    mx.random.seed(config.seed)

    params = {
        "W1": mx.random.normal((config.hidden_dim, inputs.shape[1]), scale=0.4),
        "W2": mx.random.normal((1, config.hidden_dim), scale=0.4),
    }

    def loss_fn(current_params: dict[str, mx.ArrayLike]) -> mx.ArrayLike:
        predictions = _forward(current_params, inputs, layer_specs)
        eps = mx.array(1e-7, dtype=inputs.dtype)
        return -mx.mean(
            targets * mx.log(predictions + eps)
            + (1.0 - targets) * mx.log(1.0 - predictions + eps)
        )

    log_every = max(config.epochs // 20, 1)

    for epoch in range(config.epochs):
        loss, grads = mx.value_and_grad(loss_fn)(params)
        params = {
            name: params[name] - config.learning_rate * grads[name]
            for name in params
        }
        for tensor in params.values():
            mx.eval(tensor)
        mx.eval(loss)

        if wandb_run is not None and (epoch % log_every == 0 or epoch == config.epochs - 1):
            wandb_run.log({"train/loss": float(loss)}, step=epoch)
    return params


def tensor_logic_evaluation(
    params: Dict[str, mx.ArrayLike],
    inputs: mx.ArrayLike,
) -> np.ndarray:
    weights_np = {name: np.array(tensor) for name, tensor in params.items()}
    inputs_np = np.array(inputs)

    store = TensorStore(
        {
            "Input": Tensor("Input", ("example", "feat"), inputs_np),
            "W1": Tensor("W1", ("hidden", "feat"), weights_np["W1"]),
            "W2": Tensor("W2", ("out", "hidden"), weights_np["W2"]),
        }
    )

    equations = [
        TensorEquation(
            output=Factor("Hidden", ("example", "hidden")),
            factors=[
                Factor("Input", ("example", "feat")),
                Factor("W1", ("hidden", "feat")),
            ],
            nonlinearity=relu,
        ),
        TensorEquation(
            output=Factor("Output", ("example", "out")),
            factors=[
                Factor("Hidden", ("example", "hidden")),
                Factor("W2", ("out", "hidden")),
            ],
            nonlinearity=sigmoid,
        ),
    ]

    program = TensorProgram(store, equations)
    program.forward()
    return store.get("Output").data


def main(enable_wandb: bool = True) -> dict[str, float]:
    config = TrainingConfig()
    inputs, targets = _xor_dataset()

    run_config = {
        "project": "tensor-logic",
        "task": "mlx_xor",
        "hidden_dim": config.hidden_dim,
        "learning_rate": config.learning_rate,
        "epochs": config.epochs,
        "seed": config.seed,
    }

    context = wandb_logging(run_config, run_name="mlx_xor") if enable_wandb else nullcontext(None)
    with context as run:
        trained_params = train_xor(config, wandb_run=run)
        predictions = _forward(trained_params, inputs, _layer_specs())
        mx.eval(predictions)
        preds_np = np.array(predictions)
        accuracy = float(np.mean((preds_np > 0.5) == np.array(targets)))
        tensor_logic_preds = tensor_logic_evaluation(trained_params, inputs)
        diff = float(np.max(np.abs(preds_np - tensor_logic_preds)))

        results = {
            "accuracy": accuracy,
            "max_diff_symbolic_bridge": diff,
        }

        print("XOR accuracy:", accuracy)
        print("Max difference between MLX and tensor logic outputs:", diff)

        if run is not None:
            run.log(
                {
                    "metrics/accuracy": accuracy,
                    "metrics/max_diff_symbolic_bridge": diff,
                    "predictions": preds_np.tolist(),
                    "targets": np.array(targets).tolist(),
                },
                step=config.epochs,
            )
            run.log(
                {
                    "weights/W1": to_histogram(np.array(trained_params["W1"])),
                    "weights/W2": to_histogram(np.array(trained_params["W2"])),
                },
                step=config.epochs,
            )

    return results


if __name__ == "__main__":
    main()
