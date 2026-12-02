## Model answer

The loss is an average over all examples, so its gradient is an average of per-example gradients. A mini-batch gradient averages only
`B` randomly chosen ones: it is an **unbiased but noisy estimate** of the full gradient. Its standard deviation falls like `1/√B`:
four times the batch halves the noise, but costs four times the work.

**Per epoch**, a batch of 1 makes 1,797 updates on the digits data, a batch of 32 makes 57, and the full batch makes one. Each small step
points roughly downhill, so many cheap noisy steps beat one exact step: that is why batch 1 reached 0.3246 after one epoch while the
full batch was still at 0.6642. (In the table the full-batch loss even rose by epoch 15, which says its rate of 1.0 did not suit that
run: a single fixed rate rarely suits every batch size.)

The noise is not only a cost. It shakes the parameters out of **flat stretches, saddle points and sharp, narrow minima**, and it works as
a mild **regulariser**: noisy training tends to settle in wide minima that generalise better.

The **learning rate moves with the batch size**. A larger batch gives a less noisy gradient, so a larger step is safe, and it makes
fewer steps per epoch, so a larger step is needed to cover the same distance. A common rule of thumb is to scale the rate in
proportion to `B` for SGD (the "linear scaling rule", usually with a warm-up), and more gently (about `√B`) for Adam. A small batch
needs a smaller rate, as in the table (0.05 for `B = 1`).

Batches of 32–256 are the usual compromise: a batch of 1 cannot use vectorised matrix code or a GPU, so it is slow per example, and its
noise is so large that the rate must be tiny; a huge batch makes few updates and loses the helpful noise.

**Checklist: your answer should mention**
- [ ] ★ a mini-batch gradient is a noisy estimate of the full gradient; noise shrinks like `1/√B`
- [ ] small batches make many more updates per epoch (1,797 against 1 here)
- [ ] the noise helps escape flat regions / sharp minima and acts as a regulariser
- [ ] ★ a larger batch allows (and needs) a larger learning rate; the rate scales with `B` (roughly linearly for SGD, with warm-up)
- [ ] batches of 32–256: a batch of 1 cannot use vectorised or GPU code and needs a tiny rate

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
