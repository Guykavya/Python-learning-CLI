import pytest

from solution import make_wheel_name, parse_wheel_name


def test_parse_pure_python_wheel():
    got = parse_wheel_name("greetkit-0.1.0-py3-none-any.whl")
    want = {"name": "greetkit", "version": "0.1.0", "python": "py3", "abi": "none", "platform": "any"}
    assert got == want, f"Got {got}. Five fields: name, version, python, abi, platform (no 'build' key without a build tag)."


def test_parse_compiled_wheel():
    got = parse_wheel_name("numpy-2.1.0-cp311-cp311-manylinux_2_17_x86_64.whl")
    want = {"name": "numpy", "version": "2.1.0", "python": "cp311", "abi": "cp311", "platform": "manylinux_2_17_x86_64"}
    assert got == want, f"Got {got}. The platform field keeps its underscores; only '-' separates fields."
    got = parse_wheel_name("numpy-2.1.0-cp311-cp311-manylinux2014_x86_64.manylinux_2_17_x86_64.whl")
    assert got["platform"] == "manylinux2014_x86_64.manylinux_2_17_x86_64", f"Got {got['platform']!r}. A dot joins two platform tags; keep the field as text."


def test_parse_with_build_tag():
    got = parse_wheel_name("greet_kit-1.0-2-py3-none-any.whl")
    want = {"name": "greet_kit", "version": "1.0", "build": "2", "python": "py3", "abi": "none", "platform": "any"}
    assert got == want, f"Got {got}. With six fields the third one is the build tag: insert the 'build' key after 'version'."
    assert "build" not in parse_wheel_name("a-1-py3-none-any.whl"), "No build tag, so no 'build' key at all (not even None)."


@pytest.mark.parametrize("filename", [
    "greetkit-0.1.0.tar.gz", "greetkit-0.1.0-py3-none-any", "greetkit-0.1.0-py3-none-any.whl.zip", "", "x.whl",
    "greetkit-0.1.0-py3-none.whl", "a-1-2-3-4-5-6.whl", "greet-kit-1.0-py3-none-any-extra-more.whl",
    "greetkit--py3-none-any.whl", "-1.0-py3-none-any.whl"])
def test_bad_names_raise_value_error(filename):
    with pytest.raises(ValueError):
        parse_wheel_name(filename)


def test_make_pure_python_name():
    assert make_wheel_name("greetkit", "0.1.0") == "greetkit-0.1.0-py3-none-any.whl", "Defaults: py3, none, any."
    got = make_wheel_name("greet-kit", "1.0")
    assert got == "greet_kit-1.0-py3-none-any.whl", f"Got {got!r}. Hyphens in the NAME become underscores."
    got = make_wheel_name("a-b-c", "2")
    assert got == "a_b_c-2-py3-none-any.whl", f"Got {got!r}. Replace every hyphen of the name, not only the first."


def test_make_keeps_other_characters_of_the_name():
    got = make_wheel_name("ruamel.yaml", "0.18.0")
    assert got == "ruamel.yaml-0.18.0-py3-none-any.whl", f"Got {got!r}. Only hyphens change in this problem; dots stay."
    got = make_wheel_name("foo_bar", "1.0")
    assert got == "foo_bar-1.0-py3-none-any.whl", f"Got {got!r}. Underscores stay."


def test_make_with_tags_and_build():
    got = make_wheel_name("numpy", "2.1.0", "cp311", "cp311", "manylinux_2_17_x86_64")
    assert got == "numpy-2.1.0-cp311-cp311-manylinux_2_17_x86_64.whl", f"Got {got!r}. Positional args are python, abi, platform."
    got = make_wheel_name("greet-kit", "1.0", build="2")
    assert got == "greet_kit-1.0-2-py3-none-any.whl", f"Got {got!r}. The build tag sits between the version and the python tag."
    got = make_wheel_name("greetkit", "1.0", platform="win_amd64")
    assert got == "greetkit-1.0-py3-none-win_amd64.whl", f"Got {got!r}. Keyword arguments replace single tags."


def test_round_trip():
    for kwargs in [{}, {"build": "7"}, {"python": "cp312", "abi": "abi3", "platform": "macosx_11_0_arm64"}]:
        name = make_wheel_name("my-lib", "3.2.1", **kwargs)
        parsed = parse_wheel_name(name)
        assert parsed["name"] == "my_lib" and parsed["version"] == "3.2.1", f"{name!r} parsed as {parsed}: name and version fields."
        again = make_wheel_name(**parsed)
        assert again == name, f"make_wheel_name(**parse_wheel_name({name!r})) gave {again!r}; the two functions must be inverse."
