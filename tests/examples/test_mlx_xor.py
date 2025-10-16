from examples.mlx_xor_classifier import main


def test_mlx_xor_trains_successfully():
    results = main(enable_wandb=False)
    assert results["accuracy"] >= 0.99
    assert results["max_diff_symbolic_bridge"] < 1e-5
