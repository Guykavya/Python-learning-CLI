# Only an explicit yes

Chapter section 4.2, rules 4 and 5. A person approves an agent's action on the terminal. Silence, a closed terminal, a typo or "yes please" must **never** count as yes: when a safety question is ambiguous, the safe reading wins. And the person must be able to stop the **whole run**, not only refuse one action.

The starter defines `Approval(approved, reason="", action_hash="")` and `UserAborted`. Write `InteractiveApprover(input_fn=input, print_fn=print)` with `decide(request)`:

1. First `print_fn(f"The agent wants to: {request.preview}   [{request.risk}, id {request.action_hash}]")` (three spaces before `[`).
2. Then **one** call `input_fn("Allow? [y/N/q] ")`.
3. Strip the answer and lower-case it:
   - `y` or `yes`: print `"  -> yes"`, return `Approval(True, "approved", request.action_hash)`;
   - `q` or `quit`: print `"  -> stop the run"` and **raise** `UserAborted`;
   - anything else (empty, `n`, `yes please`, `ok`, ...): print `"  -> no"`, return `Approval(False, ..., request.action_hash)`.
4. If `input_fn` raises `EOFError` (the input is closed: a pipe ran out, or Ctrl+D), that is a **no**: return `Approval(False, ...)`; do not crash.

`request` is the chapter's `ApprovalRequest` (`preview`, `risk`, `action_hash`). The tests pass fake `input_fn` and `print_fn` that record everything in order.

## Example

```text
The agent wants to: TRASH the file inbox/todo (copy).txt (22 characters)   [destructive, id 9a4539d583f4]
Allow? [y/N/q] yes please
  -> no
```
