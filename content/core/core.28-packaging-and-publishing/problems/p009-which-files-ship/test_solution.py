from solution import select_files

FILES = ["src/greetkit/__init__.py", "src/greetkit/cli.py", "src/greetkit/scratch_notes.txt",
         "tests/test_hello.py", "README.md", ".env", "docs/index.md"]


def test_chapter_examples():
    got = select_files(FILES, ["src/*", "README.md"], ["*scratch*"])
    want = ["README.md", "src/greetkit/__init__.py", "src/greetkit/cli.py"]
    assert got == want, f"Got {got}. 'src/*' includes the package files, '*scratch*' excludes the scratch file, README.md is listed by name."
    got = select_files(FILES, ["*"], [".env", "tests/", "docs/"])
    want = ["README.md", "src/greetkit/__init__.py", "src/greetkit/cli.py", "src/greetkit/scratch_notes.txt"]
    assert got == want, f"Got {got}. '*' includes everything; the excludes remove .env and everything under tests/ and docs/."


def test_excludes_win():
    got = select_files(["a.py", "b.py"], ["*.py"], ["b.py"])
    assert got == ["a.py"], f"Got {got}. b.py matches an include AND an exclude: the exclude wins."


def test_result_is_sorted_text_order():
    got = select_files(["b.py", "a.py", "B.py", "src/z.py", "README.md"], ["*"], [])
    assert got == ["B.py", "README.md", "a.py", "b.py", "src/z.py"], f"Got {got}. Return sorted(...): capital letters sort before lower case."


def test_star_crosses_slashes():
    files = ["src/a.py", "src/app/b.py", "src/app/data/c.csv", "other/src/d.py"]
    got = select_files(files, ["src/*"], [])
    assert got == ["src/a.py", "src/app/b.py", "src/app/data/c.csv"], f"Got {got}. In fnmatch '*' also matches '/', so 'src/*' reaches every depth (but not 'other/src/...': the pattern starts at the path start)."
    got = select_files(files, ["*.csv"], [])
    assert got == ["src/app/data/c.csv"], f"Got {got}. '*.csv' matches a csv file in any folder."


def test_question_mark_and_brackets():
    files = ["a1.py", "a2.py", "a10.py", "b1.py", "a/1.py"]
    got = select_files(files, ["a?.py"], [])
    assert got == ["a1.py", "a2.py"], f"Got {got}. '?' is exactly one character: a10.py has two."
    got = select_files(files, ["[ab]1.py"], [])
    assert got == ["a1.py", "b1.py"], f"Got {got}. '[ab]1.py' is one character from the set a or b, then '1.py'."
    got = select_files(files, ["a?1.py"], [])
    assert got == ["a/1.py"], f"Got {got}. In fnmatch '?' matches any one character, '/' included."
    got = select_files(files, ["[ab][12].py"], [])
    assert got == ["a1.py", "a2.py", "b1.py"], f"Got {got}. [ab] and [12] each match exactly one character."


def test_folder_patterns_match_everything_below():
    files = ["docs/a.md", "docs/x/y.md", "docs", "mydocs/a.md", "src/docs/a.md", "docs_old/a.md"]
    got = select_files(files, ["docs/"], [])
    assert got == ["docs/a.md", "docs/x/y.md"], f"Got {got}. 'docs/' means 'everything below the folder docs at the start': not 'docs' itself, 'mydocs/', 'docs_old/' or 'src/docs/'."


def test_folder_pattern_as_exclude():
    files = ["src/a.py", "src/tests/t.py", "tests/t.py", "tests/sub/u.py"]
    got = select_files(files, ["*.py"], ["tests/"])
    assert got == ["src/a.py", "src/tests/t.py"], f"Got {got}. 'tests/' excludes only the folder at the start of the path; src/tests/t.py stays."


def test_matching_is_case_sensitive():
    got = select_files(["README.md", "readme.md", "Readme.MD"], ["README.md"], [])
    assert got == ["README.md"], f"Got {got}. Use fnmatchcase: the match is case-sensitive on every system."
    got = select_files(["a.PY", "b.py"], ["*.py"], [])
    assert got == ["b.py"], f"Got {got}. '*.py' does not match 'a.PY'."


def test_dot_files_are_matched_by_star():
    got = select_files([".env", ".gitignore", "a.py"], ["*"], [])
    assert got == [".env", ".gitignore", "a.py"], f"Got {got}. '*' matches names that start with a dot as well: exclude .env yourself."


def test_empty_lists():
    assert select_files(FILES, [], []) == [], "No include pattern means nothing is selected."
    assert select_files([], ["*"], []) == [], "No files, nothing selected."
    got = select_files(["b", "a"], ["*"], [])
    assert got == ["a", "b"], f"Got {got}. No excludes: everything that is included, sorted."


def test_inputs_are_not_changed():
    files = ["b.py", "a.py"]
    include = ["*.py"]
    select_files(files, include, [])
    assert files == ["b.py", "a.py"], "Do not sort the input list in place (list.sort); return a new sorted list."
