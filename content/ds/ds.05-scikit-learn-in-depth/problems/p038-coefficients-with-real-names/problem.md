# Coefficients with real names

Chapter section 11. A fitted linear model has one coefficient per **processed** column, and those columns have no names. Write `named_coefficients(pipe)` for a fitted pipeline whose last step is a linear model with a one-dimensional `coef_`. Return a `pandas.Series`:

- the index holds the names of the processed columns (`pipe[:-1].get_feature_names_out()`),
- the values are the coefficients,
- sorted by **absolute size**, largest first.

## Example

```text
named_coefficients(pipe).head(3)

cat__brand_BMW      14.20
num__year            1.90
cat__brand_Toyota    3.50      # (sorted by |value|: 14.2, 3.5, 1.9)
```
