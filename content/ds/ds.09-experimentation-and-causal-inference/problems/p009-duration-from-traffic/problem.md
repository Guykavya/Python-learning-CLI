# Duration from traffic

Chapter section 4.4. A sample size becomes a duration: `days = total users needed / eligible users per day`, rounded **up** to whole days, and then to **whole weeks** (behaviour differs between weekdays and weekends), with a minimum of one week. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
import math

def duration_days(n_per_arm, arms, daily_users, eligible_share):
    total = n_per_arm * arms
    per_day = daily_users * eligible_share
    days = math.ceil(total / per_day)
    weeks = math.ceil(days / 7)
    return max(7, 7 * weeks)

scenarios = [
    ("small lift, all traffic", 57_760, 2, 40_000, 1.0),
    ("small lift, 10% eligible", 57_760, 2, 40_000, 0.1),
    ("three arms", 14_748, 3, 5_000, 0.5),
    ("tiny lift", 1_419_070, 2, 100_000, 0.8),
]
for name, n, arms, daily, share in scenarios:
    print(f"{name}: {duration_days(n, arms, daily, share)} days")
```

## Example

`duration_days(1000, 2, 500, 1.0)`: total 2,000, per day 500, `ceil(4.0) = 4` days, 1 week: **7 days**.

## After you answer

Scenario 1 needs less than 3 days of traffic and still runs 7 days. Why is stopping on day 3 wrong even though the sample size is reached?
