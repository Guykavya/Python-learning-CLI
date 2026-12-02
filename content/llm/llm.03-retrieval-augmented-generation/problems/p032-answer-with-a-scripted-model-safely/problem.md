# Answer with a scripted model, safely

Chapter section 7.1. Put the pieces together: build the prompt, call the model, **parse and validate** its JSON reply against the sources, give it **one** chance to repair, and if it is still invalid, **refuse**. Never return an unchecked answer. `starter.py` gives `REFUSAL`, `SYSTEM_PROMPT`, `Answer`, `build_prompt`, `parse_llm_answer` (raises `ValueError` when there is no valid JSON object) and `validate_answer`. Write:

`answer_with_llm(llm, question, sources, max_tries=2)` returning an `Answer`:

- `llm(system, messages) -> str` is any function that calls a model (the tests use **scripted** functions: no real model);
- start with `system, messages = build_prompt(question, sources)`; for each of at most `max_tries` attempts: `reply = llm(system, messages)`; parse it and validate it (a `ValueError` from parsing counts as the problem list `[str(error)]`);
- no problems: if the data says `answerable` is `False`, return `Answer(REFUSAL, [], False)`; else return `Answer(data["answer"], list(data["citations"]), True, list(data.get("quotes", [])))`;
- problems: extend the conversation with `{"role": "assistant", "content": reply}` and `{"role": "user", "content": "That reply was rejected: " + "; ".join(problems) + ". Reply again with one corrected JSON object."}` and try again;
- after the last attempt: `Answer(REFUSAL, [], False, [], 0.0, problems)` (the last problems, for the logs).
