# Bagging versus boosting

Chapter sections 7 and 8. Use the chapter's two measurements:

- **Forest (section 7.4):** single deep trees averaged 0.911 test accuracy (range 0.860 to 0.947); the forest of 60 trees reached 0.942.
- **Boosting (section 8.3):** with depth-3 trees, the best test MSE was 0.305 at learning rate 1.0 (13 trees), 0.185 at 0.3 (42 trees), 0.159 at
  0.1 (131 trees), 0.168 at 0.03 (400 trees, still improving); after 400 trees the rate-1.0 model had risen to 0.404.

Write an explanation (about 150-250 words) in `answer.md`:

1. which error each method attacks (**variance** or **bias**), and with which kind of tree (deep or shallow) and why;
2. what the forest numbers show;
3. what the boosting numbers show about learning rate, number of trees and overfitting;
4. one practical rule for each method (more trees? early stopping?).

## After you answer

Compare with the model answer and tick the checklist.
