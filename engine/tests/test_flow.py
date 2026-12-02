import shutil

from learn import cli, content, db, progress, runner
from learn.syllabus import load


def run(*args):
    return cli.main(list(args))


def test_syllabus_prerequisites_exist(home):
    syl = load()
    ids = {m.id for m in syl.modules()}
    for m in syl.modules():
        for r in m.requires + m.requires_any:
            assert r in ids, f"{m.id} requires unknown {r}"


def test_validate_runs_on_a_problem(home):
    # Full content validation is `learn validate`; this only exercises the path quickly.
    assert run("validate", "dsa.00.p001") == 0


def test_solve_flow_records_progress(home, capsys):
    assert run("init") == 0
    assert run("start", "core.02.p001") == 0
    assert run("check") == 0          # starter fails, recorded as failed check
    prob = content.get("core.02.p001")
    shutil.copy(prob.file("reference.py"), prob.work_path() / "solution.py")
    assert run("check") == 0
    conn = db.connect()
    st = db.problem_state(conn, "core.02.p001")
    assert st["status"] == "solved"
    assert st["failed_checks"] == 1
    assert 0 < st["last_quality"] < 1
    assert st["review_due"] > db.today()
    assert db.day_count(conn) == 1


def test_check_next_starts_the_next_plan_item(home, capsys):
    assert run("init") == 0
    assert run("start", "core.02.p001") == 0
    assert run("check") == 0          # starter fails
    prob = content.get("core.02.p001")
    shutil.copy(prob.file("reference.py"), prob.work_path() / "solution.py")
    assert run("check", "--next") == 0
    conn = db.connect()
    assert db.problem_state(conn, "core.02.p001")["status"] == "solved", "the pass should still be recorded first"
    started = [r[0] for r in conn.execute("SELECT problem_id FROM problem_state WHERE status = 'started'")]
    assert len(started) == 1, f"--next should start exactly one new item, found {started}"
    assert started[0] != "core.02.p001", "--next must move on, not stay on the problem just solved"


def test_check_next_does_nothing_after_a_failure(home):
    assert run("init") == 0
    assert run("start", "core.02.p001") == 0
    assert run("check", "--next") == 0          # starter fails, so no move
    conn = db.connect()
    started = [r[0] for r in conn.execute("SELECT problem_id FROM problem_state WHERE status = 'started'")]
    assert started == ["core.02.p001"], f"a failed check must keep you on the same problem, found {started}"


def test_trace_empty_answer_is_not_an_attempt(home):
    run("init")
    run("start", "core.02.p003")
    run("check")
    conn = db.connect()
    assert conn.execute("SELECT COUNT(*) FROM attempts").fetchone()[0] == 0


def test_solution_requires_attempt(home):
    run("init")
    run("start", "core.02.p002")
    assert run("solution") == 1
    assert run("solution", "--force") == 0


def test_plan_skips_modules_without_content(home):
    shutil.rmtree(next((home / "content" / "core").glob("core.01-*")))
    content.reload()
    run("init")
    conn = db.connect()
    plan = progress.plan_today(conn, load(), {"plan": {"daily_minutes": 60, "focus": ["core", "dsa"]}})
    assert plan, "plan should not be empty when content exists"
    assert all(item.problem.module_id != "core.01" for item in plan if item.problem)
    assert any(item.track == "dsa" for item in plan)


def test_syllabus_is_honest_about_unwritten_modules(home, capsys):
    run("init")
    capsys.readouterr()
    run("syllabus", "swe")
    out = capsys.readouterr().out
    swe_modules = list(load().track("swe").modules)
    swe_with_problems = sum(1 for m in swe_modules if content.problems_for_module(m.id))
    if swe_with_problems < len(swe_modules):
        assert "chapter ready" in out, "a module with a chapter but no problems must say so, not show 0/N"
    assert f"Problems written: {swe_with_problems} of {len(swe_modules)}" in out, "the summary line should count only modules that have problems"
    assert "Chapters written: 11 of 11" in out, "every swe module has a chapter"

    run("syllabus", "dsa")
    out = capsys.readouterr().out
    syl_modules = list(load().track("dsa").modules)
    with_problems = sum(1 for m in syl_modules if content.problems_for_module(m.id))
    assert f"Problems written: {with_problems} of {len(syl_modules)}" in out, "the problem count must match what is on disk"
    assert with_problems >= 2, "dsa has at least its first two modules written"


def test_goto_warns_when_module_has_no_content(home, capsys, monkeypatch):
    run("init")
    capsys.readouterr()
    # Pretend one module has no problems yet, so the test does not depend on what is written.
    target = load().tracks[0].modules[0].id
    real = content.problems_for_module
    monkeypatch.setattr(content, "problems_for_module", lambda mid: [] if mid == target else real(mid))
    run("goto", target)
    out = capsys.readouterr().out
    assert "no problems written yet" in out, "jumping to an unwritten module should warn that the plan will skip it"


def test_trace_normalise_ignores_comments_and_trailing_space():
    assert runner.normalise("# note\n1  \n2\n\n") == ["1", "2"]


def _fake_progress(home):
    """Run init and add the kind of files a learner builds up."""
    run("init")
    solution = home / "my-work" / "core" / "core.01" / "p001" / "solution.py"
    solution.parent.mkdir(parents=True)
    solution.write_text("print('my answer')\n", encoding="utf-8")
    (home / "playground" / "notes.py").write_text("x = 1\n", encoding="utf-8")
    conn = db.connect()
    db.set_meta(conn, "marker", "old progress")
    conn.commit()
    conn.close()
    return solution


def test_reset_needs_a_person_to_confirm(home, capsys):
    solution = _fake_progress(home)
    code = run("reset")  # pytest has no terminal and no --yes, so nobody confirmed
    assert code != 0, "erasing without confirmation must fail"
    assert solution.exists(), "nothing may be erased when nobody confirmed"
    assert "needs a person to confirm" in capsys.readouterr().err, "the message should say why nothing happened"


def test_reset_backs_up_then_erases_progress_but_keeps_the_course(home):
    import zipfile

    solution = _fake_progress(home)
    assert run("reset", "--yes") == 0, "reset --yes should succeed"

    assert not solution.exists(), "your solutions should be erased"
    conn = db.connect()
    assert db.get_meta(conn, "marker") is None, "the tracker should start empty"
    conn.close()
    assert (home / "playground" / "notes.py").exists(), "playground is kept without --all"
    assert (home / "content").is_dir() and (home / "syllabus.yaml").exists(), "the course must never be erased"

    backups = list((home / "backups").glob("learn-backup-*.zip"))
    assert len(backups) == 1, "a backup zip should be saved before erasing"
    with zipfile.ZipFile(backups[0]) as zf:
        assert "my-work/core/core.01/p001/solution.py" in zf.namelist(), "the backup should hold the solutions"
        assert "data/progress.db" in zf.namelist(), "the backup should hold the tracker"


def test_reset_all_also_erases_own_files(home):
    _fake_progress(home)
    run("reset", "--yes", "--all", "--no-backup")
    assert not (home / "playground" / "notes.py").exists(), "--all erases the playground too"
    assert (home / "playground" / "README.md").exists(), "init puts the folder's README back"
    assert not (home / "backups").exists(), "--no-backup must not create a backup"


def test_menu_offers_start_over():
    entry = next(m for m in cli.MENU if m[2] == ["reset"])
    assert entry[0] == "11", "the menu should list 'Start over' as item 11"


def test_every_syllabus_module_finds_its_chapter_folder():
    """A folder renamed by hand ('files-and-io') or cut short must still be found by its id."""
    missing = [m.id for m in load().modules() if not m.chapter_path.exists()]
    assert missing == [], f"modules whose chapter.md cannot be found from the syllabus: {missing}"


def test_unfilled_template_files_are_found(tmp_path):
    from learn import templates

    files = templates.problem_files("x.01.p001", "T", "drill", "code")
    for name, text in files.items():
        (tmp_path / name).write_text(text, encoding="utf-8")
    read = lambda n: (tmp_path / n).read_text(encoding="utf-8") if (tmp_path / n).exists() else ""
    left = templates.unfilled_files("x.01.p001", "T", "drill", "code", ["TODO"], read)
    assert {"problem.md", "hints.md", "solution.md", "mistakes.md", "starter.py", "reference.py", "test_solution.py"} <= set(left)
    assert any(x.startswith("problem.toml") for x in left)
    (tmp_path / "problem.md").write_text("# T\n\nReal text.\n", encoding="utf-8")
    assert "problem.md" not in templates.unfilled_files("x.01.p001", "T", "drill", "code", ["lists"], read)
