import pytest

from solution import next_version

# Hand-worked table (current, changes -> next). Rule: biggest change wins; from 1.0 breaking=major, feature=minor,
# fix=patch; before 1.0 breaking=minor, feature/fix=patch; lower numbers reset to 0.
#   1.4.2 + [fix, fix, feature]          -> feature  -> minor -> 1.5.0
#   1.4.2 + [fix, breaking, feature]     -> breaking -> major -> 2.0.0
#   0.9.4 + [fix, breaking, feature]     -> breaking, major 0 -> minor -> 0.10.0
#   0.4.2 + [feature]                    -> feature, major 0  -> patch -> 0.4.3
#   0.4.2 + [fix]                        -> patch -> 0.4.3
#   0.0.0 + [breaking]                   -> minor -> 0.1.0
#   9.9.9 + [breaking]                   -> major -> 10.0.0
#   1.9.9 + [feature]                    -> minor -> 1.10.0
CASES = [
    ("1.4.2", ["fix", "fix", "feature"], "1.5.0"),
    ("1.4.2", ["fix", "breaking", "feature"], "2.0.0"),
    ("1.4.2", ["fix"], "1.4.3"),
    ("1.4.2", ["feature"], "1.5.0"),
    ("1.4.2", ["breaking"], "2.0.0"),
    ("3.7.9", ["breaking"], "4.0.0"),
    ("9.9.9", ["breaking"], "10.0.0"),
    ("1.9.9", ["feature"], "1.10.0"),
    ("1.0.0", ["fix"], "1.0.1"),
    ("0.9.4", ["fix", "breaking", "feature"], "0.10.0"),
    ("0.4.2", ["feature"], "0.4.3"),
    ("0.4.2", ["fix"], "0.4.3"),
    ("0.4.2", ["breaking"], "0.5.0"),
    ("0.4.2", ["fix", "feature"], "0.4.3"),
    ("0.0.0", ["breaking"], "0.1.0"),
    ("0.9.9", ["fix"], "0.9.10"),
]


@pytest.mark.parametrize("current,changes,want", CASES)
def test_table(current, changes, want):
    got = next_version(current, changes)
    assert got == want, (
        f"next_version({current!r}, {changes}) gave {got!r}, expected {want!r}. "
        "Remember: the biggest change wins; from 1.0 on breaking=major, feature=minor, fix=patch; "
        "before 1.0 breaking=minor and feature/fix=patch; lower numbers reset to 0.")


def test_order_and_type_of_changes_do_not_matter():
    assert next_version("1.4.2", ("feature", "breaking")) == "2.0.0", "A tuple works like a list."
    assert next_version("1.4.2", ["breaking", "fix"]) == next_version("1.4.2", ["fix", "breaking"]), "The order of changes must not matter."


def test_no_changes_returns_current():
    assert next_version("1.4.2", []) == "1.4.2", "No changes: nothing to release, return the current version."
    assert next_version("0.1.0", []) == "0.1.0", "No changes before 1.0: also unchanged."


@pytest.mark.parametrize("current", ["1.5.0rc1", "1.5.0a1", "1.5.0.post1", "1.5.0.dev1", "banana", "1.2", ""])
def test_current_must_be_a_plain_release_even_without_changes(current):
    for changes in (["fix"], []):
        with pytest.raises(ValueError):
            next_version(current, changes)


@pytest.mark.parametrize("word", ["bug", "Fix", "major", "", "feat"])
def test_unknown_change_is_refused(word):
    with pytest.raises(ValueError):
        next_version("1.4.2", ["fix", word])
