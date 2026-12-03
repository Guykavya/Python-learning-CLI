import pytest

from solution import pyo3_signature


def check(name, hints, ret, expected):
    got = pyo3_signature(name, hints, ret)
    assert got == expected, f"Got {got!r}, expected {expected!r}. Check the layout and the type table."


def test_chapter_example():
    check("count_primes", [("limit", "int")], "int", "fn count_primes(limit: i64) -> PyResult<i64>")


def test_two_numbers():
    check("add", [("a", "int"), ("b", "int")], "int", "fn add(a: i64, b: i64) -> PyResult<i64>")
    check("scale", [("x", "float"), ("k", "float")], "float", "fn scale(x: f64, k: f64) -> PyResult<f64>")


def test_bool():
    check("is_even", [("n", "int")], "bool", "fn is_even(n: i64) -> PyResult<bool>")


def test_no_params():
    check("answer", [], "int", "fn answer() -> PyResult<i64>")


def test_str_param_is_borrowed_and_str_return_is_owned():
    check("shout", [("text", "str")], "str", "fn shout(text: &str) -> PyResult<String>")


def test_none_return():
    check("log", [("msg", "str")], "None", "fn log(msg: &str) -> PyResult<()>")
    check("tick", [], "None", "fn tick() -> PyResult<()>")


def test_lists():
    check("sum_list", [("values", "list[int]")], "int", "fn sum_list(values: Vec<i64>) -> PyResult<i64>")
    check("halves", [("xs", "list[float]")], "list[float]", "fn halves(xs: Vec<f64>) -> PyResult<Vec<f64>>")


def test_list_of_str_is_owned_even_as_a_parameter():
    check("join", [("parts", "list[str]")], "str", "fn join(parts: Vec<String>) -> PyResult<String>")


def test_optional():
    check("find", [("n", "Optional[int]")], "Optional[int]", "fn find(n: Option<i64>) -> PyResult<Option<i64>>")
    check("greet", [("name", "Optional[str]")], "Optional[str]", "fn greet(name: Option<&str>) -> PyResult<Option<String>>")


def test_nested_hints():
    check("f", [("x", "Optional[list[int]]")], "list[Optional[float]]",
          "fn f(x: Option<Vec<i64>>) -> PyResult<Vec<Option<f64>>>")
    check("g", [("rows", "list[list[int]]")], "None", "fn g(rows: Vec<Vec<i64>>) -> PyResult<()>")
    check("h", [("x", "list[Optional[str]]")], "Optional[list[str]]",
          "fn h(x: Vec<Option<String>>) -> PyResult<Option<Vec<String>>>")


def test_mixed_parameters_keep_their_order():
    check("mix", [("n", "int"), ("label", "str"), ("flag", "bool"), ("w", "list[float]")], "float",
          "fn mix(n: i64, label: &str, flag: bool, w: Vec<f64>) -> PyResult<f64>")


@pytest.mark.parametrize("bad,culprit", [("dict", "dict"), ("bytes", "bytes"), ("list[dict]", "dict"), ("Optional[complex]", "complex")])
def test_unknown_parameter_hint_raises(bad, culprit):
    with pytest.raises(ValueError) as info:
        pyo3_signature("f", [("x", bad)], "int")
    assert culprit in str(info.value), f"The ValueError message must name the unknown hint ({culprit!r}); got {str(info.value)!r}."


def test_unknown_return_hint_raises():
    with pytest.raises(ValueError) as info:
        pyo3_signature("f", [], "set")
    assert "set" in str(info.value), "The ValueError message must name the unknown hint 'set'."


def test_none_is_not_a_parameter_type():
    with pytest.raises(ValueError):
        pyo3_signature("f", [("x", "None")], "int")
