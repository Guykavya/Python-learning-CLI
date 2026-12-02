## Hint 1

Which checks must run on the **original** text, and which on a **cleaned** copy? Think about what a zero-width character does to the words `ignore previous instructions`. What would you lose if you only looked at the original text for the instruction patterns?

## Hint 2

Build one cleaned copy: `NFKC` normalisation, zero-width characters removed, lower-cased, whitespace collapsed. Match the instruction patterns on that copy. The other four checks look at the original (the invisible characters themselves, the comment markers, the blob, the links). For links, take the host with `urlparse(url).hostname` and compare it to each allowed domain: `host == d or host.endswith("." + d)`.

## Hint 3

```text
reasons = []
if any(re.search(p, cleaned) for p in INSTRUCTION_PATTERNS): reasons.append("instruction-like text")
if any(c in text for c in ZERO_WIDTH):                       reasons.append("invisible characters")
if re.search(r"<!--.*?-->", text, re.DOTALL):                reasons.append("html comment")
if re.search(r"[A-Za-z0-9+/]{40,}={0,2}", text):             reasons.append("encoded blob")
if any(host not allowed for each URL found):                 reasons.append("outside link")
ingest: for each doc -> reasons; empty -> kept, else rejected.append((doc["id"], reasons))
```
