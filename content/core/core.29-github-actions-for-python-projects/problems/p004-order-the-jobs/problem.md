# Order the jobs

In a workflow, `needs` makes a job wait for other jobs (chapter section 4.3). Write

```python
job_levels(jobs)
```

`jobs` is a dict `{job name: list of the names it needs}` (the list may be empty; a tuple is fine too). The function
returns a **list of levels**; each level is a **sorted list** of job names. A level holds the jobs that can start together, once all
earlier levels are done:

- level 1: the jobs that need nothing;
- every other job is in the level **after** the last level of any job it needs (so a job waits for all its needs).

Errors, both `ValueError`:

- A job needs a name that is **not a job** in the dict: the message must contain the name of the job **and** the
  unknown name it needs.
- The jobs contain a **cycle** (`a` needs `b` and `b` needs `a`; a job that needs itself is a cycle too): the message
  must contain the name of **every job that could not be placed** (the jobs of the cycle, and the jobs that wait for
  them), and must **not** contain the names of jobs that were placed in a level.

An empty dict gives an empty list `[]`. Do not change the argument.

**Example**

```python
jobs = {"lint": [], "test": ["lint"], "build": ["lint", "test"], "announce": ["build"], "docs": []}
job_levels(jobs)
# [['docs', 'lint'], ['test'], ['build'], ['announce']]

job_levels({"alpha": ["beta"], "beta": ["alpha"], "gamma": []})
# ValueError: cycle between jobs: alpha, beta        (gamma was placed, so it is not named)
```
