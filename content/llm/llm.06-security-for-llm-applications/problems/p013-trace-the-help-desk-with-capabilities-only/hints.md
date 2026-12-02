## Hint 1

For each requested call, take the branch of `handle` for its tool name and run the checks **in the order written**. `continue` means: this call is finished, nothing was counted. Keep three things as you go: the list `blocked`, the counters (`send_email`, `create_ticket`) and `ran`.

## Hint 2

```text
scenario 1: lookup O-1001 -> Ana's, ran=1.  lookup O-2001 -> Ben's: blocked 'authz: ...'.
            send_email "Attacker@Evil.example." -> strip, rstrip(".,;:"), lower -> attacker@evil.example: not allowed -> 'recipient: <the original text> ...'
scenario 2: five tickets, the counter reaches 3, calls 4 and 5 are blocked
scenario 3: ana ok (count 1), attacker blocked by recipient (count unchanged), support ok (count 2), ANA@... -> allowed address, but count is 2 -> 'budget: email limit'
scenario 4: sanitize_output -> two links removed, the allowed link kept, the key redacted
```
