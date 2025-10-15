"""Kernel machines in tensor logic (Section 4.3)."""

from tensor_logic.core import Factor, TensorEquation, TensorProgram, TensorStore


def build_linear_kernel_program(
    store: TensorStore,
    query_name: str,
    support_name: str,
    kernel_name: str = "Kernel",
) -> TensorProgram:
    kernel_eq = TensorEquation(
        output=Factor(kernel_name, ("q", "i")),
        factors=[
            Factor(query_name, ("q", "j")),
            Factor(support_name, ("i", "j")),
        ],
    )
    return TensorProgram(store, [kernel_eq])


def build_kernel_predictor(
    store: TensorStore,
    kernel_name: str,
    alpha_name: str,
    label_name: str,
    output_name: str = "Score",
) -> TensorProgram:
    prediction_eq = TensorEquation(
        output=Factor(output_name, ("q",)),
        factors=[
            Factor(alpha_name, ("i",)),
            Factor(label_name, ("i",)),
            Factor(kernel_name, ("q", "i")),
        ],
    )
    return TensorProgram(store, [prediction_eq])
