## Hint 1

Three bugs, three one-line fixes, one in each place where the arithmetic is wrong: the unit conversion, the split between fresh and cached tokens, and the latency formula. Which test fails first? Its message names the symptom.

## Hint 2

Unit: `/ 1e6`. Cached: the fresh part is `in_tok - cached_tok`. Latency: add `speed.ttft_s`.
