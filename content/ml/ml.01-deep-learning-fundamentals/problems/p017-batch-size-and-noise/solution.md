## Walk-through

A strong answer builds one chain: mini-batch gradient = average of `B` samples → unbiased, with noise `∝ 1/√B` → small batches make
many cheap noisy steps (more progress per epoch, the table's first column) → the noise helps escape bad regions and regularises →
the learning rate must be matched to the noise and to the number of steps (larger `B`, larger rate) → a hardware and noise
compromise gives the usual 32–256.

The rising full-batch loss in the table is a useful warning: these runs used different rates, chosen by hand, so the table compares
"batch size plus a rate" settings, not batch size alone. A fair comparison tunes the rate for each batch size.
