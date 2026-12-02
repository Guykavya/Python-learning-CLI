# Tracking signal

Chapter sections 11.3 and 11.4. In production a forecast must be watched like a patient. The **tracking signal** is the cumulative forecast error divided by the mean absolute error so far (with `error = actual − forecast`). It stays near 0 for an unbiased forecast and drifts away,
beyond about **±4**, when the forecast is persistently too high or too low.

The chapter computed it for the one-day-ahead Holt-Winters forecast, every fourth origin:

| date | tracking signal |
|---|---|
| 2023-09-28 | +1.00 |
| 2023-11-23 | −0.98 |
| 2024-01-18 | −1.84 |
| 2024-03-14 | −1.28 |
| 2024-05-09 | −1.54 |
| 2024-07-04 | −4.99 |
| 2024-08-29 | −2.93 |
| 2024-10-24 | −5.08 |

(The series' growth slowed down after day 1,100, in the last months of the data; the model uses a damped trend fitted before that.)

Write an explanation (about 150-250 words) in `answer.md`:

1. what the signal measures and why dividing by the mean absolute error makes the ±4 limit meaningful for any series;
2. what a **large negative** value means with this sign convention, and what the table says about the Holt-Winters forecast from July 2024;
3. what a sensible **response** is (the retraining policies of section 11.4: on a schedule, on a trigger, with a sliding window) and what the window experiment of the chapter says about Holt-Winters;
4. why a single value beyond ±4 should be checked before acting (is a one-off event enough?).

## After you answer

Compare with the model answer and tick the checklist.
