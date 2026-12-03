from solution import lint_workflow

P1 = "no top-level permissions (the token gets the default rights)"
P4 = "pull_request_target together with a checkout (runs untrusted code with secrets)"
READ = {"contents": "read"}


def clean_steps():
    return [{"uses": "actions/checkout@v5"}, {"run": "uv run pytest -q"}]


def test_chapter_example_exact_messages_and_order():
    # Hand trace: step 1 checkout@main -> rule 2; step 3 echo secret -> rule 3; no permissions -> rule 1;
    # pull_request_target + checkout -> rule 4. Sorted: "job 't' step 1", "job 't' step 3", "no top-level", "pull_request_target".
    bad = {"on": ["pull_request_target"],
           "jobs": {"t": {"steps": [{"uses": "actions/checkout@main"}, {"uses": "actions/setup-python@v6"},
                                    {"run": "echo ${{ secrets.TOKEN }}"}]}}}
    got = lint_workflow(bad)
    want = ["job 't' step 1: actions/checkout@main is not pinned (uses a moving branch)",
            "job 't' step 3: a secret is printed with echo", P1, P4]
    assert got == want, f"Got {got}. Use the exact message texts of the statement, one per finding, and return them sorted."


def test_clean_workflow_gives_empty_list():
    wf = {"on": "push", "permissions": READ, "jobs": {"test": {"steps": clean_steps()}}}
    assert lint_workflow(wf) == [], "A workflow with permissions, a pinned action and no secret printing has no issues: return []."


def test_rule1_missing_permissions_only():
    got = lint_workflow({"on": "push", "jobs": {}})
    assert got == [P1], f"Got {got}. A workflow without top-level permissions gets exactly the rule-1 message."
    assert lint_workflow({"on": "push", "permissions": {}, "jobs": {}}) == [], "An empty permissions dict is still a permissions key: rule 1 is satisfied."


def test_rule1_job_level_permissions_do_not_count():
    wf = {"on": "push", "jobs": {"publish": {"permissions": {"id-token": "write"}, "steps": clean_steps()}}}
    assert lint_workflow(wf) == [P1], "Only the workflow-level permissions key counts; a job's own permissions do not satisfy rule 1."


def test_rule2_moving_branches_and_missing_reference():
    wf = {"permissions": READ, "jobs": {"a": {"steps": [
        {"uses": "actions/checkout@master"},
        {"uses": "owner/tool"},
        {"uses": "owner/tool@main"},
        {"uses": "actions/checkout@v5"},
        {"uses": "owner/tool@" + "a" * 40},
        {"uses": "./.github/actions/local"},
        {"run": "echo hi"},
    ]}}}
    got = lint_workflow(wf)
    want = ["job 'a' step 1: actions/checkout@master is not pinned (uses a moving branch)",
            "job 'a' step 2: owner/tool is not pinned (uses a moving branch)",
            "job 'a' step 3: owner/tool@main is not pinned (uses a moving branch)"]
    assert got == want, f"Got {got}. Flag @main, @master and a missing reference; tags, commit hashes and local ./ actions are fine. Steps are numbered from 1."


def test_rule2_names_the_job_and_numbers_steps_per_job():
    wf = {"permissions": READ, "jobs": {"one": {"steps": [{"run": "x"}]},
                                        "two": {"steps": [{"run": "x"}, {"uses": "a/b@main"}]}}}
    got = lint_workflow(wf)
    assert got == ["job 'two' step 2: a/b@main is not pinned (uses a moving branch)"], f"Got {got}. The step number restarts at 1 in every job, and the job name is written with repr (single quotes)."


def test_rule3_echo_of_a_secret():
    wf = {"permissions": READ, "jobs": {"a": {"steps": [
        {"run": "echo ${{ secrets.TOKEN }}"},
        {"run": "echo token=${{secrets.TOKEN}}"},
        {"run": "echo hello"},
        {"run": "uv run python publish.py", "env": {"TOKEN": "${{ secrets.TOKEN }}"}},
        {"run": "curl -H \"Authorization: ${{ secrets.TOKEN }}\" https://example.invalid"},
    ]}}}
    got = lint_workflow(wf)
    want = ["job 'a' step 1: a secret is printed with echo", "job 'a' step 2: a secret is printed with echo"]
    assert got == want, f"Got {got}. Flag echo followed by a secrets expression (spaces optional) on the same line; do not flag env/with uses or other commands."


def test_rule3_same_line_and_once_per_step():
    # Hand trace: step 1 has echo on line 1 and the secret on line 2 -> not the same line -> no issue.
    # Step 2 has two lines that both print a secret -> one message only.
    wf = {"permissions": READ, "jobs": {"a": {"steps": [
        {"run": "echo start\nuse ${{ secrets.TOKEN }}"},
        {"run": "echo ${{ secrets.A }}\necho ${{ secrets.B }}"},
    ]}}}
    got = lint_workflow(wf)
    assert got == ["job 'a' step 2: a secret is printed with echo"], f"Got {got}. echo and the secret must be on the same line, and a step is reported once."


def test_rule4_trigger_shapes():
    steps = [{"uses": "actions/checkout@v5"}]
    for on in ("pull_request_target", ["push", "pull_request_target"], {"pull_request_target": None, "push": {}}):
        got = lint_workflow({"on": on, "permissions": READ, "jobs": {"a": {"steps": steps}}})
        assert got == [P4], f"Got {got} for on={on!r}. The triggers can be a text, a list or a dict (use its keys)."


def test_rule4_accepts_the_true_key_of_yaml():
    # PyYAML turns the key on into True.
    wf = {True: {"pull_request_target": None}, "permissions": READ, "jobs": {"a": {"steps": [{"uses": "actions/checkout@v5"}]}}}
    assert lint_workflow(wf) == [P4], "The key of 'on' can be True (what PyYAML makes). Use wf.get('on', wf.get(True))."


def test_rule4_needs_both_the_trigger_and_a_checkout():
    no_checkout = {"on": "pull_request_target", "permissions": READ, "jobs": {"a": {"steps": [{"uses": "actions/github-script@v7"}]}}}
    assert lint_workflow(no_checkout) == [], "pull_request_target without a checkout is not flagged by this rule."
    plain_pr = {"on": "pull_request", "permissions": READ, "jobs": {"a": {"steps": [{"uses": "actions/checkout@v5"}]}}}
    assert lint_workflow(plain_pr) == [], "A checkout under the normal pull_request event is fine."
    pinned = {"on": "pull_request_target", "permissions": READ,
              "jobs": {"a": {"steps": [{"uses": "actions/checkout@" + "b" * 40}]}}}
    assert lint_workflow(pinned) == [P4], "Even a pinned checkout counts: the problem is what runs, not the reference."


def test_checkout_in_another_job_counts():
    wf = {"on": ["pull_request_target"], "permissions": READ,
          "jobs": {"label": {"steps": [{"run": "echo x"}]}, "test": {"steps": [{"uses": "actions/checkout@v5"}]}}}
    assert lint_workflow(wf) == [P4], "Any job's checkout counts for rule 4, not only the first job."


def test_missing_keys_do_not_crash():
    wf = {"permissions": READ, "jobs": {"a": {}, "b": {"steps": [{}, {"name": "only a name"}]}}}
    assert lint_workflow(wf) == [], "A job without steps, or a step without uses/run, must not crash."
    assert lint_workflow({}) == [P1], "An empty workflow has only the permissions finding (and must not crash on a missing 'on' or 'jobs')."


def test_input_is_not_changed():
    wf = {"on": "push", "jobs": {"a": {"steps": [{"uses": "x/y@main"}]}}}
    import copy
    before = copy.deepcopy(wf)
    lint_workflow(wf)
    assert wf == before, "The workflow dict you were given was changed."
