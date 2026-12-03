## Approach

Treat CI as "the same commands, on a clean machine". First make every command pass on your own machine, then lint the
workflow file, then push. When a run fails, read it from the outside in: run, job, first red step, last lines of the log,
then reproduce the failure locally with the same command. Breaking one step on purpose, once, is the cheapest way to learn
what a red run looks like before a real one surprises you.

## Code

The finished workflow is in `answer.md`. The commands are listed in the statement and in hint 2.

## Complexity

Not applicable.

## Another way

Put the Ruff checks and the tests in **separate jobs** so that one red job does not hide the other, at the price of one more
runner start (and one more rounded-up minute, section 7.3). Add a `concurrency` group so that a new push cancels the older
run of the same branch. The chapter's sections 4 and 5 show both.
