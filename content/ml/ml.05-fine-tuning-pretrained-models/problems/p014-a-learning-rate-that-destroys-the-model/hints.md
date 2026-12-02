## Hint 1

What is the cross-entropy of a prediction of 0.5 for the true class? What accuracy does "always positive" get on balanced data?

## Hint 2

AdamW normalises each gradient by its running size, so each parameter moves by roughly `lr` per step. How big is `3e-3` compared
with a typical BERT weight (about 0.02)? How many steps are in 3 epochs of 1,000 reviews in batches of 32?

## Hint 3

Structure: (1) constant predictor, `ln 2`; (2) step size vs. weight size, pretrained features overwritten, can't be rebuilt from
1,000 reviews; (3) slow but healthy vs. flat at `ln 2`; (4) warm-up: small steps while the head is random; LoRA: frozen base, B = 0.
