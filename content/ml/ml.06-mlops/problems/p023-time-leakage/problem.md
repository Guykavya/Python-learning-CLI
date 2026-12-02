# Time leakage

Chapter section 6.4. A support team's churn model uses the feature `tickets_total`: the number of support tickets of a customer in the
event log. Each training row is a customer with a **prediction date** `t0` and an outcome (churned within 30 days after `t0`).
The feature is computed with `SELECT COUNT(*) FROM tickets WHERE customer_id = ...`, over the **whole** log. Customers who are about
to leave often call support to cancel.

Measured in the chapter on 4,000 synthetic customers (a logistic regression on one feature, test AUC):

| feature | offline AUC | AUC when served with what exists at `t0` |
|---|---|---|
| `tickets_total_naive` (whole log) | 0.882 | 0.516 |
| `tickets_before_t0` (only before `t0`) | 0.516 | 0.516 |

Answer in `answer.md`:

1. Why is the offline AUC of the naive feature so high, and what exactly does the model "see" in training that it will never see in
   production?
2. Why did **nothing crash** and no unit test fail? What would a review of the score distribution or of the feature importances
   have hinted at?
3. Give two ways to **catch** this problem before launch (one about how you split the data, one about how you compute features).
4. Write the one-sentence **test** you apply to every feature of a model.

## Example

A good first sentence for part 1: "The feature includes the tickets that customers open **because** they are cancelling, which happen
after `t0`, so it contains the answer ..."

## After you answer

Compare with the model answer and tick the checklist.
