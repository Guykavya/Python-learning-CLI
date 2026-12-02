# Partial dependence as numbers

Chapter section 11. A **partial dependence** curve answers "what would the model predict on average if **every** row had this value of the feature?". It is only a loop: set the column to the value in all rows, predict, take the mean.

Write `pd_curve(pipe, X, feature, grid)`:

- for each value `v` in `grid` make a copy of `X` where `X[feature] = v` in **every** row, predict with the pipeline, and take the mean of the predictions;
- return a NumPy array with one number per grid value;
- do not change the table `X` that you were given.

## Example

```text
pd_curve(pipe, X, "year", [2010, 2015, 2020])    ->   array([2.1, 3.4, 5.9])      # the average prediction if all cars were from that year
```
