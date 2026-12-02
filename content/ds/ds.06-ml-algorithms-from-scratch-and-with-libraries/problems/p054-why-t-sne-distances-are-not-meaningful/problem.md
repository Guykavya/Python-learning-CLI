# Why t-SNE distances are not meaningful

Chapter section 12 (the outcome of the module). Use the chapter's experiment with **known geometry**: three clusters in 10 dimensions;
A tight (spread 0.5) and B loose (spread 3) are 5 apart; C is 50 away. The measured summaries:

| embedding | ratio (A−B)/(A−C) | size B / size A |
|---|---|---|
| original 10-D | 0.10 | 6.07 |
| PCA 2-D | 0.10 | 7.20 |
| t-SNE perplexity 5 | 0.67 | 1.23 |
| t-SNE perplexity 30 | 0.26 | 1.56 |
| t-SNE perplexity 100 | 0.06 | 2.69 |

and neighbourhood scores: trustworthiness (10 neighbours) PCA 0.839, t-SNE 0.911; rank correlation of all pairwise distances PCA 0.974, t-SNE 0.780.

Write an explanation (about 300-400 words) in `answer.md` that a colleague could use before presenting a t-SNE plot. Cover:

1. how t-SNE works in three steps, and for **each** step which kind of distance information it destroys (per-point bandwidth from the
   perplexity; heavy-tailed similarities in 2-D; an objective that only punishes separating true neighbours; non-convex, random start);
2. what the table shows about **cluster sizes** and **gaps between clusters**, and why "one perplexity landed near the truth" does not help;
3. what t-SNE **does** preserve, with the neighbourhood numbers;
4. that **UMAP** has the same limits (what plays the role of perplexity) even though it often keeps more global structure;
5. the rules for reading such a plot (what you may read, what not, several seeds and perplexities, never cluster or model on the coordinates).

## After you answer

Compare with the model answer and tick the checklist. This problem is the module's `explain` assessment.
