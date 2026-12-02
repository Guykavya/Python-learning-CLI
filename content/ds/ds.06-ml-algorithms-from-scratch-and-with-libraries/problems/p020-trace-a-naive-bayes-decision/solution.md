## Walk-through

- spam: `ln 0.4 + ln(4/9) + ln(1/3) + ln(2/9) = −0.9163 − 0.8109 − 1.0986 − 1.5041 = −4.330`.
- ham: `ln 0.6 + ln(2/7) + ln(1/7) + ln(4/7) = −0.5108 − 1.2528 − 1.9459 − 0.5596 = −4.269`.
- The larger (less negative) score wins: **ham**, narrowly.
- `P(spam) = 1 / (1 + e^0.061) = 1 / 2.063 = 0.485`.

## The lesson

Two "spammy" words were not enough: ham's larger prior (3 of 5 documents) and the strong evidence of "now" (3 of ham's 4 words) outweigh
them. Every piece of evidence is a term in a **sum of logs**, so you can read off which word pushed the decision how far. Without
smoothing ham would contain `ln 0 = −∞` for "money" and could never win, however many ham words the message had: one unseen word vetoes a
class. That is why `α` exists.
