import json

import pytest

import solution as lc

M = lc.Model("m", 2.0, 10.0, 0.2, 100.0, 5000, 0.2)


def test_estimate_tokens_methods():
    assert lc.estimate_tokens("") == 0, "empty text is zero tokens."
    assert lc.estimate_tokens("abcd") == 1 and lc.estimate_tokens("abcde") == 2, "chars4 rounds UP: 5 characters need 2 tokens."
    assert lc.estimate_tokens("one two three", "words") == 4, "3 words / 0.75 = 4 tokens."
    assert lc.estimate_tokens("नमस्ते", "bytes") == 18, "this Hindi word is 18 UTF-8 bytes."
    with pytest.raises(ValueError):
        lc.estimate_tokens("x", "magic")


def test_token_range():
    assert lc.token_range("café au lait") == (3, 3, 13), "low = 3 words, expected = ceil(12 / 4) = 3, high = 13 bytes (the e-acute is 2 bytes)."
    low, expected, high = lc.token_range("नमस्ते, आप कैसे हैं?")
    assert low <= expected <= high and high == 50, "low <= expected <= high; the byte count is the upper bound for non-Latin text."


def test_call_cost_and_latency_hand_checked():
    assert lc.call_cost(M, 1000, 500) == pytest.approx(0.007, rel=1e-9), "(1000 x 2 + 500 x 10) / 1e6."
    assert lc.call_cost(M, 1000, 0, cached_tokens=1000) == pytest.approx(0.0002, rel=1e-9), "cached tokens use the cached rate."
    no_cache = lc.Model("n", 2.0, 10.0, 0.2, 100.0, 5000)
    assert lc.call_cost(no_cache, 1000, 100, cached_tokens=900) == lc.call_cost(no_cache, 1000, 100), "no cached rate means full price."
    with pytest.raises(ValueError):
        lc.call_cost(M, 100, 10, cached_tokens=200)
    assert lc.call_latency(M, 300) == pytest.approx(0.2 + 300 / 100), "time to first token + output tokens / speed."


def test_estimate_hand_checked():
    spec = lc.Spec(user_tokens=1000, output_tokens=500, calls_per_day=1000)
    e = lc.estimate(spec, M)
    assert e["per_call"] == pytest.approx(0.007) and e["per_month"] == pytest.approx(210.0), "0.007 per call x 1000 calls x 30 days."
    assert lc.estimate(lc.Spec(user_tokens=1000, output_tokens=500, calls_per_day=1000, retry_overhead=0.5), M)["per_month"] == pytest.approx(315.0), "retries add a fraction."
    half = lc.estimate(lc.Spec(user_tokens=1000, output_tokens=500, calls_per_day=1000, cached_share=0.5), M)
    assert half["per_call"] == pytest.approx(0.0061), "500 fresh at 2.0, 500 cached at 0.2, 500 output at 10.0."
    with pytest.raises(ValueError):
        lc.estimate(lc.Spec(user_tokens=10, cached_share=1.5), M)


def test_peak_and_context_fit():
    spec = lc.Spec(user_tokens=1000, output_tokens=500, calls_per_day=8640, peak_factor=4)
    e = lc.estimate(spec, M)
    assert e["peak_per_s"] == pytest.approx(0.4) and e["latency_s"] == pytest.approx(5.2) and e["peak_concurrent"] == pytest.approx(2.08), "Little's law: 0.4 calls/s x 5.2 s = 2.08 in flight."
    assert e["fits_context"] is True, "Context fit means input + output tokens must be <= the model context window: here it fits, so fits_context must be True."
    big = lc.estimate(lc.Spec(system_tokens=600, context_tokens=3000, user_tokens=1000, history_tokens=0, output_tokens=500), M)
    assert big["fits_context"] is False, "4600 input + 500 output = 5100 > 5000."


def test_the_input_tokens_are_the_sum_of_the_parts():
    assert lc.Spec(system_tokens=1, context_tokens=2, user_tokens=3, history_tokens=4).input_tokens == 10, "input_tokens must be the sum of system, context, user and history tokens (1 + 2 + 3 + 4)."


def write_models(tmp_path, illustrative=True):
    p = tmp_path / "models.toml"
    p.write_text(f"""illustrative = {str(illustrative).lower()}

[models.cheap]
input_per_m = 1.0
output_per_m = 5.0
ttft_s = 0.4
tokens_per_s = 100
context_window = 8000

[models.pricey]
input_per_m = 10.0
output_per_m = 50.0
cached_input_per_m = 1.0
ttft_s = 1.0
tokens_per_s = 30
context_window = 100000
""", encoding="utf-8")
    return p


def test_load_models(tmp_path):
    models, illustrative = lc.load_models(write_models(tmp_path))
    assert illustrative is True and [m.name for m in models] == ["cheap", "pricey"], "load_models must return (models, illustrative) with the models in file order and illustrative True when the file says so."
    assert models[0].cached_input_per_m is None and models[1].cached_input_per_m == 1.0 and models[1].context_window == 100000, "A model without a cached price must give cached_input_per_m None; read the context window as a number from the file."
    assert lc.load_models(write_models(tmp_path, False))[1] is False, "When the file marks the prices as not illustrative, load_models must return False for that flag."


def test_load_models_errors_name_the_problem(tmp_path):
    p = tmp_path / "bad.toml"
    p.write_text("[models.x]\ninput_per_m = 1.0\n", encoding="utf-8")
    with pytest.raises(ValueError) as e:
        lc.load_models(p)
    assert "x" in str(e.value) and "output_per_m" in str(e.value), "the message should name the model and the missing field."
    p.write_text("[models.x]\ninput_per_m = -1.0\noutput_per_m = 1\nttft_s = 0.1\ntokens_per_s = 10\ncontext_window = 100\n", encoding="utf-8")
    with pytest.raises(ValueError):
        lc.load_models(p)
    p.write_text("illustrative = true\n", encoding="utf-8")
    with pytest.raises(ValueError):
        lc.load_models(p)


SPEC = {"system_tokens": 500, "context_tokens": 1000, "user_tokens": 200, "output_tokens": 300, "calls_per_day": 500, "retry_overhead": 0.1, "peak_factor": 10}


def test_compare_and_verdict(tmp_path):
    models, _ = lc.load_models(write_models(tmp_path))
    rows = lc.compare(lc.Spec(**SPEC), models)
    assert [r["model"] for r in rows] == ["cheap", "pricey"], "cheapest per month first."
    assert rows[0]["per_month"] == pytest.approx(52.8) and rows[1]["per_month"] == pytest.approx(528.0), "cheap: (1700 x 1 + 300 x 5) / 1e6 x 1.1 x 500 x 30."
    ok, why = lc.verdict(rows[0], 100, 5)
    assert ok is True and why == "ok", "A model that is within budget, speed and context must get (True, \"ok\")."
    ok, why = lc.verdict(rows[1], 100, 5)
    assert ok is False and "over budget" in why and "too slow" in why and "; " in why, "list every reason, separated by '; '."
    assert lc.verdict(rows[1])[0] is True, "no limits given: only the context window can fail."
    tiny = dict(rows[0], fits_context=False)
    assert "context" in lc.verdict(tiny)[1], "When fits_context is False the reason text must mention the context window."


def run(tmp_path, capsys, *extra, illustrative=True):
    spec = tmp_path / "spec.json"
    spec.write_text(json.dumps(SPEC), encoding="utf-8")
    code = lc.main([str(spec), "--models", str(write_models(tmp_path, illustrative)), *extra])
    return code, capsys.readouterr().out


def test_main_passes_with_a_cheap_enough_model(tmp_path, capsys):
    code, out = run(tmp_path, capsys, "--budget", "100", "--max-latency", "5")
    assert code == 0, "at least one model meets the limits: exit status 0."
    assert "ILLUSTRATIVE" in out and "WARNING" in out, "illustrative prices must be announced loudly."
    assert "cheap" in out and "pricey" in out and "PASS" in out and "FAIL" in out, "The table must list every model with PASS or FAIL for each: both cheap and pricey, and both words PASS and FAIL for this budget."
    assert "1 of 2 models meet the limits; cheapest: cheap" in out, "The summary line must read: 1 of 2 models meet the limits; cheapest: cheap."


def test_main_exits_with_status_one_when_no_model_meets_the_limits(tmp_path, capsys):
    code, out = run(tmp_path, capsys, "--budget", "10", "--max-latency", "1")
    assert code == 1, "no model meets the limits: exit status 1 (so a CI job can fail)."
    assert "0 of 2 models meet the limits" in out and "cheapest" not in out, "With no passing model print N of M models meet the limits and do not name a cheapest model."


def test_no_warning_when_the_prices_are_not_marked_illustrative(tmp_path, capsys):
    code, out = run(tmp_path, capsys, illustrative=False)
    assert code == 0 and "ILLUSTRATIVE" not in out and "2 of 2 models meet the limits; cheapest: cheap" in out, "With non-illustrative prices print no ILLUSTRATIVE warning, and still print the summary 2 of 2 models meet the limits; cheapest: cheap."
