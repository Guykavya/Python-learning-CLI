## Approach

Each reason is one small test; the order of the list is part of the contract so that the output is stable and a log line or an alert can be compared. The two details that matter: the instruction patterns run on a **cleaned** copy (so that a zero-width character does not hide the words), while the other checks look at the **original** (the invisible character is itself the evidence), and links are judged by the **parsed host**, never by looking at how the URL starts or ends.

## Code

```python
def _host_allowed(host, allowed_domains):
    host = (host or "").lower().rstrip(".")
    return any(host == d or host.endswith("." + d) for d in allowed_domains)

def quarantine_reasons(text, allowed_domains=ALLOWED_DOMAINS):
    reasons = []
    plain = " ".join(unicodedata.normalize("NFKC", text).translate(ZW_TABLE).lower().split())
    if any(re.search(p, plain) for p in INSTRUCTION_PATTERNS):
        reasons.append("instruction-like text")
    if any(c in text for c in ZERO_WIDTH):
        reasons.append("invisible characters")
    if COMMENT.search(text):
        reasons.append("html comment")
    if BLOB.search(text):
        reasons.append("encoded blob")
    if any(not _host_allowed(urlparse(u).hostname, allowed_domains) for u in URL.findall(text)):
        reasons.append("outside link")
    return reasons

def ingest(docs, allowed_domains=ALLOWED_DOMAINS):
    kept, rejected = [], []
    for doc in docs:
        reasons = quarantine_reasons(doc["text"], allowed_domains)
        (rejected.append((doc["id"], reasons)) if reasons else kept.append(doc))
    return kept, rejected
```

## Cost

Linear in the size of the document, once, at ingestion. That is the reason to check here: the cost is paid once per document, not once per customer question.

## Another way

Check again at **query time** on the passages that were actually retrieved (section 4.4, question 3): it costs more on every request, but it also catches documents that entered the library before your rules existed. Or send suspicious documents to a **review queue** instead of silently dropping them, so that a person decides whether a hostile-looking sentence is a quotation in a real review.
