# Explain why peeking breaks a test

Chapter section 8 (the outcome of the module). A product manager says: **"We looked at day 9 and it was significant, so we shipped it to everyone."** The test was planned for 21 days with one analysis at the end.

The chapter's evidence (A/A simulations, no real effect anywhere):

| looks at the data (stop at the first \|z\| > 1.96) | false-positive rate |
|---|---|
| 1 (as planned) | 5.2% |
| 2 | 8.5% |
| 5 | 13.9% |
| 10 | 19.2% |
| 20 | 24.8% |

And five **designs** with 5 equally spaced looks (false-positive rate with no effect / power with a real effect / mean share of the planned sample used when the effect is real):

| design | false positives | power | sample used |
|---|---|---|---|
| fixed horizon, one look at the end | 4.9% | 0.803 | 100% |
| peeking at 1.96 | 14.2% | 0.851 | 57.6% |
| Pocock (constant 2.414) | 4.9% | 0.712 | 70.6% |
| O'Brien-Fleming (4.57, 3.23, 2.64, 2.28, 2.04) | 4.9% | 0.791 | 80.0% |
| always-valid mSPRT (monitor after every observation) | 2.8% | 56% at the fixed-horizon sample, 99% by 3.6 times that | median 1,262 pairs |

Write a reply (about 300-400 words) in `answer.md` that you could give to the manager:

1. why a fixed-horizon p-value is not valid after repeated looks (what a p-value promises, and what repeated looks do to it);
2. how large the damage is, using the numbers above;
3. why stopping on a "win" also **over-estimates** the effect;
4. **two honest ways to monitor** (and what each costs), and what looking **is** allowed for;
5. what the team should do now about the shipped change.

This problem is the module's `explain` assessment.

## After you answer

Compare with the model answer and tick the checklist.
