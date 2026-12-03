import pytest

from solution import MiniGit


def expect_value_error(call, why):
    try:
        call()
    except ValueError:
        return
    except Exception as error:
        pytest.fail(f"Raised {type(error).__name__}: {error}. Expected ValueError. {why}")
    pytest.fail(f"No ValueError was raised. {why}")


def chapter_start():
    """The start of the chapter's story, up to just before the merge.

    c1 A: start <- c2 B: menu <- c4 F: fix on main     (main)
                         \\
                          `- c3 E: topic work          (topic)
    """
    repo = MiniGit()
    repo.commit("A: start", {"app.txt": "line A"})
    repo.commit("B: menu", {"app.txt": "line A\nline B"})
    repo.branch("topic")
    repo.checkout("topic")
    repo.commit("E: topic work", {"topic.txt": "topic 1"})
    repo.checkout("main")
    repo.commit("F: fix on main", {"app.txt": "line A\nline B\nline F"})
    return repo


def test_empty_repository():
    repo = MiniGit()
    assert repo.head == "main", f"head is {repo.head!r}. A new repository is on the (unborn) branch 'main'."
    assert repo.current() is None, f"current() is {repo.current()!r}. No commits yet: None."
    assert repo.graph() == {}, f"graph() is {repo.graph()}. No commits yet."
    assert repo.log() == [], f"log() is {repo.log()}. An empty repository has an empty log, not an error."
    assert repo.reflog == [], f"reflog is {repo.reflog}. Nothing has happened yet."


def test_first_commit():
    repo = MiniGit()
    cid = repo.commit("A: start", {"app.txt": "line A"})
    assert cid == "c1", f"commit() returned {cid!r}. Ids are 'c1', 'c2', ... in creation order; return the new id."
    assert repo.graph() == {"c1": []}, f"graph() is {repo.graph()}. The first commit has no parent."
    assert repo.branches == {"main": "c1"}, f"branches is {repo.branches}. The first commit creates the branch HEAD names."
    assert repo.head == "main", f"head is {repo.head!r}. HEAD still names the branch; the branch moved, not HEAD."
    assert repo.commits["c1"]["files"] == {"app.txt": "line A"}, "The commit's snapshot is the changes on top of nothing."
    assert repo.commits["c1"]["message"] == "A: start", "Store the message."
    assert repo.reflog == [("c1", "commit: A: start")], f"reflog is {repo.reflog}. Expected ('c1', 'commit: A: start')."


def test_commit_keeps_a_full_snapshot():
    repo = MiniGit()
    repo.commit("one", {"a.txt": "a", "b.txt": "b"})
    repo.commit("two", {"b.txt": "B"})
    assert repo.commits["c2"]["files"] == {"a.txt": "a", "b.txt": "B"}, (
        f"c2's files are {repo.commits['c2']['files']}. A commit is a SNAPSHOT: the parent's files updated with the "
        "changes, not only the changes.")
    assert repo.commits["c1"]["files"] == {"a.txt": "a", "b.txt": "b"}, (
        "c1's files changed when c2 was made. Copy the parent's dict (dict(...)) before updating it.")


def test_branch_and_checkout_move_only_the_right_pointer():
    repo = MiniGit()
    repo.commit("one", {"f": "1"})                     # c1, main
    repo.branch("topic")                               # topic = c1, HEAD stays on main
    assert repo.head == "main", "branch() creates a name; it does not switch to it."
    assert repo.branches == {"main": "c1", "topic": "c1"}, f"branches is {repo.branches}."
    repo.checkout("topic")
    assert repo.head == "topic", f"head is {repo.head!r}. checkout of a branch makes HEAD name that branch."
    repo.commit("two", {"f": "2"})                     # c2 on topic
    assert repo.branches == {"main": "c1", "topic": "c2"}, (
        f"branches is {repo.branches}. Only the branch HEAD names moves: topic to c2, main stays at c1.")
    assert repo.reflog[-2:] == [("c1", "checkout: moving to topic"), ("c2", "commit: two")], (
        f"The last reflog entries are {repo.reflog[-2:]}. checkout adds (current commit, 'checkout: moving to topic').")


def test_chapter_three_way_merge():
    repo = chapter_start()
    assert repo.graph() == {"c1": [], "c2": ["c1"], "c3": ["c2"], "c4": ["c2"]}, (
        f"Before the merge the graph is {repo.graph()}. c3 (topic) and c4 (main) both have parent c2.")
    result = repo.merge("topic")
    assert result == "Merge made by three-way merge", f"merge returned {result!r}. main and topic diverged."
    assert repo.graph()["c5"] == ["c4", "c3"], (
        f"c5's parents are {repo.graph().get('c5')}. A merge commit has two parents, OURS (main, c4) first.")
    assert repo.branches["main"] == "c5" and repo.branches["topic"] == "c3", (
        f"branches is {repo.branches}. main moves to the merge commit; topic stays.")
    assert repo.commits["c5"]["files"] == {"app.txt": "line A\nline B\nline F", "topic.txt": "topic 1"}, (
        f"c5's files are {repo.commits['c5']['files']}. app.txt only changed on main, topic.txt only on topic: both go in.")
    assert repo.commits["c5"]["message"] == "Merge branch 'topic'", "The merge commit's message is \"Merge branch 'topic'\"."
    assert repo.log() == ["c5 Merge branch 'topic'", "c4 F: fix on main", "c3 E: topic work", "c2 B: menu",
                          "c1 A: start"], (
        f"log() is {repo.log()}. Every commit reachable from HEAD (both parents of c5), newest first by number.")
    assert repo.reflog[-1] == ("c5", "merge topic: Merge made by three-way merge"), f"Last reflog entry: {repo.reflog[-1]}."


def test_chapter_fast_forward_reset_and_rescue():
    repo = chapter_start()
    repo.merge("topic")                                # c5
    repo.branch("ff")                                  # ff = c5
    repo.checkout("ff")
    repo.commit("G: more", {"topic.txt": "topic 1\ntopic 2"})      # c6 on ff
    repo.checkout("main")
    commits_before = len(repo.commits)
    result = repo.merge("ff")
    assert result == "Fast-forward", f"merge returned {result!r}. main (c5) is an ancestor of ff (c6)."
    assert repo.branches["main"] == "c6", f"main is at {repo.branches['main']}. A fast-forward moves main to c6."
    assert len(repo.commits) == commits_before, "A fast-forward makes NO commit."
    repo.reset_hard("c1")
    assert repo.branches["main"] == "c1", f"main is at {repo.branches['main']}. reset_hard moves the current branch."
    assert repo.log() == ["c1 A: start"], f"log() is {repo.log()}. After the reset only c1 is reachable from main."
    assert len(repo.commits) == 6, "reset_hard deletes no commit: they are only unreachable now."
    repo.reset_hard(repo.reflog[-2][0])               # like reset --hard HEAD@{1}
    assert repo.log()[0] == "c6 G: more", f"log()[0] is {repo.log()[0]!r}. The reflog still knew c6."
    assert repo.reflog[-4:] == [("c5", "checkout: moving to main"), ("c6", "merge ff: Fast-forward"),
                                ("c1", "reset: moving to c1"), ("c6", "reset: moving to c6")], (
        f"The last four reflog entries are {repo.reflog[-4:]}. Compare with chapter section 12.")


def test_reset_hard_accepts_a_branch_name():
    repo = chapter_start()
    repo.reset_hard("topic")
    assert repo.branches["main"] == "c3", f"main is at {repo.branches['main']}. 'topic' resolves to c3."
    assert repo.reflog[-1] == ("c3", "reset: moving to c3"), f"Last reflog entry: {repo.reflog[-1]}. Record the commit id."


def test_already_up_to_date_changes_nothing():
    repo = chapter_start()
    repo.merge("topic")                                # c5 contains topic (c3)
    reflog_before = list(repo.reflog)
    result = repo.merge("topic")
    assert result == "Already up to date.", f"merge returned {result!r}. topic (c3) is already behind main (c5)."
    assert repo.branches["main"] == "c5" and len(repo.commits) == 5, "Already up to date: no commit, no move."
    assert repo.reflog == reflog_before, "Already up to date adds no reflog entry."


def test_conflict_makes_no_commit_and_moves_nothing():
    # The chapter's item.txt (sections 4.1 and 12):
    #   c1 base item <- c3 main: dearer, new title     (main)
    #        \
    #         `- c2 sale: cheaper, size L              (sale)
    repo = MiniGit()
    repo.commit("base item", {"item.txt": "title: Shop\nprice: 10\ncolour: red\nsize: M"})
    repo.branch("sale")
    repo.checkout("sale")
    repo.commit("sale: cheaper, size L", {"item.txt": "title: Shop\nprice: 8\ncolour: red\nsize: L"})
    repo.checkout("main")
    repo.commit("main: dearer, new title", {"item.txt": "title: Corner Shop\nprice: 12\ncolour: red\nsize: M"})
    graph_before, branches_before, reflog_before = repo.graph(), dict(repo.branches), list(repo.reflog)
    result = repo.merge("sale")
    assert result == "CONFLICT in item.txt: fix them, then commit", (
        f"merge returned {result!r}. Both sides changed the price differently: the file conflicts.")
    assert repo.graph() == graph_before, "A conflicted merge must not create a commit."
    assert repo.branches == branches_before, f"branches is {repo.branches}. On conflict nothing moves."
    assert repo.current() == "c3", f"current() is {repo.current()!r}. main stays at c3."
    assert repo.reflog == reflog_before, "On conflict no reflog entry is added."
    nxt = repo.commit("next", {"note.txt": "x"})
    assert nxt == "c4", f"The next commit got id {nxt!r}. The failed merge made no commit, so the next id is c4."


def test_conflict_lists_only_conflicting_files_sorted():
    repo = MiniGit()
    repo.commit("base", {"b.txt": "1", "a.txt": "1", "ok.txt": "1\n2\n3\n4\n5"})
    repo.branch("other")
    repo.checkout("other")
    repo.commit("theirs", {"b.txt": "theirs", "a.txt": "theirs", "ok.txt": "1\n2\n3\n4\nfive"})
    repo.checkout("main")
    repo.commit("ours", {"b.txt": "ours", "a.txt": "ours", "ok.txt": "one\n2\n3\n4\n5"})
    result = repo.merge("other")
    assert result == "CONFLICT in a.txt, b.txt: fix them, then commit", (
        f"merge returned {result!r}. a.txt and b.txt conflict, ok.txt merges cleanly (lines 1 and 5 are far apart). "
        "List the conflicting names sorted, joined by ', '.")


def test_clean_merge_of_one_file_changed_on_both_sides():
    repo = MiniGit()
    repo.commit("base", {"f.txt": "1\n2\n3\n4\n5"})         # c1
    repo.branch("other")
    repo.checkout("other")
    repo.commit("theirs", {"f.txt": "1\n2\n3\n4\nfive"})      # c2
    repo.checkout("main")
    repo.commit("ours", {"f.txt": "one\n2\n3\n4\n5"})         # c3
    result = repo.merge("other")
    assert result == "Merge made by three-way merge", f"merge returned {result!r}. The edits are far apart: clean."
    assert repo.commits["c4"]["files"] == {"f.txt": "one\n2\n3\n4\nfive"}, (
        f"c4's files are {repo.commits['c4']['files']}. Merge the file line by line with the merge base, and join "
        "the lines with '\\n'.")


def test_second_merge_uses_the_new_merge_base():
    # c1 f=a b c d e (main)
    # c2 on topic: line 1 -> A                          topic = c2
    # c3 on main: new file g                            main = c3
    # merge topic into main -> c4, parents [c3, c2]
    # c5 on topic: line 5 -> E                          topic = c5 (parent c2)
    # c6 on main: line 2 -> B                           main = c6 (parent c4)
    # merge topic: the merge base is c2 (not c1): base "A b c d e", ours "A B c d e", theirs "A b c d E"
    #   -> clean "A B c d E". With c1 as the base, line 1-2 would wrongly conflict.
    repo = MiniGit()
    repo.commit("one", {"f": "a\nb\nc\nd\ne"})
    repo.branch("topic")
    repo.checkout("topic")
    repo.commit("A", {"f": "A\nb\nc\nd\ne"})
    repo.checkout("main")
    repo.commit("g", {"g": "x"})
    assert repo.merge("topic") == "Merge made by three-way merge", "First merge: main and topic diverged."
    repo.checkout("topic")
    repo.commit("E", {"f": "A\nb\nc\nd\nE"})
    repo.checkout("main")
    repo.commit("B", {"f": "A\nB\nc\nd\ne"})
    result = repo.merge("topic")
    assert result == "Merge made by three-way merge", (
        f"merge returned {result!r}. The nearest common ancestor is c2 (reachable through c4's second parent). "
        "Merging against the old root c1 makes lines 1-2 conflict.")
    assert repo.graph()["c7"] == ["c6", "c5"], f"c7's parents are {repo.graph().get('c7')}. Ours first."
    assert repo.commits["c7"]["files"] == {"f": "A\nB\nc\nd\nE", "g": "x"}, (
        f"c7's files are {repo.commits['c7']['files']}.")


def test_detached_head():
    repo = MiniGit()
    repo.commit("A", {"f": "1"})                       # c1
    repo.commit("B", {"f": "2"})                       # c2, main
    repo.checkout("c1")
    assert repo.head == "c1" and repo.current() == "c1", "checkout of a commit id detaches HEAD at that commit."
    assert repo.reflog[-1] == ("c1", "checkout: moving to c1"), f"Last reflog entry: {repo.reflog[-1]}."
    cid = repo.commit("X", {"f": "x"})                 # c3, parent c1
    assert cid == "c3" and repo.graph()["c3"] == ["c1"], f"graph is {repo.graph()}. The new commit's parent is c1."
    assert repo.head == "c3", f"head is {repo.head!r}. On a detached HEAD a commit moves HEAD itself."
    assert repo.branches == {"main": "c2"}, f"branches is {repo.branches}. No branch moves on a detached HEAD."
    assert repo.log() == ["c3 X", "c1 A"], f"log() is {repo.log()}."
    repo.checkout("main")
    assert repo.log() == ["c2 B", "c1 A"], f"log() is {repo.log()}. Back on main, c3 is not reachable."


def test_graph_returns_a_copy():
    repo = chapter_start()
    graph = repo.graph()
    graph["c4"].append("c3")
    assert repo.graph()["c4"] == ["c2"], "Changing the dict returned by graph() changed the repository. Return new lists."


def test_errors():
    expect_value_error(lambda: MiniGit().branch("topic"), "There is no commit yet to put a branch on.")
    repo = chapter_start()
    expect_value_error(lambda: repo.branch("topic"), "Branch 'topic' already exists.")
    expect_value_error(lambda: repo.checkout("nope"), "'nope' is neither a branch nor a commit id.")
    expect_value_error(lambda: repo.reset_hard("c99"), "'c99' is neither a branch nor a commit id.")
    expect_value_error(lambda: repo.merge("nope"), "merge() takes a branch name; 'nope' is not one.")
    assert repo.branches == {"main": "c4", "topic": "c3"} and repo.head == "main", (
        f"branches is {repo.branches}, head {repo.head!r}. A failed call must not change anything.")
