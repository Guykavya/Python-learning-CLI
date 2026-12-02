## Walk-through

1. Raw: not diverged, cond 257,300 > 100 and 5,000 ≥ 1,000, so **slow valley**.
2. Standardised: cond 1.061 is not above 100; it is ≤ 10, so **round bowl**.
3. Min-max, `lr=0.5`: cond 163.1 > 100 and 1,759 ≥ 1,000, so **slow valley**. Min-max scaling puts every column in [0, 1] but does not
   centre them, so the ones column and the data columns are still strongly correlated; the valley stays stretched.
4. Min-max, `lr=0.9`: diverged, the first rule wins: **step too big**.
5. `5000 // 119 = 42`. The raw run stopped at the cap without converging, so the true ratio is larger: "at least".

## The lesson

A stretched valley (large condition number) forces a step small enough for the steepest direction, which is then far too small for the
flattest one. Standardising (centre **and** scale) makes the bowl round, and then one step size suits every direction. A bigger step on a
stretched valley does not help: it overshoots along the steep direction and the loss explodes.
