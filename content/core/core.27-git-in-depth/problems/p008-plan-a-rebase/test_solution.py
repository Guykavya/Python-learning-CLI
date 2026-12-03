from solution import rebase_plan

#   A <- B <- C <- D      (feature)
#         \
#          `- E           (main)
GRAPH = {"A": [], "B": ["A"], "C": ["B"], "D": ["C"], "E": ["B"]}


def own_patches(graph):
    """Every commit its own change: patch id 'p-<id>'."""
    return {c: f"p-{c}" for c in graph}


def test_chapter_rebase():
    got = rebase_plan(GRAPH, own_patches(GRAPH), "D", "E")
    assert got == ["C", "D"], f"Got {got}. feature has C and D that main lacks; replay them OLDEST first: C, then D."


def test_cherry_picked_change_is_skipped():
    patch = own_patches(GRAPH)
    patch["E"] = "p-C"                     # E carries the same change as C
    got = rebase_plan(GRAPH, patch, "D", "E")
    assert got == ["D"], f"Got {got}. E has C's patch id, so C's change is already on main: skip C."


def test_branch_already_in_onto_gives_nothing():
    got = rebase_plan(GRAPH, own_patches(GRAPH), "B", "E")
    assert got == [], f"Got {got}. B is an ancestor of E: nothing of the branch is missing from onto."


def test_order_comes_from_parents_not_from_names():
    #   r <- k3 <- k1 <- k2      (branch; names out of order on purpose)
    #    \
    #     `- m                   (onto)
    graph = {"r": [], "k3": ["r"], "k1": ["k3"], "k2": ["k1"], "m": ["r"]}
    got = rebase_plan(graph, own_patches(graph), "k2", "m")
    assert got == ["k3", "k1", "k2"], (f"Got {got}. Oldest first means following the parent links: k3 is the parent "
                                       "of k1, k1 of k2. Do not sort the ids.")


def test_several_skips_deep_in_onto():
    #   A <- B <- C1 <- C2 <- C3 <- C4      (feature)
    #         \
    #          `- M1 <- M2                  (main; M1 = cherry-pick of C2, M2 = cherry-pick of C4)
    graph = {"A": [], "B": ["A"], "C1": ["B"], "C2": ["C1"], "C3": ["C2"], "C4": ["C3"],
             "M1": ["B"], "M2": ["M1"]}
    patch = own_patches(graph)
    patch["M1"] = "p-C2"
    patch["M2"] = "p-C4"
    got = rebase_plan(graph, patch, "C4", "M2")
    assert got == ["C1", "C3"], (f"Got {got}. C2's change is in M1 and C4's in M2, both behind onto: compare with the "
                                 "patch ids of ALL ancestors of onto, not only onto itself.")


def test_change_behind_a_second_parent_of_onto():
    #   A <- B <- C <- D             (feature)
    #         \
    #          +- E <---- MM         (main; MM merges side branch X)
    #           \       /
    #            `- X <'             X = cherry-pick of C
    graph = {"A": [], "B": ["A"], "C": ["B"], "D": ["C"], "E": ["B"], "X": ["B"], "MM": ["E", "X"]}
    patch = own_patches(graph)
    patch["X"] = "p-C"
    got = rebase_plan(graph, patch, "D", "MM")
    assert got == ["D"], (f"Got {got}. X is reachable from MM through its SECOND parent, and carries C's change: "
                          "skip C.")


def test_ids_are_compared_by_patch_not_by_id():
    patch = own_patches(GRAPH)
    patch["D"] = "p-E"                     # D carries the same change as E
    got = rebase_plan(GRAPH, patch, "D", "E")
    assert got == ["C"], f"Got {got}. D's patch id equals E's: that change is already on main, so only C is replayed."
