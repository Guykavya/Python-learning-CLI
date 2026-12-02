## What a good answer does

It derives the numbers from the **situation** (a waiting human, a batch window, a side effect), not from a default. It distinguishes the model call (safe to retry) from the action it triggers (not safe without idempotency), and it always ends with a bounded, deliberate failure path.

## Another way

Write the three policies as `RetryPolicy` objects next to the code that uses them, with a comment on why; a reviewer can then challenge the numbers in a pull request.
