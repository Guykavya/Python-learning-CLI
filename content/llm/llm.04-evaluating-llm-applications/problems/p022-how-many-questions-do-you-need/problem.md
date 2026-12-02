# How many questions do you need?

Chapter section 6.3. To detect a real mean improvement of `smallest_effect` per question with 95% confidence and 80% power, you need about `((1.96 + 0.84) · sd / smallest_effect)²` questions, where `sd` is the standard deviation of the per-question **differences** between the two systems. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
import math


def sample_size_paired(sd_of_differences, smallest_effect, z_alpha=1.96, z_power=0.84):
    return math.ceil(((z_alpha + z_power) * sd_of_differences / smallest_effect) ** 2)


settings = [(0.45, 0.10), (0.45, 0.05), (0.30, 0.10)]
sizes = []
for sd, effect in settings:
    n = sample_size_paired(sd, effect)
    sizes.append(n)
    print(f"sd {sd:.2f} effect {effect:.2f} -> {n} questions")
print(f"halving the effect needs {sizes[1] / sizes[0]:.2f}x the questions")
print(f"a less noisy comparison (sd 0.30) needs {sizes[2]} instead of {sizes[0]}")
```

## Example

For `sd = 0.5` and `effect = 0.25`: `(2.8 · 0.5 / 0.25)² = 5.6² = 31.36`, rounded **up** to 32 questions.

## After you answer

Why does halving the effect you want to detect need about **four times** the questions? What does that mean for the plan "we will see if the new prompt is a little better" on a 44-question set?
