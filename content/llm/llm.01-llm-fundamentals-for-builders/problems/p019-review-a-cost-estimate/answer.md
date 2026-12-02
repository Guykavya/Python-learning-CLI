## Model answer

**The five problems**

1. **The history is re-sent but costed once.** The API is stateless: turn `k` carries `k` customer messages and `k − 1` replies, not just the new 100 tokens. Fix: cost every turn with the whole history (the input of a conversation grows with the square of the number of turns).
2. **No retries or failures.** Calls fail, cut off or must be repeated, and each retry is billed. Fix: add a retry overhead (here 5%) and measure the real rate.
3. **Average instead of peak.** Conversations arrive in bursts; "one worker is enough" is true of the average, not of the busiest minute. Fix: choose a peak factor from real traffic, multiply the rate, then use Little's law (calls in flight = peak rate × latency) and compare with the provider's rate limit.
4. **Prices written as facts.** "They will not change" is a bet, and prices differ by model and change often. Fix: keep prices in a config file marked with its date and source, and re-run the estimate when they change.
5. **Output length guessed from the input.** Replies are not "as long as the question", and output tokens cost five times more than input tokens, so this is the most sensitive number. Fix: measure the reply length on real examples and use a range (low, expected, high).

**The money redone.** Input over the 10 turns: 100 × (1 + 2 + … + 10) = 5,500 customer-message tokens plus 300 × (0 + 1 + … + 9) = 13,500 reply tokens = **19,000** input tokens. Output: 10 × 300 = **3,000**. One conversation: (19,000 × 3 + 3,000 × 15) / 1,000,000 = **$0.102**. With 5% retries $0.1071. For 30,000 conversations a month: **$3,213**, about **6 times** the teammate's $540 and far over the $600 budget. (Framing tokens per message, ignored here, would add a little more.)

**Checklist: your answer should mention**
- [ ] ★ the **history** is re-sent every turn (input grows quadratically), and the estimate costs it once
- [ ] **retries and failures** are missing
- [ ] **average versus peak**: capacity must be sized for the peak (Little's law)
- [ ] prices must be **dated, sourced inputs**, not hard-coded facts
- [ ] **output** tokens were guessed from the input; measure them (output costs more)
- [ ] ★ a recalculation with the full history: about 19,000 input tokens per conversation, about $0.10 and roughly $3,000 a month

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
