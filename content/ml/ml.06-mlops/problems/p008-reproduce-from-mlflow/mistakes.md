- **Using the strings as they are**: `test_size="0.25"` makes `train_test_split` fail, and `use_bias="False"` is a truthy string.
- **Converting by key name** (`float(v) if k == "C"`): a new parameter is not converted and the code breaks later.
- **Catching only `ValueError`** around `literal_eval`: `"week 3"` raises `SyntaxError` and crashes the reproduction.
- **`eval(v)`** instead of `ast.literal_eval`: it executes whatever is in the string. A tracking server is shared data.
- **Comparing the retrained model with itself** (`new_model` against `new_model`): `same_predictions` is always `True`. Load the saved
  artifact.
- **Checking the hash after training**: wasted time and a misleading result on changed data.
