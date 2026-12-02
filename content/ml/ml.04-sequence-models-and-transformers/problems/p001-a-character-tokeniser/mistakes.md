- **Not sorting** (`list(set(text))`): set order changes between Python runs (hash randomisation), so the ids change from run to run.
  The test that checks `tok.itos` fails.
- **Forgetting the special symbols**, or putting them at the end: every id is then off by two and `encode("hold")` gives the wrong list.
- **`self.stoi[c]` without a default**: an unseen character raises `KeyError` even when `strict=False`.
- **Decoding `<pad>` and `<unk>` as text**: `decode([5, 1, 0, 7])` gives `'h<unk><pad>o'` instead of `'ho'`.
- **Raising a `ValueError`** in strict mode: the test asks for `KeyError` (a failed dictionary lookup).
