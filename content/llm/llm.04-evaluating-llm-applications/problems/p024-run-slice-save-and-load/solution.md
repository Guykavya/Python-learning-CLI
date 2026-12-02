## Approach

Keep everything a later comparison needs **in the run**: per-case rows (so a comparison can be paired by id), the configuration, and the dataset fingerprint (so it can refuse to compare different datasets). `None` marks "not applicable", which is different from a score of 0 and must not be averaged in.

## Code

See `reference.py` of this problem (about 150 lines including the given code).

## Cost

One `answer` call per case plus the scoring.

## Another way

The chapter's runner adds `compare_runs` and `gate` on top of exactly these functions. Save every run with its label; a folder of JSON runs is a complete, diffable history of your system's quality.
