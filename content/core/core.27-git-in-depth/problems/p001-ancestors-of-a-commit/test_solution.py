import copy
import time

from solution import ancestors

# The graph of the example:
#
#   A <- B <- C <---- M      (M is a merge: first parent C, second parent D)
#         \          /
#          `- D <---'
GRAPH = {
    "A": [], "B": ["A"], "C": ["B"],
    "D": ["B"],
    "M": ["C", "D"],
}


def test_root_commit_is_its_own_only_ancestor():
    got = ancestors(GRAPH, "A")
    assert got == {"A"}, f"Got {got}. A root has no parents, but it counts as its own ancestor."


def test_tip_is_included():
    got = ancestors(GRAPH, "C")
    assert "C" in got, f"Got {got}. The tip itself is one of its ancestors in this module."
    assert got == {"A", "B", "C"}, f"Got {got}. C -> B -> A: three commits."


def test_returns_a_set():
    got = ancestors(GRAPH, "M")
    assert isinstance(got, set), f"Got a {type(got).__name__}. Return a set: each commit once, order does not matter."


def test_merge_commit_follows_both_parents():
    got = ancestors(GRAPH, "M")
    assert "D" in got, f"Got {got}. D is M's SECOND parent: follow every parent of a merge, not only graph[c][0]."
    assert got == {"A", "B", "C", "D", "M"}, f"Got {got}. Every commit of this graph is an ancestor of M."


def test_side_branch_does_not_see_the_other_line():
    got = ancestors(GRAPH, "D")
    assert got == {"A", "B", "D"}, f"Got {got}. D's parent is B; C and M are not behind D."


def test_graph_is_not_changed():
    before = copy.deepcopy(GRAPH)
    ancestors(GRAPH, "M")
    assert GRAPH == before, "ancestors() changed the graph. Do not pop from or append to the parent lists."


def test_two_merges_and_two_roots():
    # Two separate histories joined by a merge (like `git merge --allow-unrelated-histories`):
    #
    #   R1 <- X1 <---- J <- K
    #                 /
    #   R2 <- Y1 <---'
    graph = {"R1": [], "X1": ["R1"], "R2": [], "Y1": ["R2"], "J": ["X1", "Y1"], "K": ["J"]}
    got = ancestors(graph, "K")
    assert got == {"R1", "X1", "R2", "Y1", "J", "K"}, f"Got {got}. Through J both roots are reachable from K."
    got = ancestors(graph, "Y1")
    assert got == {"R2", "Y1"}, f"Got {got}. Y1 only reaches its own root R2."


def test_many_merges_stay_fast():
    # A ladder of 24 diamonds:  S0 -> (L1, R1) -> S1 -> (L2, R2) -> S2 ...
    # Each S_i is a merge of L_i and R_i, and both have S_{i-1} as parent.
    # There are 2**24 different paths from S24 down to S0 (a walk without a "seen" set takes seconds).
    graph = {"S0": []}
    for i in range(1, 25):
        graph[f"L{i}"] = [f"S{i - 1}"]
        graph[f"R{i}"] = [f"S{i - 1}"]
        graph[f"S{i}"] = [f"L{i}", f"R{i}"]
    start = time.perf_counter()
    got = ancestors(graph, "S24")
    seconds = time.perf_counter() - start
    assert len(got) == len(graph), f"Got {len(got)} commits, expected all {len(graph)}."
    assert seconds < 0.5, (f"Took {seconds:.1f} s. Skip commits you have already seen; "
                           "without a 'seen' check every path is walked separately.")
