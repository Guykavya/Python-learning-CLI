## Approach

Each check catches a typical failure: a citation to nothing, a "quote" the model paraphrased or invented, a number that is not in the evidence, an answer padded with unsupported claims. They are deterministic and cheap, and their messages are precise enough to send back to the model for a repair (p032).

## Code

```python
import re
from dataclasses import dataclass, field

STOPWORDS = frozenset("a an the and or but if of to in on at by for with from as is are was were be been it its this that these those "
                      "i you we they he she my your our their me do does did can could will would should may might have has had not no "
                      "what which who whom when where why how any there here".split())


def stem(word: str) -> str:
    """A very light stemmer: refunds -> refund, washing -> wash, returned -> return."""
    for suffix in ("ing", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)]
    return word


def tokenize(text: str, keep_stopwords: bool = False) -> list[str]:
    """Lowercase words and numbers (keeping decimals like 2.9 and minus signs on numbers), stemmed, stopwords removed."""
    words = re.findall(r"-?\d+(?:\.\d+)?|[a-z]+", text.lower())
    return [stem(w) for w in words if keep_stopwords or w not in STOPWORDS]


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def _numbers(text: str) -> set[str]:
    return set(re.findall(r"-?\d+(?:\.\d+)?", text))


def validate_answer(data: dict, sources: list[dict], min_support: float = 0.6) -> list[str]:
    """Return a list of problems (empty means the answer is acceptable). Checks the things a model gets wrong."""
    if not isinstance(data.get("answerable"), bool):
        return ["'answerable' must be true or false"]
    if not data["answerable"]:
        return []
    by_n = {s["n"]: s for s in sources}
    problems: list[str] = []
    cites = data.get("citations")
    if not cites or not all(isinstance(c, int) for c in cites):
        return ["an answer needs a non-empty list of integer citations"]
    unknown = [c for c in cites if c not in by_n]
    if unknown:
        return [f"citation {unknown} does not match any source (valid: {sorted(by_n)})"]
    cited_text = " ".join(by_n[c]["text"] for c in cites)
    for quote in data.get("quotes", []):
        if _norm(quote) not in _norm(cited_text):
            problems.append(f"the quote {quote[:50]!r} does not appear in the cited sources")
    answer = data.get("answer", "")
    missing_numbers = _numbers(answer) - _numbers(cited_text)
    if missing_numbers:
        problems.append(f"the answer contains numbers not found in the cited sources: {sorted(missing_numbers)}")
    answer_words = set(tokenize(answer))
    if answer_words:
        support = len(answer_words & set(tokenize(cited_text))) / len(answer_words)
        if support < min_support:
            problems.append(f"only {support:.0%} of the answer's words appear in the cited sources (need {min_support:.0%})")
    return problems
```

## Cost

`O(length of the answer and the cited sources)`.

## Another way

The chapter's gallery of scripted replies shows each check firing. None of them proves the answer is **right**: an answer can quote the right source and still misread it, and an answer can faithfully quote a malicious sentence (problem p033). Human review and evaluation sets (llm.04) measure correctness.
