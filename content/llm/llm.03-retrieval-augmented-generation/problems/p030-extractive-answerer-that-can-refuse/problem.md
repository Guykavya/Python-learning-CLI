# Extractive answerer that can refuse

Chapter sections 7.1 and 7.3. Without any language model, the chapter answers by **quoting** the sentence of the retrieved sources that covers the most of the question's content words, and **refuses** when even the best sentence covers less than `min_coverage`. Hand-trace the program (the chapter's `tokenize` drops stop words and strips `ing`, `ed`, `es`, `s` when 3 letters remain) and write **every line it prints**, in order, in `answer.txt`.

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


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9$-])", text.strip())
    return [p.strip() for p in parts if p.strip()]

REFUSAL = "I could not find that in the library."


@dataclass
class Answer:
    text: str
    citations: list[int] = field(default_factory=list)
    answerable: bool = True
    quotes: list[str] = field(default_factory=list)
    score: float = 0.0
    problems: list[str] = field(default_factory=list)       # why an LLM answer was rejected, if it was


def extractive_answer(question: str, sources: list[dict], min_coverage: float = 0.5) -> Answer:
    """An answer without a language model: the best-matching sentence from the sources, quoted exactly.
    The sentence must cover at least `min_coverage` of the question's content words, otherwise we refuse."""
    q = set(tokenize(question))
    best: tuple[float, int, str] | None = None
    for s in sources:
        for sentence in split_sentences(s["text"]):
            if not q:
                continue
            coverage = len(q & set(tokenize(sentence))) / len(q)
            if best is None or coverage > best[0]:
                best = (coverage, s["n"], sentence)
    if best is None or best[0] < min_coverage:
        return Answer(REFUSAL, [], False, [], best[0] if best else 0.0)
    return Answer(best[2], [best[1]], True, [best[2]], best[0])


sources = [
    {"n": 1, "title": "Refunds", "page": 2, "text": "Refunds are paid within 7 business days. Refunds are never paid in cash."},
    {"n": 2, "title": "Returns", "page": 3, "text": "Return shipping is free for defective items. Other returns cost 6.95 dollars."},
    {"n": 3, "title": "Aurora 3 Tent", "page": 1, "text": "The Aurora 3 tent weighs 2.9 kg."},
]
for q in ["How long do refunds take?", "Is return shipping free for defective items?", "How much does the Aurora 3 weigh?",
          "What does the Summit 4 weigh?", "Does the Aurora 3 come in red?"]:
    a = extractive_answer(q, sources, min_coverage=0.5)
    print(q)
    print(f"  answerable={a.answerable} cite={a.citations} coverage={a.score:.2f} {a.text!r}")
```

## Example

For "How long do refunds take?" the question's terms are `long`, `refund`, `take`. The first sentence of source 1 contains only `refund`: coverage 1/3.
