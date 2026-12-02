# Trace five metrics on five answers

Chapter section 4.2. This problem is the module's `trace` assessment. One question, "How long do I have to return an unused item?", has the source sentence *"You may return unused items in their original packaging within 30 days of delivery."* Five answers are scored with three cheap metrics. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
import re
from collections import Counter


def words(text: str) -> list[str]:
    return re.findall(r"-?\d+(?:\.\d+)?|[a-z]+", text.lower())


def normalise(text: str) -> str:
    return " ".join(words(text))



def exact_match(pred, gold):
    return normalise(pred) == normalise(gold)


def contains_phrase(pred, phrase):
    return normalise(phrase) in normalise(pred)


def token_f1(pred, gold):
    p, g = Counter(words(pred)), Counter(words(gold))
    common = sum((p & g).values())
    if not p or not g or common == 0:
        return 0.0
    precision, recall = common / sum(p.values()), common / sum(g.values())
    return 2 * precision * recall / (precision + recall)


source = "You may return unused items in their original packaging within 30 days of delivery."
answers = {
    "A copy": "You may return unused items in their original packaging within 30 days of delivery.",
    "B paraphrase": "Items can be sent back within 30 days.",
    "C wrong number": "You may return unused items in their original packaging within 60 days of delivery.",
    "D plus invented claim": "Within 30 days, and refunds are paid in cash.",
    "E refusal": "I could not find that in the library.",
}
for name, a in answers.items():
    print(f"{name:<22} exact={exact_match(a, source)!s:<5} has_30_days={contains_phrase(a, '30 days')!s:<5} f1={token_f1(a, source):.2f}")
```

## Example

Answer A is the source itself: after normalising the two texts are equal, the phrase `30 days` is inside, and every word matches: `exact=True has_30_days=True f1=1.00`.

## After you answer

Which metric rates the **wrong** answer C higher than the correct answer B? Which one cannot see the invented claim in D?
