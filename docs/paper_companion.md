# Tensor Logic Paper Companion

Use this document next to *Tensor Logic: The Language of AI*. Each section lists the
relevant code, entry points, and tests so you can move seamlessly between theory and
practice.

## Section 3 – Tensor Logic Core
- **Key ideas**: tensors as relations, joins, projections, tensor equations, inference.
- **Modules**: `tensor_logic/core/tensor.py`, `tensor_logic/core/ops.py`,
  `tensor_logic/core/equation.py`, `tensor_logic/core/program.py`.
- **Suggested path**:
  1. Read §3.1 and inspect `Tensor.align_to` plus `join`/`project`.
  2. Study `TensorEquation.evaluate` to see how joins become einsums.
  3. Run `pytest tests/core/test_tensor_ops.py` and step through the aunt example.
  4. Continue with `tests/core/test_program.py` to observe forward vs backward chaining.

## Section 4.1 – Neural Networks
- **Modules**: `tensor_logic/models/neural.py`, `tensor_logic/models/specs.py`.
- **Highlights**:
  - `build_mlp_program` mirrors perceptrons and multilayer perceptrons.
  - `extract_patches` + `build_convolution_program` implements convolutions via joins.
  - `build_gnn_program` demonstrates message passing as tensor composition.
  - `build_single_head_attention_program` captures scaled dot-product attention.
- **Try it**: run `pytest tests/models/test_neural.py -k mlp` to focus on the MLP example,
  then `-k attention` for transformers.

## Section 4.2 – Symbolic AI
- **Module**: `tensor_logic/models/symbolic.py`.
- **Focus**: recursive joins with the ancestor example.
- **Test**: `pytest tests/models/test_symbolic.py` produces the transitive closure table.
- **Exercise**: modify the parent tensor to add branching structures and rerun the test.

## Section 4.3 – Kernel Machines
- **Module**: `tensor_logic/models/kernel.py`.
- **Key entry point**: `build_kernel_predictor` combining alphas, labels, and the kernel.
- **Test**: `pytest tests/models/test_kernel.py` compares against NumPy’s dot product.
- **Extension**: replace the linear kernel with a polynomial or RBF einsum.

## Section 4.4 – Probabilistic Graphical Models
- **Module**: `tensor_logic/models/graphical.py`.
- **Workflow**:
  1. `build_two_node_bayes_net` composes the joint distribution.
  2. `TensorProgram.forward` acts as belief propagation in this tiny network.
- **Test**: `pytest tests/models/test_graphical.py` verifies marginals.
- **Challenge**: add evidence tensors and check how conditioning changes the marginal.

## Section 5 – Reasoning in Embedding Space
- **Module**: `tensor_logic/models/embedding.py`.
- **Experiment**: use `random_unit_embeddings` to simulate Bloom-filter style lookup.
- **Test**: `pytest tests/models/test_embedding.py` ensures in-set vectors outrank others.
- **What to explore**: adjust the embedding dimensionality and monitor error rates.

## Appendix – Extending the Library
- **Specs**: `tensor_logic/models/specs.py` provides Pydantic models validating inputs.
- **Adding a feature**:
  1. Draft a spec or tensor equation to capture the math.
  2. Write a failing test in `tests/` referencing the paper section.
  3. Implement the tensor program and document it in `docs/`.
  4. Keep code comments focused on connecting mathematics to implementation.
- Walk through the neuro-symbolic recommendation tutorial in `docs/tutorials/neurosymbolic_recommendation.md` for a full pipeline example.
- Explore the MLX XOR classifier in `docs/tutorials/mlx_xor_classifier.md` to see tensor logic parameters trained on-device.

Happy translating theory into code!
