## Model answer

**Bagging** (random forests) attacks **variance**. It grows **deep** trees, which have low bias but change a lot with the training rows, and
averages many of them trained on bootstrap samples with random feature subsets. The noise of individual trees cancels; the bias stays what a
deep tree has, which is low. The forest numbers show it: single trees scattered between 0.860 and 0.947 (mean 0.911), and their average beat
almost every one of them (0.942).

**Boosting** attacks **bias**. It adds **shallow** trees (depth 3) one after another, each fitted to what the ensemble still gets wrong, so the
model becomes more flexible step by step. Because each stage fits the residuals, including noise, boosting **can overfit**: at learning rate 1.0
the test MSE was best after 13 trees (0.305) and rose to 0.404 after 400. Smaller rates take more trees but reach better minima (0.159 at 0.1
with 131 trees); at 0.03 even 400 trees were not enough.

Practical rules: for a forest, more trees never hurt accuracy in expectation, they only cost time, so use as many as you can afford (and read
the free out-of-bag score). For boosting, use a small learning rate (0.05 to 0.1) and let **early stopping** on a validation split choose the
number of trees.

**Checklist: your answer should mention**
- [ ] ★ bagging lowers variance by averaging deep (low-bias, high-variance) trees
- [ ] ★ boosting lowers bias by adding shallow trees fitted to residuals
- [ ] the forest beat almost every single tree (0.942 against a mean of 0.911)
- [ ] boosting overfits with too many trees at a high rate (0.305 rising to 0.404)
- [ ] smaller learning rate needs more trees and reaches a better minimum
- [ ] forest: more trees only cost time; boosting: early stopping picks the number of trees

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
