# Add a total column

Chapter section 3. In Polars you build a new column with an **expression**: a recipe such as `pl.col("price") * pl.col("qty")`. The recipe runs only inside a verb like `with_columns`, and the verb returns a **new** DataFrame.

Write `add_total(df)`. It receives a DataFrame with the columns `price` and `qty` (and maybe others) and returns a DataFrame that has **all the original columns, in the same order, plus a last column named `total`** equal to `price * qty` on each row. A row where `price` or `qty` is null gets a null `total`. The input frame must not be changed.

## Example

```python
import polars as pl

df = pl.DataFrame({"item": ["a", "b"], "price": [2.5, 4.0], "qty": [2, 3]})
add_total(df).to_dict(as_series=False)
# {'item': ['a', 'b'], 'price': [2.5, 4.0], 'qty': [2, 3], 'total': [5.0, 12.0]}
```
