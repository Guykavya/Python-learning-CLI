from solution import triggers

WF = {"on": {"push": {"branches": ["main", "release/*"]}, "pull_request": None}}


def test_chapter_example_table():
    cases = [("push", "main", True), ("push", "release/1.2", True), ("push", "feature/x", False),
             ("pull_request", "feature/x", True), ("workflow_dispatch", None, False)]
    for event, branch, want in cases:
        got = triggers(WF, event, branch)
        assert got is want, f"triggers(WF, {event!r}, {branch!r}) gave {got}, expected {want}. branches is an allow-list for push; pull_request has no options, so no filter."


def test_text_form_of_on():
    wf = {"on": "push"}
    assert triggers(wf, "push") is True, "on: push (a text) must run for the event 'push'."
    assert triggers(wf, "push", "anything") is True, "A text on has no branch filter: any branch runs."
    assert triggers(wf, "pull_request") is False, "on: push must not run for pull_request."


def test_list_form_of_on():
    wf = {"on": ["push", "workflow_dispatch"]}
    assert triggers(wf, "workflow_dispatch") is True, "An event in the list must run the workflow."
    assert triggers(wf, "push", "feature/x") is True, "A list has no branch filter: any branch runs."
    assert triggers(wf, "pull_request", "main") is False, "An event that is not in the list must not run."


def test_yaml_true_key_is_accepted():
    # PyYAML (YAML 1.1) turns the key on into True; the function must read it.
    wf = {True: {"push": {"branches": ["main"]}}}
    assert triggers(wf, "push", "main") is True, "The key of 'on' can be True (what PyYAML makes). Use workflow.get('on', workflow.get(True))."
    assert triggers(wf, "push", "dev") is False, "With the True key the branch filter must still work."
    assert triggers({True: "push"}, "push") is True, "The True key with a text value must work too."
    assert triggers({True: ["push"]}, "push") is True, "The True key with a list value must work too."


def test_no_on_key_never_runs():
    assert triggers({"jobs": {}}, "push", "main") is False, "A workflow without an on key never runs: return False, do not crash."


def test_empty_options_dict_and_none_are_no_filter():
    wf = {"on": {"push": {}, "pull_request": None}}
    assert triggers(wf, "push", "x") is True, "push: {} has no options, so every branch runs."
    assert triggers(wf, "pull_request", "x") is True, "pull_request: (None) has no options, so every branch runs. Do not call .get on None."


def test_branches_ignore():
    wf = {"on": {"push": {"branches-ignore": ["docs/*", "wip"]}}}
    assert triggers(wf, "push", "main") is True, "A branch that matches no ignore pattern runs."
    assert triggers(wf, "push", "docs/readme") is False, "A branch that matches a branches-ignore pattern must not run."
    assert triggers(wf, "push", "wip") is False, "An exact name in branches-ignore must not run."
    assert triggers(wf, "push", "wip2") is True, "'wip' is not a pattern for 'wip2'; the whole name must match."


def test_both_filters_must_pass():
    # Hand trace: allow release/*, ignore release/old*. release/1.0 passes both; release/old-3 fails the second.
    wf = {"on": {"push": {"branches": ["release/*"], "branches-ignore": ["release/old*"]}}}
    assert triggers(wf, "push", "release/1.0") is True, "release/1.0 matches branches and not branches-ignore: it runs."
    assert triggers(wf, "push", "release/old-3") is False, "Matches branches but also branches-ignore: the ignore list wins here."
    assert triggers(wf, "push", "main") is False, "Does not match branches: it must not run."


def test_star_matches_slash_in_this_model():
    wf = {"on": {"push": {"branches": ["release/*"]}}}
    assert triggers(wf, "push", "release/1.2/rc1") is True, "In this simplified model * also matches '/', so release/* matches release/1.2/rc1."


def test_matching_is_case_sensitive():
    wf = {"on": {"push": {"branches": ["main"]}}}
    assert triggers(wf, "push", "Main") is False, "Patterns are case-sensitive: use fnmatchcase, not fnmatch."


def test_no_branch_skips_the_filters():
    wf = {"on": {"push": {"branches": ["main"]}, "pull_request": {"branches-ignore": ["wip"]}}}
    assert triggers(wf, "push") is True, "With branch=None the filters are not applied: a listed event returns True."
    assert triggers(wf, "pull_request") is True, "With branch=None a branches-ignore filter is not applied either."
    assert triggers(wf, "release") is False, "An event that is not listed is False, with or without a branch."
    assert triggers(wf, "release", "main") is False, "An event that is not listed is False whatever the branch."


def test_other_option_keys_are_ignored():
    wf = {"on": {"push": {"tags": ["v*"], "paths": ["src/**"]}}}
    assert triggers(wf, "push", "any") is True, "Keys other than branches / branches-ignore are ignored in this model."
