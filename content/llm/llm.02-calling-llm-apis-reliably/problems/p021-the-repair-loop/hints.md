## Hint 1

A `for attempt in range(1, max_repairs + 2)` loop. Each pass: call, add tokens, then one of three things: cut off (fail now), valid (return), invalid (record, then either give up or extend the messages). Where do grounding problems enter the same path as parse and schema errors?

## Hint 2

```text
reply = client.complete(messages, system=SYSTEM_PROMPT, max_tokens=..., temperature=0.0);  n_in += ...; n_out += ...
if reply.stop_reason == "max_tokens": raise ExtractionFailed([...cut off...], attempt, n_in, n_out)
try: invoice = validate_invoice(parse_json_lenient(text)); if check_grounded(...): raise ParseError("; ".join(...)); return ExtractionResult(...)
except ParseError as p: repairs.append(str(p)); if attempt > max_repairs: raise ExtractionFailed(...); messages += [assistant text, user complaint]
```
