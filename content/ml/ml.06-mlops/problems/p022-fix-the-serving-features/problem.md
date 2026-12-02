# Fix: the serving features

Chapter sections 6.1 to 6.3. A colleague wanted the service to be "faster" and **re-implemented the preprocessing by hand** inside the
API instead of calling the saved pipeline. Since then conversions are down, nothing crashes, and every score looks plausible. The
team's parity test (the chapter's `assert_parity`: send golden rows through the service, compare with the offline pipeline) now fails:

```text
AssertionError: serving differs from training: max |diff| = 9.89e-01 (check units, category order, missing-value handling)
```

`solution.py` holds the colleague's service (`create_app(model, meta)`, same routes as problem 19). The routes are fine. The bug is in
the helper `_score`: it contains **two** classic mistakes (read it to find them: one about the units of `monthly_spend`, one about the
order of the one-hot columns).

**Fix it** so that the service scores exactly like the offline pipeline. Change only what is needed; keep the names, the routes and
the answers' shape. The tests check that:

- `assert_parity(client, golden_frame, offline_scores, atol=1e-5)` passes on 300 golden rows through `/predict/batch`;
- `/predict` gives the same scores as the pipeline for single customers;
- the service works with a model object that **only** offers `predict_proba` (no `named_steps`): the fix is to **reuse the training
  pipeline**, not to repair a second copy of it;
- the parity test is still useful: a units bug **upstream** (spend multiplied by 1.5 before it reaches the service) makes
  `assert_parity` fail.

## Example

```python
frame = pd.DataFrame([c.model_dump() for c in customers])[COLUMNS]
model.predict_proba(frame)[:, 1]          # preprocessing and model in one fitted object
```
