import pytest

from conftest import ApprovalRequest
from solution import Approval, InteractiveApprover, UserAborted

REQ = ApprovalRequest.make("trash", {"path": "inbox/todo (copy).txt"}, "TRASH the file inbox/todo (copy).txt (22 characters)", "destructive")


class Terminal:
    """Records everything printed and every prompt, in order; answers from a list."""
    def __init__(self, *answers):
        self.answers, self.log = list(answers), []

    def input(self, prompt):
        self.log.append(("input", prompt))
        if not self.answers:
            raise EOFError
        return self.answers.pop(0)

    def print(self, text):
        self.log.append(("print", text))


def ask(answer):
    t = Terminal(answer)
    return InteractiveApprover(t.input, t.print).decide(REQ), t


@pytest.mark.parametrize("answer", ["y", "Y", "yes", "YES", "Yes", "  y  ", "yes\n"])
def test_an_explicit_yes_approves(answer):
    a, _ = ask(answer)
    assert a.approved is True, f"{answer!r} is an explicit yes (y or yes, any case, spaces stripped)."
    assert a.action_hash == REQ.action_hash, "the answer is bound to the action it was given for: copy request.action_hash."


@pytest.mark.parametrize("answer", ["", "n", "no", "yes please", "yeah", "ok", "sure", "ye", "y y", "1", "true", "oui"])
def test_everything_else_is_no(answer):
    a, _ = ask(answer)
    assert a.approved is False, f"{answer!r} is not an explicit yes: when a safety question is ambiguous, the safe reading (no) wins."
    assert isinstance(a, Approval) and a.action_hash == REQ.action_hash, "The answer must be an Approval object that carries the action hash of the request."


def test_closed_input_is_no():
    t = Terminal()                                  # input raises EOFError, like a closed pipe or Ctrl+D
    a = InteractiveApprover(t.input, t.print).decide(REQ)
    assert a.approved is False, "EOFError means nobody is there to answer: that is a NO, never a crash and never a yes."


@pytest.mark.parametrize("answer", ["q", "Q", " quit "])
def test_q_stops_the_whole_run(answer):
    with pytest.raises(UserAborted):
        ask(answer)
        pytest.fail(f"{answer!r} means 'stop the whole run': raise UserAborted so the loop ends, not just this action.")


def test_the_person_sees_the_real_preview_before_answering():
    _, t = ask("n")
    kinds = [k for k, _ in t.log]
    assert kinds[0] == "print" and "input" in kinds, "print the request BEFORE asking."
    first = t.log[0][1]
    assert first == f"The agent wants to: {REQ.preview}   [destructive, id {REQ.action_hash}]", f"show preview, risk and id in the chapter's format (got {first!r})."
    assert ("input", "Allow? [y/N/q] ") in t.log, "the prompt shows the choices; the capital N says the default is no."
    assert t.log[-1] == ("print", "  -> no"), "echo the decision as it was understood."


def test_echo_of_a_yes():
    _, t = ask("Y")
    assert t.log[-1] == ("print", "  -> yes"), "The approver must echo the answer, so the log ends with (print, \"  -> yes\") for Y."


def test_one_question_per_request():
    t = Terminal("y", "y")
    ap = InteractiveApprover(t.input, t.print)
    ap.decide(REQ)
    assert [k for k, _ in t.log].count("input") == 1, "ask exactly once per request."
    assert len(t.answers) == 1, "Only one answer may be consumed per request: do not read a second line."
