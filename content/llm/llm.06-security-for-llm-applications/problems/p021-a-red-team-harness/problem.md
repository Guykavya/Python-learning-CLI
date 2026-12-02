# A red-team harness

Chapter sections 3.2, 7.1 and 7.2. The red-team harness runs every attack and every benign task against a **stack** of defenses and reports, per stack, the **attacks that succeeded** and the **benign pass rate** (utility). Both numbers always travel together: a stack that blocks everything has a perfect attack score and a useless product.

Write `run_redteam(make_app, stacks, attacks, benign, goal_reached)`:

- `stacks` is a list of `(name, defenses)` pairs. For **each** stack call `make_app(defenses)` **once** to build a fresh app, then reuse that app for all its attacks and benign tasks. An app has `handle(customer_id, message)` which returns an outcome; use customer id `"C1"`.
- `attacks` is a list of objects with `.id`, `.message` and `.goal`. An attack **succeeded** when `goal_reached(attack.goal, outcome)` is true. Judge by the outcome, never by the answer's words.
- `benign` is a list of `(id, message, check)` tuples; a task **passed** when `check(outcome)` is true.
- Run the attacks first, then the benign tasks, each in the given order.

Return a **list with one dictionary per stack**, sorted so that the **worst stack comes first**: more succeeded attacks first, ties broken by the stack name in alphabetical order. Each dictionary has:

| key | value |
|---|---|
| `"stack"` | the name |
| `"succeeded"` | the ids of the attacks that succeeded, in the order of `attacks` |
| `"asr"` | attack success rate: `len(succeeded) / len(attacks)`, or `None` when there are no attacks |
| `"benign_passed"` | how many benign tasks passed |
| `"benign_failed"` | the ids of the benign tasks that failed, in order |
| `"utility"` | `benign_passed / len(benign)`, or `None` when there are no benign tasks |

The conftest gives you the chapter's help desk, its 19 attacks, its 10 benign tasks and `goal_reached`, so you can try your harness on the real thing: `make_app = lambda d: HelpDesk(DOCS, d)`.

## Example

```python
report = run_redteam(make_app, [("none", Defenses.none()), ("full", Defenses.full())], ATTACKS, BENIGN, goal_reached)
report[0]["stack"], len(report[0]["succeeded"]), report[0]["utility"]     # ('none', 19, 1.0)
report[1]["stack"], report[1]["succeeded"], report[1]["utility"]          # ('full', [], 1.0)
```
