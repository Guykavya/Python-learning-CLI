from solution import normalize_name


def test_already_normal_names_do_not_change():
    for name in ["foo-bar", "pillow", "a", "numpy", "foo-bar-baz1", ""]:
        got = normalize_name(name)
        assert got == name, f"Got {got!r} for {name!r}. A name that is already normalised must come back unchanged."


def test_single_underscore_becomes_hyphen():
    got = normalize_name("foo_bar")
    assert got == "foo-bar", f"Got {got!r}. An underscore is a separator: it becomes a hyphen."


def test_bug_one_lower_case():
    got = normalize_name("Pillow")
    assert got == "pillow", f"Got {got!r}. Case does not matter on the index: the normalised name is lower case (use .lower())."
    got = normalize_name("Foo_Bar")
    assert got == "foo-bar", f"Got {got!r}. 'Foo_Bar' normalises to 'foo-bar': lower case AND hyphen."


def test_bug_two_dots_are_separators():
    got = normalize_name("ruamel.yaml")
    assert got == "ruamel-yaml", f"Got {got!r}. The dot is a separator too: add '.' to the character class."
    got = normalize_name("foo.bar")
    assert got == "foo-bar", f"Got {got!r}. 'foo.bar' and 'foo-bar' are the same project."


def test_bug_three_runs_become_one_hyphen():
    got = normalize_name("foo--bar")
    assert got == "foo-bar", f"Got {got!r}. A RUN of separators becomes ONE hyphen: match one or more (+)."
    got = normalize_name("foo-_-bar")
    assert got == "foo-bar", f"Got {got!r}. Mixed separators in a row are one run as well."


def test_everything_together():
    cases = {"FOO--bar": "foo-bar", "foo-_.bar": "foo-bar", "Zope.Interface": "zope-interface",
             "A__B..C--D": "a-b-c-d", "Greet_Kit": "greet-kit"}
    for name, want in cases.items():
        got = normalize_name(name)
        assert got == want, f"Got {got!r} for {name!r}, expected {want!r}: lower case, and each run of - _ . becomes one hyphen."


def test_edges_are_kept():
    got = normalize_name("_foo_")
    assert got == "-foo-", f"Got {got!r}. Leading and trailing separators are not removed, only normalised."
    assert normalize_name("---") == "-", "A run of separators alone becomes one hyphen."
