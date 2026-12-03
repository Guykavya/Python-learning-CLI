from solution import unreachable

# The chapter's graph (section 7.5):
#
#   one <- two <- three <- idea <- bolder      (idea, bolder: a deleted branch)
#           \
#            `- old                            (left behind by a reset)
CHAPTER = {"one": [], "two": ["one"], "three": ["two"],
           "idea": ["three"], "bolder": ["idea"],
           "old": ["two"]}


def test_chapter_with_reflog():
    got = unreachable(CHAPTER, {"main": "three"}, ["three", "bolder", "idea"])
    assert got == ["old"], (f"Got {got}. The reflog still names bolder (and idea behind it): they are kept. Only "
                            "old is reachable from nothing.")


def test_chapter_without_reflog():
    got = unreachable(CHAPTER, {"main": "three"}, [])
    assert got == ["bolder", "idea", "old"], (f"Got {got}. With no reflog, only one, two, three are reachable from "
                                              "main. Return the rest, sorted.")


def test_reflog_entry_keeps_its_ancestors():
    got = unreachable(CHAPTER, {"main": "three"}, ["bolder"])
    assert got == ["old"], (f"Got {got}. A reflog entry is a starting point like a ref: bolder keeps idea alive too. "
                            "Walk the ancestors of each reflog entry, not only the entry itself.")


def test_ref_keeps_its_whole_history():
    got = unreachable(CHAPTER, {"main": "bolder"}, [])
    assert got == ["old"], f"Got {got}. main at bolder reaches idea, three, two and one. Walk ancestors, not only the tip."


def test_tags_and_detached_head_are_refs_too():
    refs = {"main": "three", "v0.1": "old", "HEAD": "idea"}
    got = unreachable(CHAPTER, refs, [])
    assert got == ["bolder"], (f"Got {got}. Use every VALUE of refs (the commit ids), not the names. The tag keeps "
                               "old, the detached HEAD keeps idea; only bolder is left.")


def test_merged_side_branch_is_kept():
    #   A <- B <---- M      (main)
    #    \         /
    #     `- S1 <-'         (side branch, merged, then its branch was deleted)
    #     \
    #      `- Z             (abandoned)
    graph = {"A": [], "B": ["A"], "S1": ["A"], "M": ["B", "S1"], "Z": ["A"]}
    got = unreachable(graph, {"main": "M"}, [])
    assert got == ["Z"], f"Got {got}. S1 is M's second parent, so it is still reachable. Follow every parent."


def test_nothing_points_anywhere():
    graph = {"c9": [], "c10": ["c9"]}
    got = unreachable(graph, {}, [])
    assert got == ["c10", "c9"], f"Got {got}. No refs and no reflog: every commit may go, in sorted() order."


def test_everything_reachable():
    got = unreachable(CHAPTER, {"main": "bolder", "old-work": "old"}, ["two"])
    assert got == [], f"Got {got}. Every commit is behind one of the refs."
