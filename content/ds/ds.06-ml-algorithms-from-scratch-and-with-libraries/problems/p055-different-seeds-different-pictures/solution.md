## Walk-through

1. "C is separate" is a neighbourhood claim and holds in every run: supported.
2. and 3. are a size claim and a distance claim: the rule refuses them regardless of the numbers.
4. The ratios range from 0.24 to 0.67; the truth is 0.1.
5. Three runs (the three seeds at perplexity 30) agree within 0.05 of 0.25; the perplexity-5 run does not.

## The lesson

Agreement across seeds at one perplexity shows that the optimiser is stable **for that setting**, not that the setting is faithful: all three
seeds agree on 0.25 while the truth is 0.10. Changing the perplexity moves the "answer" from 0.06 to 0.67. Sizes and gaps are products of the
method's settings, so the only robust claims are about neighbourhoods and separation that survive several seeds **and** perplexities.
