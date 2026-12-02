- **`map` without `batched=True`**: `encode` receives one row (a dictionary with a string, not a list of strings), is called once per
  row, and the toy tokeniser splits the characters of a single text.
- **Returning a list instead of a dictionary** from the mapped function: `map` needs the new column's name.
- **`select(range(n))` without shuffling**: on a sorted file, one class only.
- **Expecting `shuffle` to work in place**: it returns a new dataset.
- **Importing torch** "to make tensors": not needed, and with `datasets` it does not fit in memory here.
