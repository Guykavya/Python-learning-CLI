import pytest

from solution import parse_signature


def test_two_params_and_return():
    got = parse_signature("fn add(a: i32, b: i32) -> i32")
    assert got == ("add", [("a", "i32"), ("b", "i32")], "i32"), (
        f"Expected ('add', [('a', 'i32'), ('b', 'i32')], 'i32') but got {got!r}. "
        "Return a tuple: name, list of (param, type) pairs, return type.")


def test_returns_a_tuple_of_three():
    got = parse_signature("fn add(a: i32, b: i32) -> i32")
    assert isinstance(got, tuple) and len(got) == 3, "Return one tuple (name, params, return_type)."
    assert isinstance(got[1], list), "The second item is a list of (param, type) pairs."


def test_no_return_type_is_none():
    got = parse_signature("fn greet(name: &str)")
    assert got == ("greet", [("name", "&str")], None), (
        f"Got {got!r}. A signature without '->' returns nothing, so the third item is None (not '' or 'None').")


def test_borrowed_types_are_copied_as_written():
    got = parse_signature("fn push_one(v: &mut Vec<i32>)")
    assert got == ("push_one", [("v", "&mut Vec<i32>")], None), (
        f"Got {got!r}. Keep '&mut Vec<i32>' exactly: do not drop the '&mut', and do not cut at the spaces inside it.")


def test_no_params():
    got = parse_signature("fn now() -> u64")
    assert got == ("now", [], "u64"), (
        f"Got {got!r}. An empty parameter list gives [] (careful: ''.split(',') is [''], not []).")


def test_no_params_no_return():
    assert parse_signature("fn main()") == ("main", [], None), "fn main() has no parameters and no return type."


def test_generic_return_type():
    got = parse_signature("fn first(v: &Vec<i32>) -> Option<i32>")
    assert got == ("first", [("v", "&Vec<i32>")], "Option<i32>"), (
        f"Got {got!r}. Copy the return type as written, '<' and '>' included.")


def test_extra_spaces():
    got = parse_signature("  fn   add ( a :i32 ,b:  i32 )  ->   i32  ")
    assert got == ("add", [("a", "i32"), ("b", "i32")], "i32"), (
        f"Got {got!r}. Strip the spaces around the name, the parameter names, the types and the return type.")


def test_body_is_ignored():
    got = parse_signature("fn add(a: i32, b: i32) -> i32 { a + b }")
    assert got == ("add", [("a", "i32"), ("b", "i32")], "i32"), (
        f"Got {got!r}. The body in braces is not part of the signature: cut the text at the first '{{'.")


def test_body_on_a_function_without_return():
    got = parse_signature('fn greet(name: &str) { println!("hi {name}"); }')
    assert got == ("greet", [("name", "&str")], None), (
        f"Got {got!r}. After the ')' only a '->' starts a return type; a '{{' starts the body.")


def test_three_params():
    got = parse_signature("fn mix(n: u8, x: f64, flag: bool) -> String")
    assert got == ("mix", [("n", "u8"), ("x", "f64"), ("flag", "bool")], "String"), (
        f"Got {got!r}. Keep the order of the parameters.")


@pytest.mark.parametrize("text,expected_name", [("fn a()", "a"), ("fn long_name_2(x: i8)", "long_name_2")])
def test_names(text, expected_name):
    assert parse_signature(text)[0] == expected_name, "The name is the word right after 'fn', up to the '('."
