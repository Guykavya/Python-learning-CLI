# Trace a sliding window

Chapter section 3.2. The "window" strategy sends only the last `keep` messages of the history. Hand-trace the program (message numbers: the user's message of turn `t` is number `2t − 1`, the reply is number `2t`) and write **every line it prints**, in order, in `answer.txt`.

```python
FRAMING = 4
U, A = 10, 20                      # content tokens of one user message and of one reply
history = []
log = []
total = 0
for turn in range(1, 6):
    history.append(("user", 2 * turn - 1))
    sent = history[-3:]                                   # keep = 3
    ids = [n for _, n in sent]
    billed = sum((U if role == "user" else A) + FRAMING for role, _ in sent)
    total += billed
    log.append((turn, ids))
    print(f"turn {turn}: sent {ids}, billed input {billed}")
    history.append(("assistant", 2 * turn))
print("total billed:", total)
print("message 1 was sent in turns:", [t for t, ids in log if 1 in ids])
```

## Example

At turn 1 the history is `[("user", 1)]`, so `sent = [("user", 1)]`, `ids = [1]` and the billed input is `10 + 4 = 14`.

## After you answer

From which turn on is the user's first message no longer sent? What does that mean for a first instruction such as "always answer in French", and where should such an instruction live instead?
