import tomllib

from solution import requirements_to_pyproject


def convert(text, name="demo", version="0.1.0"):
    toml_text, warnings = requirements_to_pyproject(text, name, version)
    assert isinstance(toml_text, str), "The first item of the result must be the TOML text (a string)."
    assert isinstance(warnings, list), "The second item of the result must be a list of warning strings."
    try:
        data = tomllib.loads(toml_text)
    except tomllib.TOMLDecodeError as error:
        raise AssertionError(
            "The text you returned is not valid TOML (" + str(error) + "). "
            "Check quotes and escapes, and that dependencies is a list of strings."
        )
    return data, warnings


def test_basic_project_table():
    data, warnings = convert("requests>=2.31,<3\n", "my-app", "1.2.3")
    project = data["project"]
    assert project["name"] == "my-app", "[project] name must be the name argument."
    assert project["version"] == "1.2.3", "[project] version must be the version argument, as a string."
    assert project["requires-python"] == ">=3.11", "Write requires-python = \">=3.11\" (with a dash)."
    assert warnings == [], "A file with only requirements has no warnings."


def test_dependencies_keep_order_and_text():
    text = "requests>=2.31,<3\nsix==1.17.0\npytest[cov]>=8\nattrs\n"
    data, _ = convert(text)
    assert data["project"]["dependencies"] == ["requests>=2.31,<3", "six==1.17.0", "pytest[cov]>=8", "attrs"], (
        "Keep the specs in file order and exactly as written, including extras and bare names."
    )


def test_blank_lines_and_comment_lines_are_ignored():
    text = "# runtime\n\n   \n   # indented comment\nsix==1.17.0\n"
    data, warnings = convert(text)
    assert data["project"]["dependencies"] == ["six==1.17.0"], "Blank lines and full-line comments are not dependencies."
    assert warnings == [], "Blank lines and comments are ignored silently: no warning."


def test_inline_comments_are_removed():
    text = "requests>=2.31,<3   # HTTP client\nsix==1.17.0 #pinned\n"
    data, _ = convert(text)
    assert data["project"]["dependencies"] == ["requests>=2.31,<3", "six==1.17.0"], (
        "Remove the inline comment (from a '#' that follows whitespace) and strip the spaces before it."
    )


def test_hash_without_space_is_not_a_comment():
    text = "pkg @ https://example.com/pkg.zip#egg=pkg\n"
    data, _ = convert(text)
    assert data["project"]["dependencies"] == ["pkg @ https://example.com/pkg.zip#egg=pkg"], (
        "A '#' with no whitespace before it is part of a URL fragment, not a comment."
    )


def test_markers_are_kept_and_quotes_escaped():
    text = 'numpy ; python_version >= "3.11"\ncolorama==0.4.6 ; sys_platform == \'win32\'\n'
    data, _ = convert(text)
    assert data["project"]["dependencies"] == [
        'numpy ; python_version >= "3.11"',
        "colorama==0.4.6 ; sys_platform == 'win32'",
    ], 'Keep environment markers. A double quote inside a spec must be escaped as \\" in the TOML string.'


def test_option_lines_become_warnings():
    text = "# runtime\nrequests>=2.31,<3\n\n-r dev.txt\nsix==1.17.0\npytest[cov]>=8\nnumpy ; python_version >= \"3.11\"\n--index-url https://example.com/simple\n"
    data, warnings = convert(text)
    assert warnings == [
        "line 4: skipped '-r dev.txt'",
        "line 8: skipped '--index-url https://example.com/simple'",
    ], "Each option line gives \"line N: skipped '<line>'\", with N counted from 1 in the ORIGINAL text (blank lines count)."
    assert data["project"]["dependencies"] == [
        "requests>=2.31,<3",
        "six==1.17.0",
        "pytest[cov]>=8",
        'numpy ; python_version >= "3.11"',
    ], "Option lines are not dependencies; every other spec stays, in order."


def test_option_with_inline_comment_uses_stripped_line():
    data, warnings = convert("-r base.txt   # shared\nsix\n")
    assert warnings == ["line 1: skipped '-r base.txt'"], "Remove the inline comment before building the warning text."
    assert data["project"]["dependencies"] == ["six"], "The spec after the option line is still read."


def test_empty_requirements():
    data, warnings = convert("# nothing yet\n\n")
    assert data["project"]["dependencies"] == [], "No requirements gives dependencies = [] (an empty list, still present)."
    assert warnings == [], "No warnings for a file with only comments."


def test_windows_line_endings():
    data, warnings = convert("six==1.17.0\r\n-r dev.txt\r\nattrs\r\n")
    assert data["project"]["dependencies"] == ["six==1.17.0", "attrs"], "Handle \\r\\n line endings: strip every line."
    assert warnings == ["line 2: skipped '-r dev.txt'"], "The warning must not contain a stray carriage return."


def test_name_and_version_are_strings():
    data, _ = convert("six\n", "a-b", "2.0")
    assert data["project"]["version"] == "2.0", "A version such as 2.0 must be written as a quoted string, not a number."
