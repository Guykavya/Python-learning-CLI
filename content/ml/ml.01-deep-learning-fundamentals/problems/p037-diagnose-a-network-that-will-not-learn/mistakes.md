- **Training the caller's network.** After `diagnose` the network has silently changed. Symptom: "diagnose trained the caller's network".
- **Including the biases in the update ratio.** Biases start at 0, so `norm(b)` is 0 and the ratio explodes for every network.
  Symptom: the healthy network fails `update_ratio_ok`.
- **Testing overfit on the whole data set.** It mixes check 4 with check 5: the question "can it memorise a few examples?" needs a
  few examples.
- **Trusting the overfit check alone.** Shuffled labels pass it on some seeds; only held-out data reveal the data bug.
- **`nan < 0.1` is False, but `not (nan >= 0.1)` is True**: write the condition the way the statement does.
- **Forgetting the baseline.** 55% accuracy sounds like learning; with 56% of the rows in one class it is not.
