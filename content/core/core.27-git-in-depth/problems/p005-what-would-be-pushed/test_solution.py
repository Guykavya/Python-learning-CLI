from solution import commits_to_push

#   A <- B <- C <- D
LINE = {"A": [], "B": ["A"], "C": ["B"], "D": ["C"]}


def test_ahead_by_two():
    got = commits_to_push(LINE, "D", "B")
    assert got == ["D", "C"], f"Got {got}. Local D has C and D that remote B lacks; newest first: D, then C."


def test_nothing_to_push_when_equal():
    got = commits_to_push(LINE, "C", "C")
    assert got == [], f"Got {got}. Local and remote are the same commit: nothing to send."


def test_nothing_to_push_when_behind():
    got = commits_to_push(LINE, "B", "D")
    assert got == [], (f"Got {got}. Local B is BEHIND remote D. You computed ancestors(remote) - ancestors(local) "
                       "(what you would pull); a push sends ancestors(local) - ancestors(remote).")


def test_never_pushed_sends_everything():
    got = commits_to_push(LINE, "C", None)
    assert got == ["C", "B", "A"], f"Got {got}. remote=None means the branch was never pushed: every ancestor of C, newest first."


def test_diverged_returns_only_local_commits():
    #   A <- B <- C <- D      (local)
    #         \
    #          `- E           (remote: someone else pushed E)
    graph = {"A": [], "B": ["A"], "C": ["B"], "D": ["C"], "E": ["B"]}
    got = commits_to_push(graph, "D", "E")
    assert got == ["D", "C"], f"Got {got}. E is not ours, and A, B are shared: only D and C are local-only."


def test_order_is_creation_order_not_alphabetical():
    # Made in this order: c1 ... c11, a straight line. The remote is at c8.
    graph = {"c1": []}
    for i in range(2, 12):
        graph[f"c{i}"] = [f"c{i - 1}"]
    got = commits_to_push(graph, "c11", "c8")
    assert got == ["c11", "c10", "c9"], (
        f"Got {got}. Newest first means the reverse of the dict's order. sorted() puts 'c10' before 'c9'.")


def test_merged_side_branch_commits_are_pushed_too():
    # Made in this order: A, B, S1, S2, C, M.  M merges the side branch S1-S2 into main.
    #
    #   A <- B <- C <---- M       (local main)
    #   ^    \          /
    #   |     `- S1 <- S2         (a side branch, merged locally)
    #   remote is at A
    graph = {"A": [], "B": ["A"], "S1": ["B"], "S2": ["S1"], "C": ["B"], "M": ["C", "S2"]}
    got = commits_to_push(graph, "M", "A")
    assert got == ["M", "C", "S2", "S1", "B"], (
        f"Got {got}. S1 and S2 come in through M's second parent and are pushed too. Order: reverse creation order "
        "(M, C, S2, S1, B).")


def test_graph_order_decides_not_the_letters():
    # Made in this order: Z, Y, X (letters going backwards on purpose).
    graph = {"Z": [], "Y": ["Z"], "X": ["Y"]}
    got = commits_to_push(graph, "X", None)
    assert got == ["X", "Y", "Z"], f"Got {got}. X was made last, so it comes first. Use the dict's order, not sorted()."
