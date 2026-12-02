## Hint 1

Which things can change the answers of a service that nobody on your team touched? Make a list: your code, your prompt, your index... and what else is in the chain between your request and the text that comes back? Then ask: which of your *current* alerts would notice a change in **quality**?

## Hint 2

Structure the answer as cause, blind spot, defence, diagnosis. The blind spot is that errors, latency and cost measure the plumbing. The defences are three habits from section 6: pin and record the version, run the golden set on a schedule, and keep a one-step way back. For the diagnosis, think about what a per-version breakdown and last night's golden-set result tell you.

## Hint 3

```text
1. silent change: same id, different behaviour behind it (provider side), you were not told
2. green dashboard: 200s, faster, cheaper; quality signals (citation rate, refusals, golden-set correctness) are red
3. before: pin + record version on every request; golden set nightly; metrics by version label; rollback to the old version
4. Tuesday: rule out your own deploys, diff last night's golden set, check per-version metrics, roll back, report
```
