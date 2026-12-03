from solution import pip_to_uv


def test_install_one_and_many():
    assert pip_to_uv("pip install requests") == "uv add requests", "pip install x becomes uv add x."
    assert pip_to_uv("pip install requests flask") == "uv add requests flask", "Keep every package name."
    assert pip_to_uv("pip install 'requests>=2'") == "uv add 'requests>=2'", "Keep a version spec exactly as written."


def test_install_from_requirements_file():
    assert pip_to_uv("pip install -r requirements.txt") == "uv pip install -r requirements.txt", (
        "The -r form must become 'uv pip install -r ...', not 'uv add -r ...'. "
        "Check the more specific rule BEFORE the general 'pip install' rule: an if-chain stops at the first match."
    )


def test_uninstall():
    assert pip_to_uv("pip uninstall requests") == "uv remove requests", "pip uninstall x becomes uv remove x."


def test_uninstall_drops_the_yes_flag():
    assert pip_to_uv("pip uninstall -y requests") == "uv remove requests", (
        "uv remove has no -y flag (it never asks). Drop '-y' from the arguments."
    )
    assert pip_to_uv("pip uninstall requests -y six") == "uv remove requests six", (
        "-y may appear anywhere in the arguments; drop it wherever it is and keep the packages."
    )


def test_freeze():
    assert pip_to_uv("pip freeze") == "uv pip freeze", "pip freeze becomes uv pip freeze."


def test_venv_default_folder():
    assert pip_to_uv("python -m venv .venv") == "uv venv", (
        "'python -m venv .venv' is the common case and becomes plain 'uv venv' (uv uses .venv by default). "
        "A rule that compares the whole command with == never matches when there are extra words."
    )
    assert pip_to_uv("python -m venv") == "uv venv", "The folder name is optional in the input too."


def test_venv_other_folder():
    assert pip_to_uv("python -m venv env") == "uv venv env", "A folder other than .venv is kept: uv venv env."


def test_unknown_commands_give_none():
    assert pip_to_uv("pip list") is None, "There is no rule for 'pip list': return None."
    assert pip_to_uv("ls -la") is None, "Commands that are not pip or venv commands give None."
    assert pip_to_uv("") is None, "An empty command gives None, not an IndexError."
