# Latency is not throughput

Chapter section 2.4. A team serves an image classifier on one CPU. They measured the model with different batch sizes:

| batch size | time per call | requests per second |
|---:|---:|---:|
| 1 | 0.6 ms | 1,670 |
| 8 | 1.6 ms | 5,000 |
| 64 | 8.0 ms | 8,000 |

The product manager says: "Batch 64 gives us almost five times the speed. Switch to it."

Answer in `answer.md`:

1. Which of the two columns is a **latency** and which is a **throughput**? Say in one sentence what each one measures.
2. If every request waits until 64 requests have arrived and are processed together, what does one user feel? Compare with batch 1 when
   traffic is light (a few requests per second).
3. Give **three** points you would put in a checklist before choosing a batch size for a service (think of: who feels which number,
   light and heavy traffic, the percentile to report).

## Example

A good start for part 1: "Latency is the time one request takes from the moment it is sent until its answer arrives. Throughput is how
many requests the system finishes per second, so ..."

## After you answer

Compare with the model answer and tick the checklist.
