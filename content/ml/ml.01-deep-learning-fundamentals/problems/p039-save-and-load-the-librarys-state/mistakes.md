- **Saving only the parameters.** The batch-norm running statistics are lost and the loaded model predicts differently. Symptom:
  "after loading, the outputs must be identical".
- **`layer.W = saved`** (rebinding) instead of `layer.W[...] = saved`. The model works, but an optimiser created before the load
  still updates the old arrays. Symptom: "load_state replaced the array object".
- **Copying while checking.** A failed load leaves a half-loaded network. Symptom: "layers 0 and 1 had already been overwritten".
- **Ignoring extra keys in the file**: a file from a bigger network loads "successfully" into a smaller one.
- **Leaving the file open** (`data = np.load(path)` without closing): on Windows the file then cannot be deleted or overwritten.
