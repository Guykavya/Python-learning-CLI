## Approach

The three patterns answer three different questions. **Shadow**: "does it run and agree on real inputs?" **Canary**: "is it better in
effect, on a bounded slice?" **Rollback**: "something is wrong, undo it." Choose by what you still do not know and by what you can
afford to risk.

## Code

There is no code here; the code that matters is problem 16 (the sticky bucket) and the registry alias move of problem 13.

## Complexity

Shadow doubles the scoring cost for the shadow period; a canary costs nothing extra; a rollback must be one command.

## Another way

Some teams skip shadow for low-risk models and start with a 1% canary; others run **A/B tests** with a pre-registered analysis plan,
which is a canary designed as an experiment (see ds.09). Whatever you choose, write down before the release which signals trigger a
rollback.
