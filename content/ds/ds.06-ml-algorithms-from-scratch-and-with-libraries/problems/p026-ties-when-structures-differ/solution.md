## Walk-through

Both features see the labels `0 0 1 0 1 1` in their own sorted order, so their gain curves are identical: 0.1, **0.25**, 0.056, **0.25**,
0.1 for the five cuts. The strict `>` keeps the first maximum, threshold 2.5, for both. The gains tie, and the tie rule (`g0 >= g1`) keeps
feature 0. The two splits send different rows left: rows 0 and 1 for feature 0, rows 0 and 3 for feature 1. The class counts on each side are
the same, and Gini only looks at counts.

## The lesson

scikit-learn visits the features in a **random** order (from `random_state`) and keeps the first best split it finds, so with a different
`random_state` it can choose feature 1 here. Neither answer is wrong: both are equally good by the greedy rule. Below a tie the two trees
continue on different rows and can grow differently, which is why trees are matched **structurally** (identical until a proven tie, chapter
section 6.5) and not "to the last split". Ties are common: Gini values come from small integer counts, and correlated features (radius,
perimeter, area) make different cuts with the same counts likely.
