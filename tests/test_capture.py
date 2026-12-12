"""Tests for input-filtering logic (is_loggable / filter_inputs)."""

import math
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt

matplotlib.use("Agg")  # non-interactive backend, no display needed for tests

from maarg._capture import (
    _register_serializer,
    filter_inputs,
    is_loggable,
    split_output,
)

# ── Scalars ──────────────────────────────────────────────────────────

def test_small_scalars_are_loggable():
    assert is_loggable(0.01)
    assert is_loggable(32)
    assert is_loggable(True)
    assert is_loggable(None)
    assert is_loggable("relu")


def test_oversized_string_is_not_loggable():
    huge_string = "x" * (32 * 1024 + 1)
    assert not is_loggable(huge_string)


def test_custom_scalar_byte_limit_is_respected():
    value = "x" * 50
    assert not is_loggable(value, max_scalar_bytes=10)
    assert is_loggable(value, max_scalar_bytes=1000)


# ── Collections ──────────────────────────────────────────────────────

def test_small_collection_of_scalars_is_loggable():
    assert is_loggable([128, 64, 32])
    assert is_loggable({"beta1": 0.9, "beta2": 0.999})
    assert is_loggable((1, 2, 3))


def test_oversized_collection_is_not_loggable():
    big_list = list(range(1000))  # well over the 20-item default
    assert not is_loggable(big_list)


def test_custom_collection_length_limit_is_respected():
    value = list(range(30))
    assert not is_loggable(value, max_collection_length=20)
    assert is_loggable(value, max_collection_length=50)


def test_nested_collection_checks_every_item_recursively():
    # Small collection, but contains one item that's individually too big
    value = ["ok", "x" * (32 * 1024 + 1)]
    assert not is_loggable(value)


def test_dict_values_checked_but_keys_ignored():
    # Keys are never size-checked, only values
    value = {"short_key": 0.5}
    assert is_loggable(value)


# ── Non-loggable types ───────────────────────────────────────────────

def test_arbitrary_object_is_not_loggable():
    class Dataset:
        pass

    assert not is_loggable(Dataset())


def test_dict_containing_a_dataset_object_is_not_loggable():
    class Dataset:
        pass

    value = {"lr": 0.01, "dataset": Dataset()}
    assert not is_loggable(value)


# ── filter_inputs ────────────────────────────────────────────────────


def test_filter_inputs_reports_omitted_entries():
    class Dataset:
        pass

    args = {
        "learning_rate": 0.01,
        "epochs": 10,
        "dataset": Dataset(),
        "huge_blob": "x" * (32 * 1024 + 1),
    }

    filtered_inputs, omitted_inputs = filter_inputs(args)

    assert filtered_inputs == {"learning_rate": 0.01, "epochs": 10}
    assert omitted_inputs == {
        "dataset": "unsupported_type",
        "huge_blob": "exceeds_max_scalar_bytes",
    }


def test_filter_inputs_reports_nested_omission_reason():
    class Dataset:
        pass

    args = {
        "config": {
            "learning_rate": 0.01,
            "dataset": Dataset(),
        }
    }

    filtered, omitted = filter_inputs(args)

    assert filtered == {}
    assert omitted == {"config": "unsupported_type"}


def test_filter_inputs_reports_circular_reference():
    value = []
    value.append(value)

    filtered, omitted = filter_inputs({"data": value})

    assert filtered == {}
    assert omitted == {"data": "circular_reference"}


def test_filter_inputs_respects_custom_thresholds():
    args = {"layers": list(range(30))}

    filtered, omitted = filter_inputs(args)
    assert filtered == {}
    assert omitted == {
        "layers": "exceeds_max_collection_length"
    }

    filtered, omitted = filter_inputs(args, max_collection_length=50)
    assert filtered == args
    assert omitted == {}


def test_filter_inputs_on_empty_dict_returns_empty_results():
    filtered, omitted = filter_inputs({})

    assert filtered == {}
    assert omitted == {}


# ── split_output ─────────────────────────────────────────────────────


def test_numeric_values_go_to_metrics():
    metrics, artifacts, other, _omitted_outputs = split_output(
        {"accuracy": 0.95, "loss": 0.08}, 
        artifacts_dir="unused",
    )
    assert metrics == {"accuracy": 0.95, "loss": 0.08}
    assert artifacts == []
    assert other == {}


def test_bool_goes_to_other_not_metrics():
    metrics, _artifacts, other, _omitted_outputs = split_output(
        {"converged": True}, artifacts_dir="unused")
    assert metrics == {"converged": True}
    assert other == {}


def test_string_goes_to_other():
    metrics, _artifacts, other, _omitted_outputs = split_output(
        {"status": "converged"}, artifacts_dir="unused")
    assert metrics == {"status": "converged"}
    assert other == {}


def test_split_output_omits_oversized_string():
    output = {"response": "x" * (32 * 1024 + 1)}

    metrics, artifacts, other, omitted_outputs = split_output(
        output,
        artifacts_dir="unused",
    )

    assert metrics == {}
    assert artifacts == []
    assert other == {}
    assert omitted_outputs == {
        "response": "exceeds_max_scalar_bytes",
    }


def test_split_output_omits_invalid_unicode():
    output = {"response": "\ud800"}

    metrics, artifacts, other, omitted_outputs = split_output(
        output,
        None,
    )

    assert metrics == {}
    assert artifacts == []
    assert other == {}
    assert omitted_outputs == {
        "response": "invalid_unicode",
    }


def test_split_output_omits_oversized_collection():
    output = {"recommendations": list(range(21))}

    metrics, artifacts, other, omitted_outputs = split_output(
        output,
        artifacts_dir="unused",
    )

    assert metrics == {}
    assert artifacts == []
    assert other == {}
    assert omitted_outputs == {
        "recommendations": "exceeds_max_collection_length",
    }


def test_split_output_omits_nested_oversized_value():
    output = {
        "response": {
            "text": "x" * (32 * 1024 + 1),
            "status": "complete",
        }
    }

    metrics, artifacts, other, omitted_outputs = split_output(
        output,
        None,
    )

    assert metrics == {}
    assert artifacts == []
    assert other == {}
    assert omitted_outputs == {
        "response": "exceeds_max_scalar_bytes",
    }


def test_none_goes_to_other():
    metrics, _artifacts, other, _omitted_outputs = split_output({"checkpoint": None}, artifacts_dir="unused")
    assert metrics == {"checkpoint": None}
    assert other == {}


def test_mixed_dict_splits_correctly_by_key():
    output = {
        "accuracy": 0.95,
        "converged": True,
        "status": "early stopping",
    }
    metrics, artifacts, other, _omitted_outputs = split_output(output, artifacts_dir="unused")

    assert metrics == output
    assert artifacts == []
    assert other == {}


def test_non_dict_scalar_wraps_in_result_key():
    metrics, _artifacts, other, _omitted_outputs = split_output(0.87, artifacts_dir="unused")
    assert metrics == {"result": 0.87}
    assert other == {}


def test_non_dict_string_wraps_in_result_key():
    metrics, _artifacts, other, _omitted_outputs = split_output("converged", artifacts_dir="unused")
    assert other == {"result": "converged"}
    assert metrics == {}


def test_unrecognized_object_falls_back_to_truncated_repr():
    class CustomResult:
        def __repr__(self):
            return "x" * 500  # deliberately longer than OTHER_REPR_MAX_LEN

    metrics, artifacts, other, _omitted_outputs = split_output(CustomResult(), artifacts_dir="unused")
    assert metrics == {}
    assert artifacts == []
    assert len(other["result"]) == 200  # truncated to OTHER_REPR_MAX_LEN


def test_matplotlib_figure_is_saved_as_artifact(tmp_path):
    fig, ax = plt.subplots()
    ax.plot([1, 2, 3], [4, 5, 6])

    metrics, artifacts, other, _omitted_outputs = split_output({"chart": fig}, artifacts_dir=tmp_path)
    plt.close(fig)

    assert metrics == {}
    assert other == {}
    assert len(artifacts) == 1
    assert artifacts[0]["name"] == "chart"
    assert artifacts[0]["type"] == "chart"

    saved_path = Path(artifacts[0]["path"])
    assert saved_path.exists()
    assert saved_path.suffix == ".png"


def test_artifact_name_cannot_escape_artifacts_directory(tmp_path):
    fig, _ax = plt.subplots()

    _metrics, artifacts, _other, _omitted_outputs = split_output(
        {"../../outside": fig},
        artifacts_dir=tmp_path,
    )
    plt.close(fig)

    saved_path = Path(artifacts[0]["path"])

    assert saved_path.exists()
    assert saved_path.parent == tmp_path
    assert artifacts[0]["name"] == "../../outside"


def test_artifacts_dir_is_created_if_missing(tmp_path):
    fig, _ax = plt.subplots()
    nested_dir = tmp_path / "does" / "not" / "exist" / "yet"

    _metrics, artifacts, _other, _omitted_outputs = split_output(fig, artifacts_dir=nested_dir)
    plt.close(fig)

    assert nested_dir.exists()
    assert Path(artifacts[0]["path"]).exists()


def test_empty_dict_output_returns_all_empty():
    metrics, artifacts, other, omitted_outputs = split_output(
        {},
        artifacts_dir="unused",
    )

    assert metrics == {}
    assert artifacts == []
    assert other == {}
    assert omitted_outputs == {}


def test_registered_serializer_handles_custom_type(tmp_path):
    class CustomResult:
        pass

    def can_serialize(value):
        return isinstance(value, CustomResult)

    def serialize(value, name, artifacts_dir):
        path = Path(artifacts_dir) / f"{name}.custom"
        path.write_text("custom result")
        return str(path)

    try:
        _register_serializer(
            can_serialize,
            serialize,
            "custom",
        )

        _metrics, artifacts, _other, _omitted_outputs = split_output(
            {"result": CustomResult()},
            artifacts_dir=tmp_path,
        )
    finally:
        from maarg._capture import _SERIALIZERS

        _SERIALIZERS.pop()

    assert len(artifacts) == 1
    assert artifacts[0]["name"] == "result"
    assert artifacts[0]["type"] == "custom"
    assert Path(artifacts[0]["path"]).exists()

def test_bytes_is_not_loggable():
    assert not is_loggable(b"x" * 50)

def test_nested_empty_collections_are_loggable():
    assert is_loggable([{}])
    assert is_loggable({"a": []})

def test_split_output_with_nan_and_inf():
    metrics, _artifacts, _other, _omitted_outputs = split_output({"inf": float("inf"), "nan": float("nan")}, artifacts_dir="unused")
    assert math.isinf(metrics["inf"])
    assert math.isnan(metrics["nan"])

def test_split_output_with_exception_object():
    err = ValueError("test")
    _metrics, _artifacts, other, _omitted_outputs = split_output(err, artifacts_dir="unused")
    assert "ValueError" in other["result"]

def test_split_output_preserves_nested_dictionary_structure(tmp_path):
    output = {
        "metrics": {
            "precision": 0.91,
            "recall": 0.84,
        },
        "population": {
            "users": 1000,
        },
        "diagnostics": {
            "status": "complete",
            "duration": 12.5,
        },
    }

    metrics, artifacts, other, _omitted_outputs = split_output(output, tmp_path)

    assert metrics == output
    assert other == {}
    assert artifacts == []

def test_split_output_with_non_string_top_level_key():
    output = {1: 0.95, "recall": 0.84}

    metrics, artifacts, other, _omitted_outputs = split_output(output, artifacts_dir="unused")

    assert metrics == {}
    assert artifacts == []
    assert other == {"result": repr(output)[:200]}


def test_split_output_with_non_string_nested_key():
    output = {
        "metrics": {
            1: 0.95,
            "recall": 0.84,
        }
    }

    metrics, artifacts, other, _omitted_outputs = split_output(output, artifacts_dir="unused")

    assert metrics == {}
    assert artifacts == []
    assert other == {"metrics": repr(output["metrics"])[:200]}



def test_is_loggable_handles_circular_list():
    value = []
    value.append(value)

    assert not is_loggable(value)


def test_is_loggable_handles_circular_dict():
    value = {}
    value["self"] = value

    assert not is_loggable(value)


def test_split_output_handles_circular_list():
    value = []
    value.append(value)

    metrics, artifacts, other, _omitted_outputs = split_output(value, artifacts_dir="unused")

    assert metrics == {}
    assert artifacts == []
    assert "result" in other


def test_split_output_handles_circular_dict():
    value = {}
    value["self"] = value

    metrics, artifacts, other, _omitted_outputs = split_output(value, artifacts_dir="unused")

    assert metrics == {}
    assert artifacts == []
    assert "self" in other


def test_split_output_handles_repr_failure():
    class BrokenRepr:
        def __repr__(self):
            raise RuntimeError("repr failed")

    metrics, artifacts, other, _omitted_outputs = split_output(
        BrokenRepr(),
        artifacts_dir="unused",
    )

    assert metrics == {}
    assert artifacts == []
    assert "result" in other


def test_split_output_handles_serializer_check_failure():
    class CustomResult:
        pass

    def broken_check(value):
        raise RuntimeError("serializer check failed")

    _register_serializer(broken_check, lambda *args: "", "custom")

    try:
        metrics, artifacts, other, _omitted_outputs = split_output(
            CustomResult(),
            artifacts_dir="unused",
        )
    finally:
        from maarg._capture import _SERIALIZERS
        _SERIALIZERS.pop()

    assert metrics == {}
    assert artifacts == []
    assert "result" in other


def test_split_output_handles_serializer_failure(tmp_path):
    class CustomResult:
        pass

    def serialize(value, name, artifacts_dir):
        raise RuntimeError("serialization failed")

    _register_serializer(
        CustomResult,
        serialize,
        "custom",
    )

    try:
        metrics, artifacts, other, _omitted_outputs = split_output(
            CustomResult(),
            artifacts_dir=tmp_path,
        )
    finally:
        from maarg._capture import _SERIALIZERS
        _SERIALIZERS.pop()

    assert metrics == {}
    assert artifacts == []
    assert "result" in other


def test_is_loggable_handles_shared_references():
    shared = [1, 2]
    value = [shared, shared]

    assert is_loggable(value)


def test_split_output_handles_shared_references():
    shared = {"accuracy": 0.95}
    output = {"first": shared, "second": shared}

    metrics, artifacts, other, _omitted_outputs = split_output(
        output,
        artifacts_dir="unused",
    )

    assert metrics == output
    assert artifacts == []
    assert other == {}



def test_string_limit_uses_utf8_byte_length():
    assert is_loggable("a" * 1000, max_scalar_bytes=1000)
    assert not is_loggable("a" * 1001, max_scalar_bytes=1000)


def test_string_limit_handles_multibyte_utf8():
    value = "€" * 333

    assert len(value.encode("utf-8")) == 999
    assert is_loggable(value, max_scalar_bytes=999)
    assert not is_loggable(value, max_scalar_bytes=998)


def test_default_limit_accepts_prompt_sized_string():
    value = "a" * (32 * 1024)

    assert is_loggable(value)


def test_default_limit_rejects_string_over_32_kib():
    value = "a" * (32 * 1024 + 1)

    assert not is_loggable(value)


def test_string_with_invalid_unicode_is_not_loggable():
    value = "\ud800"

    assert not is_loggable(value)
