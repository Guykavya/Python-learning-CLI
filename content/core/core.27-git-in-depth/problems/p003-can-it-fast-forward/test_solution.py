from solution import is_fast_forward

#   A <- B <- C <- D      (feature)
#         \
#          `- E           (main moved on)
GRAPH = {"A": [], "B": ["A"], "C": ["B"], "D": ["C"], "E": ["B"]}


def test_behind_can_fast_forward():
    assert is_fast_forward(GRAPH, "B", "D") is True, "B is an ancestor of D, so main at B can move forward to D."


def test_many_steps_forward():
    assert is_fast_forward(GRAPH, "A", "D") is True, (
        "A is three commits behind D. A fast-forward can jump many commits, not only to a direct child.")


def test_equal_is_true():
    assert is_fast_forward(GRAPH, "C", "C") is True, (
        "A commit is its own ancestor, so merging a branch into itself 'moves' zero steps: True.")


def test_ahead_is_not_a_fast_forward():
    assert is_fast_forward(GRAPH, "D", "B") is False, (
        "D is AHEAD of B. Merging B into D is 'already up to date', not a fast-forward. Check current in ancestors(other).")


def test_diverged_cannot_fast_forward():
    assert is_fast_forward(GRAPH, "E", "D") is False, "E is not an ancestor of D: the branches diverged."
    assert is_fast_forward(GRAPH, "D", "E") is False, "D is not an ancestor of E either."


def test_reached_through_a_second_parent():
    #   A <- B <- C <---- M      (main merged topic)
    #         \         /
    #          `- T1 <-'         (topic)
    graph = {"A": [], "B": ["A"], "C": ["B"], "T1": ["B"], "M": ["C", "T1"]}
    assert is_fast_forward(graph, "T1", "M") is True, (
        "T1 is M's SECOND parent, so topic at T1 can fast-forward to M. Follow every parent, not only the first.")
    assert is_fast_forward(graph, "M", "T1") is False, "M is ahead of T1: not a fast-forward."
