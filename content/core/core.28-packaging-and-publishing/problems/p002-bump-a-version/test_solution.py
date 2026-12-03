import pytest

from solution import bump


def test_each_part():
    assert bump("1.4.2", "major") == "2.0.0", "major adds 1 to the first number and resets minor and patch to 0."
    assert bump("1.4.2", "minor") == "1.5.0", "minor adds 1 to the second number and resets patch to 0 (not 1.5.2)."
    assert bump("1.4.2", "patch") == "1.4.3", "patch adds 1 to the last number only."


def test_lower_parts_reset():
    assert bump("3.7.9", "major") == "4.0.0", "A major bump resets BOTH lower numbers."
    assert bump("3.7.9", "minor") == "3.8.0", "A minor bump resets the patch number."
    assert bump("0.0.0", "patch") == "0.0.1", "From 0.0.0 a patch bump is 0.0.1."


def test_numbers_are_not_text():
    assert bump("0.9.9", "patch") == "0.9.10", "9 + 1 is 10: convert to int, do not work on single digits."
    assert bump("0.9.9", "minor") == "0.10.0", "0.10.0 is the next minor after 0.9.9."
    assert bump("9.9.9", "major") == "10.0.0", "9 + 1 is 10 for the major number too."
    assert bump("1.10.3", "minor") == "1.11.0", "Compare and add as numbers: 1.10.3 -> 1.11.0."


@pytest.mark.parametrize("version", ["1.5.0rc1", "1.5.0a1", "1.5.0b2", "1.5.0.post1", "1.5.0.dev1", "1.5.0rc1.dev1"])
def test_pre_post_and_dev_versions_are_refused(version):
    with pytest.raises(ValueError) as info:
        bump(version, "patch")
    assert version in str(info.value), f"The ValueError message must contain {version!r}, so the person sees which version was refused."


@pytest.mark.parametrize("version", ["banana", "1.2", "1", "1.2.3.4", "", "v1.2.3", "1.2.x", " 1.2.3"])
def test_other_text_is_refused(version):
    with pytest.raises(ValueError):
        bump(version, "minor")


@pytest.mark.parametrize("part", ["Minor", "MAJOR", "micro", "", "release"])
def test_unknown_part_is_refused(part):
    with pytest.raises(ValueError):
        bump("1.2.3", part)
