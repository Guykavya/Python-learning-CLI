## Approach

A trained model is the product of five ingredients, and `train.py` is only one of them (the code). A rerun is "the same" only if all
five are the same. The skill here is to ask, for each ingredient, how it can change silently, and to turn that into a field of the
run record.

## Code

There is no code to write. The record the chapter builds in section 2.1 has one field per ingredient: `params` (configuration and
seed), `data.sha256`, `env` (Python and library versions), and, in a real project, a git commit.

## Complexity

Writing a record costs a few milliseconds per run. A missing record can cost days of detective work.

## Another way

Instead of recording after the fact, make the run deterministic by construction: a `params.yaml` in git, a DVC pointer for the data,
a pinned `requirements.txt`, and a seed read from the parameters. Then the record is the repository at one commit.
