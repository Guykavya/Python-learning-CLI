from solution import dependency_names, requirement_name


def test_plain_names_and_ranges():
    assert requirement_name("requests>=2.31,<3") == "requests", "Stop the name at the first operator character (>)."
    assert requirement_name("Django==5.0") == "django", "Names are lower-cased: Django -> django."
    assert requirement_name("six") == "six", "A bare name with no version is fine."


def test_all_operators():
    for spec in ["a~=1.0", "a!=1.0", "a<2", "a>1", "a<=2", "a===1", "a @ https://example.com/a.whl"]:
        assert requirement_name(spec) == "a", f"Spec {spec!r}: the name is 'a'. Stop at the first non-name character."


def test_extras():
    assert requirement_name("pytest[cov]>=8") == "pytest", "The extra [cov] is not part of the name. Stop at '['."
    assert requirement_name("httpx[http2,cli]") == "httpx", "Several extras in one bracket: still stop at '['."


def test_markers_and_spaces():
    assert requirement_name("numpy ; python_version>='3.11'") == "numpy", (
        "A space and a marker after ';' are not part of the name."
    )
    assert requirement_name("  rich  >= 13") == "rich", "Spaces around the spec must not end up in the name."
    assert requirement_name("colorama==0.4.6; sys_platform == 'win32'") == "colorama", "Stop at ';' even without a space."


def test_normalisation():
    assert requirement_name("Typing_Extensions>=4") == "typing-extensions", "Underscores become '-'."
    assert requirement_name("zope.interface") == "zope-interface", "Dots become '-'."
    assert requirement_name("A__B..C") == "a-b-c", "A run of separators becomes ONE '-': collapse '--'."
    assert requirement_name("ruamel.yaml_clib") == "ruamel-yaml-clib", "Mixed separators all become '-'."


def test_digits_in_names():
    assert requirement_name("pillow2>=1") == "pillow2", "Digits are part of a name."
    assert requirement_name("3to2") == "3to2", "A name may start with a digit."


def test_dependency_names_sorted_and_normalised():
    text = """
[project]
name = "x"
version = "0.1.0"
dependencies = [
    "requests>=2.31,<3",
    "Django==5.0",
    "pytest[cov]>=8",
    "Typing_Extensions",
    "numpy ; python_version>='3.11'",
]
"""
    assert dependency_names(text) == ["django", "numpy", "pytest", "requests", "typing-extensions"], (
        "Return sorted(...) of the normalised names, one per dependency."
    )


def test_dependency_names_missing_or_empty():
    assert dependency_names('[project]\nname = "x"\nversion = "1"\n') == [], (
        "No 'dependencies' key means an empty list, not a KeyError. Use .get('dependencies', [])."
    )
    assert dependency_names('[project]\nname = "x"\ndependencies = []\n') == [], "An empty list gives an empty list."


def test_dependency_names_ignores_dev_group():
    text = '[project]\nname = "x"\ndependencies = ["rich"]\n\n[dependency-groups]\ndev = ["pytest>=9"]\n'
    assert dependency_names(text) == ["rich"], "Only [project] dependencies count, not the dev dependency group."
