## Hint 1

The loop body has three outcomes: valid answer, valid refusal, problems. Parsing can raise; validation returns a list. How do you treat both kinds of failure the same way?

## Hint 2

```text
for _ in range(max_tries): reply = llm(system, messages)
    try: data = parse_llm_answer(reply); problems = validate_answer(data, sources)  except ValueError as e: problems = [str(e)]
    if not problems: return refusal if not data["answerable"] else Answer(...)
    messages = messages + [assistant: reply, user: "That reply was rejected: ..."]
return Answer(REFUSAL, [], False, [], 0.0, problems)
```
