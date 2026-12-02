## Hint 1

In the loop, which number do you append to `one_step`: the level before or after using `y[t]`? What is the very first one?

## Hint 2

```text
level = level0
for v in y:
    one_step.append(level)                    # the forecast made before seeing v
    level = alpha * v + (1 - alpha) * level
return array(one_step), level
```
