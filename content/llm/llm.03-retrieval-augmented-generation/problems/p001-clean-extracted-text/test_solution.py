import pytest

from solution import clean_text

CASES = [
    ("wa-\nterproof", "waterproof", "join a word broken by a hyphen at the end of a line."),
    ("The tent is\nlight and\nstrong.", "The tent is light and strong.", "a line break inside a sentence becomes a space."),
    ("End of a sentence.\nNext line", "End of a sentence.\nNext line", "a line break after the end of a sentence stays."),
    ("Para one.\n\nPara two.", "Para one.\n\nPara two.", "a blank line (paragraph break) stays."),
    ("Heading:\nItem one", "Heading:\nItem one", "a line break after a colon stays (lists, headings)."),
    ("a   b \t c", "a b c", "runs of spaces and tabs become one space."),
    ("   padded text   ", "padded text", "strip the ends."),
    ("a well-known brand", "a well-known brand", "a hyphen that is not at a line break stays."),
]


@pytest.mark.parametrize("raw,expected,why", CASES)
def test_cases(raw, expected, why):
    assert clean_text(raw) == expected, why


def test_the_example():
    assert clean_text("The fly is wa-\nterproof and\nlight.\nIt  weighs\t 2.9 kg.") == "The fly is waterproof and light.\nIt weighs 2.9 kg.", "The worked example in problem.md: join the hyphenated word, turn soft line breaks into spaces, keep the break after a sentence end, collapse extra spaces."
