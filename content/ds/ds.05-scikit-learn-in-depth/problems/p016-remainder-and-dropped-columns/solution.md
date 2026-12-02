## Walk-through

The scaled `c` comes first, then the two one-hot columns of `a` (`x`, `y`): names `sc__c, oh__a_x, oh__a_y`, shape `(4, 3)`. Columns `b` and `d` are not in any transformer, so the default `remainder="drop"` removes them without a message. With `remainder="passthrough"` they are appended unchanged: 5 columns. The first row is `c = 10` scaled to `(10 - 25) / 11.18 = -1.34164...`, `a = "x"` so `1, 0`, then `b = 1.0` and `d = 0` unchanged (they become floats because the output is one float array).

## The lesson

A forgotten column disappears quietly. Check the output width and `get_feature_names_out()` once, and use `remainder="passthrough"` or an explicit list when you want to be sure nothing is lost.
