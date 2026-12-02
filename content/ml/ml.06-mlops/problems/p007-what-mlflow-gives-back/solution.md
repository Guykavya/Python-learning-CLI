## Walk-through

| line | why |
|---|---|
| `second log_param: MlflowException` | parameters are immutable: logging `lr` again with a different value is an error, raised as `MlflowException`; the `except` prints its type and the run goes on |
| `[('epochs', '3'), ('lr', '0.1'), ('use_bias', 'True')]` | every parameter comes back as a **string**, `True` became `'True'`; `sorted` orders the pairs by key |
| `{'loss': 0.2}` | `data.metrics` holds the **latest** step (`1 / 5 = 0.2`), not the first or the lowest |
| `dev` | the tag set inside the run |
| `[(0, 1.0), (1, 0.5), (2, 0.333), (3, 0.25), (4, 0.2)]` | the history keeps all five steps; `1/3` rounded to three digits |
| `str False True 6 0.3` | `type(p["epochs"]).__name__` is `str`; `'True' == True` is `False`, `'True' == "True"` is `True`; `int('3') * 2 = 6`; `float('0.1') * 3 = 0.30000000000000004`, rounded to 2 digits: `0.3` |
| `RUNNING FINISHED` | `run` is the snapshot taken when the run started; `get_run` reads the store again and sees `FINISHED` |

## The lesson

A parameter that went in as `True` comes back as `'True'`, which is a truthy string: `if params["use_bias"]:` is also true for
`'False'`. Convert every parameter back to its type before you reuse it (problem 8 does it with `ast.literal_eval`). Read the
run again after changes: an object you hold is a snapshot.
