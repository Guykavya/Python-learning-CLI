## Hint 1

Keep four running values (text, input tokens, output tokens, stop reason) and update them per event type. Two event types end the loop: one with a result, one with an exception. What does it mean if the `for` loop finishes on its own?

## Hint 2

```text
for event, data in events: message_start -> n_in; delta -> text += ...; message_delta -> stop, n_out
    error -> raise StreamInterrupted(message, text);  message_stop -> return {...}
after the loop: raise StreamInterrupted("stream ended before message_stop", text)
```
