from solution import parse_noqa


def test_no_comment():
    assert parse_noqa("x = 1") is None, "No comment at all: return None."
    assert parse_noqa("") is None, "An empty line has no directive."


def test_blanket_noqa():
    assert parse_noqa("x = 1  # noqa") == "all", "A bare '# noqa' is the blanket form: return the string 'all'."
    assert parse_noqa("x = 1  #noqa") == "all", "No space after '#' is still a directive."
    assert parse_noqa("x = 1  # NOQA") == "all", "The word noqa is case-insensitive."


def test_codes():
    assert parse_noqa("x = 1  # noqa: E501") == {"E501"}, "One code after the colon: a set with that code."
    assert parse_noqa("x = 1  # noqa: E501,F401") == {"E501", "F401"}, "Codes separated by a comma."
    assert parse_noqa("x = 1  # noqa: E501, F401") == {"E501", "F401"}, "Codes separated by a comma and a space."
    assert parse_noqa("x = 1  # noqa: F401 E501") == {"F401", "E501"}, "Codes may be separated by spaces only."
    assert parse_noqa("x = 1  # NOQA: E501, F401") == {"E501", "F401"}, "NOQA in capitals works, codes stay as written."


def test_spacing_around_the_colon():
    assert parse_noqa("x = 1  # noqa : E501") == {"E501"}, "Spaces before the colon are allowed."
    assert parse_noqa("x = 1  # noqa:E501") == {"E501"}, "No space after the colon is allowed."
    assert parse_noqa("x = 1  #noqa:E501,F401") == {"E501", "F401"}, "Everything squeezed together still works."


def test_reading_stops_at_the_first_non_code_word():
    assert parse_noqa("x = 1  # noqa: E501 because the URL is long") == {"E501"}, "Reading stops at 'because'; E501 is kept."
    assert parse_noqa("x = 1  # noqa: E501, F401 and more") == {"E501", "F401"}, "Both codes before 'and' are kept."


def test_hash_inside_a_string_is_not_a_comment():
    assert parse_noqa("x = '# noqa'") is None, "The # is inside a string: no comment, so None."
    assert parse_noqa('x = "# noqa: E501"') is None, "Same with double quotes."
    assert parse_noqa("x = 'a'  # noqa: E501") == {"E501"}, "A real comment after a string is still found."
    assert parse_noqa('x = "it\\"s # not"  # noqa') == "all", "A backslash escapes the quote, so the string goes on until the second \"; the later # is the comment."
    assert parse_noqa("x = '#'  # noqa: F401") == {"F401"}, "The first # is in the string; the second starts the comment."


def test_the_comment_must_start_with_noqa():
    assert parse_noqa("x = 1  # explain; noqa: E501") is None, "The comment starts with 'explain', so it is not a directive."
    assert parse_noqa("x = 1  # not a noqa") is None, "noqa in the middle of a comment does not count."
    assert parse_noqa("x = 1  # TODO: fix") is None, "An ordinary comment is not a directive."


def test_lower_case_codes_are_not_codes():
    assert parse_noqa("x = 1  # noqa: e501") is None, "A lower-case code is not read; the result is None (not 'all', not an empty set)."


def test_result_types():
    assert isinstance(parse_noqa("x  # noqa: E501"), set), "Codes come back as a set."
    assert parse_noqa("x  # noqa: 123") is None, "A word without letters is not a code; nothing read gives None."
