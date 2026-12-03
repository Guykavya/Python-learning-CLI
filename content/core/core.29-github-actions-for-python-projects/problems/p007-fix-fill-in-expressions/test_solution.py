import pytest

from solution import expand_expression

CTX = {"matrix": {"python": "3.12", "os": "ubuntu-latest", "experimental": True},
       "github": {"ref": "refs/heads/main", "event_name": "push",
                  "event": {"pull_request": {"number": 7, "head": {"ref": "fix-typo"}}}}}


def test_what_already_works():
    assert expand_expression("no markers here", CTX) == "no markers here", "Text without markers must come back unchanged."
    assert expand_expression("Python ${{ matrix.python }}", CTX) == "Python 3.12", "A marker with one space on each side must be replaced."
    assert expand_expression("ci-${{ github.ref }}", CTX) == "ci-refs/heads/main", "github.ref is a two-level path, like matrix.python."
    got = expand_expression("${{ matrix.python }}/${{ matrix.os }}", CTX)
    assert got == "3.12/ubuntu-latest", f"Got {got!r}. Several markers in one text must each be replaced (keep the pattern lazy)."


def test_bug_one_missing_name_raises_keyerror():
    with pytest.raises(KeyError):
        expand_expression("${{ matrix.pythn }}", CTX)
    with pytest.raises(KeyError):
        expand_expression("${{ secrets.TOKEN }}", CTX)
    with pytest.raises(KeyError):
        expand_expression("${{ matrix.python.minor }}", CTX)


def test_bug_one_keyerror_for_a_missing_name_deeper_down():
    with pytest.raises(KeyError):
        expand_expression("${{ github.event.pull_request.nmber }}", CTX)


def test_bug_two_spaces_inside_the_markers():
    got = expand_expression("${{matrix.python}}", CTX)
    assert got == "3.12", f"Got {got!r}. No space inside the markers is allowed: ${{{{matrix.python}}}} is the same marker."
    got = expand_expression("v${{   matrix.python  }}!", CTX)
    assert got == "v3.12!", f"Got {got!r}. Any number of spaces on both sides must be accepted."
    got = expand_expression("${{ matrix.os}} ${{matrix.python }}", CTX)
    assert got == "ubuntu-latest 3.12", f"Got {got!r}. One side may have spaces and the other none."


def test_bug_three_path_of_any_depth():
    got = expand_expression("PR ${{ github.event.pull_request.number }}", CTX)
    assert got == "PR 7", f"Got {got!r}. A dotted path has any number of levels: follow it one name at a time."
    got = expand_expression("${{ github.event.pull_request.head.ref }}", CTX)
    assert got == "fix-typo", f"Got {got!r}. Five levels deep: keep walking the dict."


def test_values_are_converted_with_str():
    assert expand_expression("${{ matrix.experimental }}", CTX) == "True", "A bool value must become the text 'True' (use str(value))."
    assert expand_expression("${{ matrix.os }}${{ matrix.experimental }}", CTX) == "ubuntu-latestTrue", "Convert every value with str(), and keep the text between and around markers."


def test_path_through_a_non_dict_raises_keyerror():
    with pytest.raises(KeyError):
        expand_expression("${{ github.ref.name }}", CTX)
