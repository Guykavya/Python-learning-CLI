# Randomized search with a seed

Chapter section 9. A colleague tunes a boosting model with five hyperparameters (learning rate, depth, number of iterations, minimum leaf size, L2 penalty). They write a grid of **2 values for each**, which is 32 candidates, say it is too slow, and cut it to 20 candidates by dropping combinations by hand. A second colleague suggests `RandomizedSearchCV(n_iter=20)`.

Write an explanation (about 150-250 words) in `answer.md`. Cover:

1. how many **different values of each parameter** a 20-point grid over five parameters can try (at most about two) and how many a random search with 20 draws tries;
2. why that matters when only one or two of the five parameters really change the score;
3. what a random search draws from (lists or distributions) and why a **log-uniform** distribution suits a learning rate;
4. why the `random_state` must be fixed, and what it does **not** fix (the variance of the cross-validation score);
5. one situation where a plain grid is still the right choice.

## After you answer

Compare with the model answer and tick the checklist.
