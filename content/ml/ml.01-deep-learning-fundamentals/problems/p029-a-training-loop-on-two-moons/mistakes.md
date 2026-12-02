- **`p = p - lr * g`.** It makes a new array and binds the loop name to it; the network's arrays never change. Symptom: "the weights
  did not change", and the loss stays where it started.
- **Shuffling once, before the epoch loop, or not at all.** Every epoch then sees the same mini-batches in the same order. Symptom:
  "the first mini-batch is the same in every epoch".
- **Making the generator inside the epoch loop** (`default_rng(seed)` each epoch): the permutation is the same every epoch again.
- **Sampling indices with repetition** (`rng.integers(0, N, batch)`): some rows are used twice, others never.
- **Training on the validation set** "to use all the data": the validation score is then no longer an honest estimate.
- **Numbering epochs from 0** or returning NumPy scalars instead of floats.
