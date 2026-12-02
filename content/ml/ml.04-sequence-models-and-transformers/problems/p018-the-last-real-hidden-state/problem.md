# The last real hidden state

Chapter section 5.4. In a right-padded batch, `h_n` of a plain RNN call is the state after the **last step of the padded tensor**, so for
a short sequence it has been updated by meaningless pad steps. For classification you want the state after each sequence's **last real
token**, position `lengths[b] - 1`.

Write `last_states(outputs, lengths)` in `solution.py`:

- `outputs` is `(B, T, H)` (the first result of a `batch_first=True` RNN, GRU or LSTM), `lengths` the true lengths `(B,)` (a tensor or a
  list of ints, each between 1 and `T`).
- Return `(B, H)`: row `b` is `outputs[b, lengths[b] - 1]`. Use **one indexing expression** (no Python loop over the batch).

The test compares your result with the final state that `pack_padded_sequence` gives, and with each sequence run on its own.

Use only torch (no scikit-learn, SciPy or pandas: with torch loaded they do not fit in the runner's memory cap).

## Example

```python
outputs = torch.arange(24.0).reshape(2, 3, 4)        # (B, T, H) = (2, 3, 4)
last_states(outputs, torch.tensor([3, 1]))
# tensor([[ 8.,  9., 10., 11.],      <- sequence 0, step 2
#         [12., 13., 14., 15.]])     <- sequence 1, step 0
```
