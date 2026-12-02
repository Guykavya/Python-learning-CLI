## Walk-through

- `show(pieces, 3)`: pieces 0, 1, 2 are shown (`'The '`, `'invoice '`, `'total '`); index 3 raises; partial text `'The invoice total '`; something reached the user, so no silent retry.
- `show(pieces, 0)`: index 0 raises before anything is shown; partial `''`; a retry is safe.
- `show(pieces, 9)`: all five pieces are shown and the stream completes: `'The invoice total is 42.'`.

## The lesson

Before the first piece, a broken stream is just a failed call: retry it like any other. After the first piece, keep what was shown and let the application decide: show it with a "response interrupted" marker and offer a retry button, or (for background work where nobody saw the text) discard it and run the whole request again.
