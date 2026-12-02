## Walk-through

Rule A is a **stable** one-step rule: whatever the error in the last value, it is halved at every step (gaps 1, 0.5, 0.25, 0.125). Rule B has a slope above 1: its fixed point is 40, but a start at 42 moves **away**
from it, and the gap grows by 20% per step (2.4, 2.88, 3.456, 4.147), exactly `2 · 1.2^k`.

## The lesson

A recursive forecast feeds its own mistakes back in. Whether they shrink or grow depends on the slope of the one-step rule; a model trained for one step cannot be trusted to have a slope below 1 where it matters. The **direct**
strategy trains each horizon on real observations of the series, so there is no feeding back. On the chapter's simple series the two strategies were within a few percent of each other, so the advice is: try both and compare them **by horizon**.
