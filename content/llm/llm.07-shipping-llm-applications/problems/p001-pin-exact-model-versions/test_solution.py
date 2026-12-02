import json
import re

import pytest
from solution import load_registry


def write(tmp_path, text):
    path = tmp_path / "models.json"
    path.write_text(text, encoding="utf-8")
    return path


def entry(**over):
    row = {"price_in_per_m": 1.0, "price_out_per_m": 5.0, "ttft_s": 0.4, "tokens_per_s": 60}
    row.update(over)
    return row


def registry_file(tmp_path, models):
    return write(tmp_path, json.dumps({"models": models}))


def test_a_good_registry_is_loaded_in_file_order(tmp_path):
    path = registry_file(tmp_path, {"kestrel-chat@2025-01-15": entry(behaviour="v1"),
                                    "kestrel-mini@2025-02-01": {"price_in_per_m": 0, "price_out_per_m": 1, "ttft_s": 0.15, "tokens_per_s": 120}})
    reg = load_registry(path)
    assert list(reg) == ["kestrel-chat@2025-01-15", "kestrel-mini@2025-02-01"], "return a dict keyed by the full model id, in the order of the file."
    chat, mini = reg["kestrel-chat@2025-01-15"], reg["kestrel-mini@2025-02-01"]
    assert (chat.name, chat.version, chat.id) == ("kestrel-chat", "2025-01-15", "kestrel-chat@2025-01-15"), "split the id at the first '@' into name and version."
    assert (chat.price_in_per_m, chat.price_out_per_m, chat.ttft_s, chat.tokens_per_s) == (1.0, 5.0, 0.4, 60.0), "copy the four numbers from the file."
    assert mini.behaviour == "v1", "behaviour is optional and defaults to 'v1'."
    assert isinstance(mini.price_in_per_m, float) and mini.price_in_per_m == 0.0, "numbers are converted with float(), and a price of 0 is allowed."


def test_the_behaviour_is_kept_when_given(tmp_path):
    reg = load_registry(registry_file(tmp_path, {"kestrel-chat@2025-06-10": entry(behaviour="v3bad")}))
    assert reg["kestrel-chat@2025-06-10"].behaviour == "v3bad", "read `behaviour` from the entry when it is there."


@pytest.mark.parametrize("model_id", ["kestrel-chat@latest", "kestrel-chat@LATEST", "kestrel-chat@Stable", "kestrel-chat@default"])
def test_aliases_are_refused_and_named(tmp_path, model_id):
    path = registry_file(tmp_path, {"kestrel-mini@2025-02-01": entry(), model_id: entry()})
    with pytest.raises(ValueError) as err:
        load_registry(path)
    assert model_id in str(err.value), f"the message must name the entry {model_id!r}, so that an operator can find it; got: {err.value}"


@pytest.mark.parametrize("model_id", ["kestrel-chat", "kestrel-chat@", "@2025-01-15"])
def test_an_id_without_name_or_version_is_refused(tmp_path, model_id):
    with pytest.raises(ValueError) as err:
        load_registry(registry_file(tmp_path, {model_id: entry()}))
    assert model_id in str(err.value), f"{model_id!r} is not `name@version`: refuse it with a message that names it. Got: {err.value}"


def test_a_duplicate_id_is_refused_even_though_json_load_would_keep_the_last_one(tmp_path):
    text = ('{"models": {"kestrel-chat@2025-01-15": {"price_in_per_m": 1, "price_out_per_m": 5, "ttft_s": 0.4, "tokens_per_s": 60},'
            ' "kestrel-chat@2025-01-15": {"price_in_per_m": 9, "price_out_per_m": 9, "ttft_s": 0.4, "tokens_per_s": 60}}}')
    with pytest.raises(ValueError) as err:
        load_registry(write(tmp_path, text))
    assert "kestrel-chat@2025-01-15" in str(err.value), "json.load keeps the last of two equal keys without a word; use object_pairs_hook to see the duplicate and name it."


@pytest.mark.parametrize("field", ["price_in_per_m", "price_out_per_m", "ttft_s", "tokens_per_s"])
def test_a_missing_number_names_the_entry_and_the_field(tmp_path, field):
    row = entry()
    del row[field]
    with pytest.raises(ValueError) as err:
        load_registry(registry_file(tmp_path, {"kestrel-chat@2025-01-15": row}))
    message = str(err.value)
    assert "kestrel-chat@2025-01-15" in message and field in message, f"the message must contain the model id AND the missing field {field!r}. Got: {message}"


def test_a_missing_key_error_is_a_value_error_not_a_key_error(tmp_path):
    row = entry()
    del row["price_out_per_m"]
    with pytest.raises(ValueError):
        load_registry(registry_file(tmp_path, {"kestrel-chat@2025-01-15": row}))


@pytest.mark.parametrize("over, field", [({"price_in_per_m": -0.1}, "price_in_per_m"), ({"price_out_per_m": -5}, "price_out_per_m"), ({"tokens_per_s": 0}, "tokens_per_s")])
def test_impossible_numbers_are_refused(tmp_path, over, field):
    with pytest.raises(ValueError) as err:
        load_registry(registry_file(tmp_path, {"kestrel-chat@2025-01-15": entry(**over)}))
    message = str(err.value)
    assert "kestrel-chat@2025-01-15" in message and field in message, f"a negative price or a speed of 0 is refused, naming the entry and {field!r}. Got: {message}"


def test_the_first_bad_entry_is_the_one_named(tmp_path):
    path = registry_file(tmp_path, {"kestrel-chat@2025-01-15": entry(), "kestrel-chat@latest": entry(), "kestrel-mini": entry()})
    with pytest.raises(ValueError, match=re.escape("kestrel-chat@latest")):
        load_registry(path)
