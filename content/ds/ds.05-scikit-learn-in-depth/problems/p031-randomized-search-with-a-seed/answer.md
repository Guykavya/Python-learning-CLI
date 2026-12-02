## Model answer

A grid is a product: with five parameters and a budget of about 20 fits you can afford `20^(1/5)`, about **1.8 values per parameter**, so two at most. Every candidate repeats the same two values of the important parameter again and again, and the other combinations only differ in parameters that hardly matter. A random search with 20 draws tries **20 distinct values of every parameter**, because each draw picks all five independently.

If only one or two parameters matter (usually the learning rate and the depth or the number of iterations), the grid explores those at 2 values each; the random search explores them at 20, so it is much more likely to land near the good region. The unimportant parameters cost nothing extra.

A random search draws from **distributions** (or lists): `scipy.stats.uniform`, `randint`, `loguniform`. A learning rate that matters on a *ratio* scale (0.01 is as far from 0.1 as 0.1 is from 1) should be drawn **log-uniform**; a uniform draw between 0 and 1 would put almost all values above 0.1.

Set `random_state` so that the same code draws the same candidates and the result can be reproduced and compared (also the folds if the splitter shuffles). It does **not** remove the noise of the scores: two different seeds can pick different "best" candidates whose cross-validated scores differ by less than the fold-to-fold spread, so do not over-read the winner.

A grid is the right tool when there are one or two parameters with a few natural values (for example `alpha` and `scale` in problem 30), or when you want a full table to look at.

**Checklist: your answer should mention**
- [ ] ★ a 20-point grid tries about 2 values per parameter; 20 random draws try 20 each
- [ ] ★ this matters because only one or two parameters really change the score
- [ ] distributions, and log-uniform for scale-like parameters (learning rate)
- [ ] `random_state` for reproducibility
- [ ] it does not remove the noise of the cross-validated score
- [ ] a case where the grid is better (few parameters, a table to read)

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
