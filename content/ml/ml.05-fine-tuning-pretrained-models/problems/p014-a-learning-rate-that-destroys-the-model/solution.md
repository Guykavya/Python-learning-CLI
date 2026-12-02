## Walk-through

Two different failure modes sit at the ends of the table. Too large: the model loses what pretraining gave it and collapses to a
constant (loss `ln 2`, accuracy = majority share). Too small: training is correct but too slow. The loss curve separates them. The
recipe's warm-up and small rate exist because the starting point is valuable; LoRA can use a large rate because its starting point is
frozen.
