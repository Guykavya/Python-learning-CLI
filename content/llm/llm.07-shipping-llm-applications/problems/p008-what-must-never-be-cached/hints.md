## Hint 1

For each kind of answer in the list, ask the same two questions: *who else could receive this answer from the cache?* and *what was true about the situation in which it was produced (which model, which documents, was anything broken)?* Which of those facts does a key made of the question alone remember?

## Hint 2

Group your answer by **where the fix lives**. Some problems are fixed in the **key** (scope, model, prompt version, index version). One is fixed in the **decision to store** (do not store a fallback answer or an answer that is really an error). One is a misunderstanding of what the **TTL** is for. Give one concrete example for each, from the chapter's table of hazards in section 3.4.

## Hint 3

```text
paragraph 1: the cache repeats what it was given -> key + store decision carry correctness
paragraph 2: personal answers: scope in the key (user:ana vs public)
paragraph 3: fallback / error answers: poisoned cache outlives the outage; do not store them
paragraph 4: versions in the key (model, prompt, index version): old entries unreachable, regression visible
paragraph 5: TTL = safety net for facts that age, not a fix for a wrong key
```
