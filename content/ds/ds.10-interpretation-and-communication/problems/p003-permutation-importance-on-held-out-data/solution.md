## What a good answer says

See the model answer in `answer.md` (open it after you have written yours). The core of it: built-in importance is a **training-data bookkeeping of splits** that favours many-valued columns; permutation importance is a **held-out measurement of accuracy lost**.

## Another way

Show the rank of `branch_code` under both methods as a table: 9th of 12 versus last, with the standard deviation next to the permutation numbers so the committee sees that 0.0008 is indistinguishable from 0. The chapter's question table (4.5) lists the neighbouring methods: grouped permutation (correlated features), drop-column (is the information needed at all?), SHAP (how much did each feature push this prediction?).
