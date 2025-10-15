import pytest
from pydantic import ValidationError

from tensor_logic.models.specs import AttentionSpec, DenseLayerSpec


def test_dense_layer_spec_rejects_empty_names():
    with pytest.raises(ValidationError):
        DenseLayerSpec(weight_name="", output_name="Hidden")


def test_attention_spec_from_dict():
    spec = AttentionSpec.model_validate(
        {
            "input_name": "Stream",
            "wq_name": "WQ",
            "wk_name": "WK",
            "wv_name": "WV",
        }
    )

    assert spec.input_name == "Stream"
    assert spec.comparison_name == "Comp"
    assert spec.output_name == "Attention"
