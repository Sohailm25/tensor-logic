import importlib


def test_import_tensor_logic_package():
    module = importlib.import_module("tensor_logic")
    assert hasattr(module, "__all__")
