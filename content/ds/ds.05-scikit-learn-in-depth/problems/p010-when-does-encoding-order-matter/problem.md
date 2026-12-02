# When does encoding order matter?

The module's chapter on transformers (section 3) and on engineered features (section 7). Your colleague wants to turn the used-car column `model` (36 values such as `HYU-2`, `BMW-4`) into numbers and proposes: *"Let us use `OrdinalEncoder`, it is one column and it is fast."* A second colleague answers: *"Then use `TargetEncoder`, it has the information of the price in it."*

Write an explanation (about 200-300 words) in `answer.md`. Cover:

1. what `OrdinalEncoder` actually does to an **unordered** column, and why a **tree** model can live with it but a **linear** model is misled;
2. what `OneHotEncoder` costs and gives instead;
3. what `TargetEncoder` is, and why it must be **cross-fitted** (what goes wrong if each row's encoding uses its own price);
4. the chapter's surprising measurement: replacing the 36 one-hot columns by a target encoding made the error **worse** (0.390 to 0.673 lakh). Give two reasons;
5. a rule of thumb for choosing between the three.

## After you answer

Compare with the model answer and tick the checklist.
