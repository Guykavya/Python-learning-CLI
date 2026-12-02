# Percentiles, not averages

Chapter section 4.2.

A teammate builds the first dashboard for the Kestrel service and shows you one big number: **"average response time: 0.59 s. Healthy!"** You look at the data behind it: 100 requests, of which 90 took 0.1 s and 10 took 5.0 s. The same teammate then suggests, to save work, to compute the p95 of each hour and show the **average of the 24 hourly p95s** as "the day's p95".

Write `answer.md` (about 200 to 250 words) that explains:

1. what the mean of 0.59 s hides in this data, using the numbers (what do the p50 and the p95 say, and what do 10 % of users experience?);
2. who "the p99 user" is, and why that user matters for the business even though they are rare;
3. why **averaging percentiles** across hours (or across servers) is wrong, with a small example of your own;
4. which numbers the alert rules should watch instead, and what the rules should require before they fire.

Use the words *tail latency* and *percentile* in your answer.

## Example

A sentence in the expected style: *"An average describes a request nobody had: here 0.59 s, when users waited either 0.1 s or 5 s."*
