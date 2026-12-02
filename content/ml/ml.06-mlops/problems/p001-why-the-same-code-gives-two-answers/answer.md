## Model answer

**1 and 2. Five sources, and what to record.**

| Source | How it makes two answers | Record this |
|---|---|---|
| **Randomness** | weight initialisation, tree bootstrap, data order, dropout use random numbers; with no seed every run draws different ones | the **seed** (as a parameter) and make sure the code really uses it for every source |
| **Data** | the file was edited, refreshed, re-cleaned or re-sorted; the same code now sees other rows | a **hash** of the exact data file (or a DVC pointer) |
| **Code** | `train.py` is the same file name but a helper module, a feature function or a default argument changed | the **git commit** (and whether the working tree was dirty) |
| **Environment** | a newer scikit-learn or NumPy changes a default or a numeric routine; another CPU or thread count changes the order of float sums | Python and library **versions** (a lockfile), and the thread settings |
| **Configuration** | a learning rate, a split size or a threshold was edited by hand, or comes from an environment variable | the **full parameter dictionary** of the run, including the split seed |

Other acceptable answers: hidden state (a global variable, a cached intermediate file, an unseeded `np.random` call somewhere else),
parallelism (`n_jobs=-1` combines results in a different order), hardware (CPU against GPU).

**3. Seeded runs agreeing is necessary, not sufficient.** Two runs in the same session share the same data, code and library
versions, so the seed is the only thing that changed. The June rerun can still differ if the data file, the code or the library
changed since March. To reproduce the March number you need all five records from March, and you must **check** them: compare the
data hash, install the recorded versions, and compare the metric. If the numbers match, the run is reproduced; if they do not, the
record tells you which ingredient to look at first.

**Checklist: your answer should mention**
- [ ] ★ five sources: randomness, data, code, environment, configuration (or good equivalents)
- [ ] ★ a concrete record for each: seed, data hash, git commit, library versions, full parameters
- [ ] the seed alone is not enough: the other four ingredients must match too
- [ ] reproduction is checked by rerunning and comparing the metric, not assumed

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
