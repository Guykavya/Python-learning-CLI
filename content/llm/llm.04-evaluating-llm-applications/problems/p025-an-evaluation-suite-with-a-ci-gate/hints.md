## Hint 1

Everything heavy is given. `main` is argument parsing, three function calls and printing: build the system with the factory, `run_eval`, then either save (baseline) or `gate` (check). Which subcommand prints which line? What must an accepted failure do to the exit status?

## Hint 2

```text
subparsers baseline / check;  run = run_eval(factory(json.loads(args.config)), load_jsonl(args.dataset), docs, label)
baseline: save_run, print "label: n cases, dataset hash | ok ..., ...", return 0
check: try gate(load_run(baseline), run) except ValueError -> FAIL + BLOCKED, 1;  failures whose first word is accepted -> "ACCEPTED: ..."; others "FAIL: ..."
```
