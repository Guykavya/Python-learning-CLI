## Model answer

**1.** The "time per call" column is a **latency**: how long one call (and so every request in that batch) takes. The "requests per
second" column is a **throughput**: how much work the machine finishes per unit of time. Throughput = batch size / time per call (for
batch 64: 64 / 8 ms = 8,000 per second). A user feels latency; the bill and the number of servers depend on throughput.

**2.** With batch 64 every request in the batch takes **8 ms** to compute, against 0.6 ms for batch 1: about 13 times slower per
request, even though the machine does more total work per second. Worse, a request must first **wait for the batch to fill**. At light
traffic (a few requests per second) filling 64 slots takes seconds, so the first request in the batch waits that long plus the 8 ms. One
at a time is much better for a lightly loaded service. Batching helps only when requests are already queueing.

**3. Checklist.**
- State which number your user feels (per-request latency, ideally the p95) and which one your budget needs (throughput, cost per
  1,000 requests), and optimise the right one for the question you were asked.
- Decide by the **traffic level**: at light load serve immediately; at heavy load, take what is waiting (with a small `max_wait` if the latency
  budget allows) because a queue grows without limit if the server cannot keep up.
- Measure the **p95 or p99**, not only the mean or the median, and measure on the real hardware: the tail is what users complain about.

**Checklist: your answer should mention**
- [ ] ★ latency is the time of one request (a time); throughput is requests per second (a rate)
- [ ] the user feels latency; the bill and the number of servers depend on throughput
- [ ] ★ batching raises throughput but also each request's latency, plus the wait while the batch fills
- [ ] at light traffic batching only adds waiting; at heavy traffic it keeps the queue from growing
- [ ] report percentiles (p95 or p99), measured on the target hardware

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
