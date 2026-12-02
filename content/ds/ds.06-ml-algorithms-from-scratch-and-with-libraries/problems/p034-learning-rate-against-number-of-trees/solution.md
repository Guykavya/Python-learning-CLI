## Walk-through

- `lr = 1.0`: the first stage closes the whole gap; `F` stays 8.
- `lr = 0.5`: gaps 4, 2, 1, so `F` = 4.0, 6.0, 7.0.
- `lr = 0.1`: gaps 7.2, 6.48, 5.832, so `F` = 0.8, 1.52, 2.168.
- The gap after `n` stages is `8 (1 − lr)ⁿ`: `8 / 1024 = 0.0078` after 10 stages at 0.5.

## The lesson

The learning rate and the number of trees trade against each other: a rate of 0.1 needs about five times as many trees as 0.5 to close the
same gap. On real data the residuals contain **noise**, and a big rate fits it in a few greedy steps. Many small steps, each re-estimated from
fresh residuals, average out the noise; the chapter's measurement (section 8.3) found the best test error at rate 0.1 with 131 trees
(0.159) against 0.305 at rate 1.0. The number of trees is then chosen by early stopping.
