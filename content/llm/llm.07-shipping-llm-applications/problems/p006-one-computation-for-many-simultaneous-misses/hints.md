## Hint 1

When the second thread asks for a key that the first thread is already computing, what must it have a way to find? And how can it sleep until the first thread is finished, without checking in a busy loop? (`threading.Event` has a method for exactly that.)

## Hint 2

Keep a dictionary `inflight: key -> flight`, where a flight holds an `Event` plus the `value` and `error` of the computation. Under the lock decide your role: already stored, someone else is the leader (you wait), or you are the leader (you create the flight). Outside the lock, the leader calls `compute()` in a `try/except`, remembers the value or the exception, stores only a success, removes the flight, and finally sets the event. Followers `wait()` and then look at the flight.

## Hint 3

```text
with lock:
    if key in data: return data[key]
    flight = inflight.get(key); leader = flight is None
    if leader: flight = inflight[key] = Flight()          # Flight: Event done, value, error
if leader:
    try: flight.value = compute()          # NO lock here
    except BaseException as exc: flight.error = exc
    with lock:
        if no error: data[key] = flight.value
        del inflight[key]                  # also after a failure, so the next request retries
    flight.done.set()
else:
    flight.done.wait()
if flight.error: raise flight.error
return flight.value
```
