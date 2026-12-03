from solution import merge_base

# The chapter's graph (section 3.4):
#
#   A <- B <- C <- D <- F      (main)
#                   \
#                    `- E      (topic)
FORK = {"A": [], "B": ["A"], "C": ["B"], "D": ["C"], "E": ["D"], "F": ["D"]}


def test_forked_branches():
    got = merge_base(FORK, "F", "E")
    assert got == "D", f"Got {got!r}. D is the NEAREST common ancestor; A, B and C are common too but behind D."


def test_order_of_arguments_does_not_matter():
    got = merge_base(FORK, "E", "F")
    assert got == "D", f"Got {got!r}. merge_base(a, b) and merge_base(b, a) give the same commit."


def test_one_is_an_ancestor_of_the_other():
    got = merge_base(FORK, "B", "E")
    assert got == "B", f"Got {got!r}. B is an ancestor of E, and a commit counts as its own ancestor, so the base is B."
    got = merge_base(FORK, "E", "B")
    assert got == "B", f"Got {got!r}. Same pair the other way round."


def test_same_commit():
    got = merge_base(FORK, "D", "D")
    assert got == "D", f"Got {got!r}. The merge base of a commit with itself is that commit."


def test_returns_one_id_not_a_collection():
    got = merge_base(FORK, "F", "E")
    assert isinstance(got, str), f"Got a {type(got).__name__}. Return one commit id (a string), not a set or list."


def test_after_a_merge_the_base_moves_forward():
    # main merged topic once (M), then both sides went on:
    #
    #   A <- B <- C <---- M <- G       (main)
    #         \         /
    #          `- D <- E <- H          (topic)
    graph = {"A": [], "B": ["A"], "C": ["B"], "D": ["B"], "E": ["D"],
             "M": ["C", "E"], "G": ["M"], "H": ["E"]}
    got = merge_base(graph, "G", "H")
    assert got == "E", (f"Got {got!r}. E is reachable from G through M's SECOND parent, so E (not B) is the "
                        "nearest common ancestor. Follow every parent.")


def test_criss_cross_accepts_either_best_ancestor():
    # Criss-cross: X and Y both start from B, then each branch merges the other one.
    #
    #             X <------ MX      MX: parents [X, Y]   (main)
    #            /  \    /
    #   A <- B <     \  /           the two second-parent arrows cross
    #            \    /\
    #             Y <------ MY      MY: parents [Y, X]   (topic)
    graph = {"A": [], "B": ["A"], "X": ["B"], "Y": ["B"],
             "MX": ["X", "Y"], "MY": ["Y", "X"]}
    got = merge_base(graph, "MX", "MY")
    assert got in ("X", "Y"), (f"Got {got!r}. The common ancestors are X, Y, B and A; B and A are behind X, "
                               "so the best ones are X and Y. Either is accepted.")


def test_unrelated_histories_have_no_base():
    graph = {"A": [], "B": ["A"], "R": [], "S": ["R"]}
    got = merge_base(graph, "B", "S")
    assert got is None, f"Got {got!r}. B and S share no commit at all: return None (and do not crash on min() of nothing)."


def test_long_linear_history():
    # c0 <- c1 <- ... <- c29, and a side commit s on c10
    graph = {"c0": []}
    for i in range(1, 30):
        graph[f"c{i}"] = [f"c{i - 1}"]
    graph["s"] = ["c10"]
    got = merge_base(graph, "c29", "s")
    assert got == "c10", f"Got {got!r}. The side commit s starts from c10, so c10 is the nearest common ancestor."
