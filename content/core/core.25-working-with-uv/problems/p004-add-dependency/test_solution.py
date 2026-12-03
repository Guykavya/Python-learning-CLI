from solution import add_dependency


def test_adds_a_new_package_in_sorted_place():
    deps = ["requests>=2.31", "six==1.17.0"]
    assert add_dependency(deps, "Django==5.0") == ["Django==5.0", "requests>=2.31", "six==1.17.0"], (
        "A new package goes into the list and the list stays sorted by name (django < requests < six)."
    )
    assert add_dependency(deps, "rich>=13") == ["requests>=2.31", "rich>=13", "six==1.17.0"], (
        "rich sorts between requests and six."
    )


def test_replaces_same_package():
    deps = ["requests>=2.31", "six==1.17.0"]
    assert add_dependency(deps, "requests>=2.32,<3") == ["requests>=2.32,<3", "six==1.17.0"], (
        "The same package must be REPLACED, not listed twice. Drop the old entry with the same name."
    )


def test_replacement_uses_normalised_names():
    deps = ["Typing_Extensions>=4", "rich"]
    assert add_dependency(deps, "typing-extensions>=4.12") == ["rich", "typing-extensions>=4.12"], (
        "Typing_Extensions and typing-extensions are one package: compare the normalised names."
    )
    assert add_dependency(["zope.interface>=6"], "Zope_Interface>=7") == ["Zope_Interface>=7"], (
        "A dot and an underscore both normalise to '-': zope.interface == Zope_Interface."
    )


def test_input_list_is_not_mutated():
    deps = ["requests>=2.31", "six==1.17.0"]
    copy = list(deps)
    result = add_dependency(deps, "attrs")
    assert deps == copy, "add_dependency must not change the list it receives. Build and return a new list."
    assert result is not deps, "Return a NEW list, not the same list object."


def test_specs_keep_their_text():
    result = add_dependency([], "Flask[async]>=3 ; python_version >= '3.11'")
    assert result == ["Flask[async]>=3 ; python_version >= '3.11'"], (
        "Keep the spec exactly as written (case, extras, marker). Only the sort key is normalised."
    )


def test_sorting_ignores_case():
    result = add_dependency(["alpha", "Zebra"], "Beta")
    assert result == ["alpha", "Beta", "Zebra"], (
        "Sort by the normalised (lower-case) name: alpha, Beta, Zebra, not plain string order."
    )


def test_empty_list():
    assert add_dependency([], "six") == ["six"], "Adding to an empty list gives a list with the one spec."


def test_adding_twice_is_stable():
    once = add_dependency(["a", "b"], "c>=1")
    twice = add_dependency(once, "c>=1")
    assert once == twice == ["a", "b", "c>=1"], "Adding the same spec again changes nothing: no duplicates."
