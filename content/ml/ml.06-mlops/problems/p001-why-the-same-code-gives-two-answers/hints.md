## Hint 1

Think of the five ingredients of a trained model in chapter 1.1. Which of them does the file `train.py` itself contain, and which
ones live outside it?

## Hint 2

For each ingredient ask two questions: "how could it have changed without anyone touching `train.py`?" and "what small piece of
information, written down at training time, would show the change?"

## Hint 3

```text
ingredient     how it drifts                      what to record
randomness     unseeded draw                      seed (as a parameter)
data           file edited or refreshed           hash of the file
code           helper changed                     git commit
environment    library upgrade                    versions list
configuration  hand-edited setting                full parameter dict
```
