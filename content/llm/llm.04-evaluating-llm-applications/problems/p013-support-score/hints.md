## Hint 1

Three outcomes in order: nothing to check (1.0), an invented number (0.0), otherwise a share. Which words are "content words", and which "numbers"?

## Hint 2

```text
src = set(words(" ".join(sources)));  content = [w for w in words(answer) if w not in STOP]
if not content: 1.0;  if any number in content not in src: 0.0;  return sum(w in src for w in content) / len(content)
```
