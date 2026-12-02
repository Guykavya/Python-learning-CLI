## Hint 1

`tainted` is about the **label**, not the words: which of the four sources can a stranger write? `args_from_user` asks a different question: for each value, is there a **user** item that contains it? Which items must you ignore completely?

## Hint 2

"Whole token" means the characters just before and just after the value are not word characters or `-`. A regular expression with look-behind and look-ahead says exactly that: `(?<![\w-])` and `(?![\w-])`. Remember `re.escape(value)`, because ids and addresses contain `.` and `+`.

## Hint 3

```text
tainted(items)            = any(item.source in ("document", "tool") for item in items)
appears(value, text)      = value.strip() != "" and re.search(
                                r"(?<![\w-])" + re.escape(value.strip()) + r"(?![\w-])", text, re.IGNORECASE)
args_from_user(args, items) = all(any(appears(v, i.text) for i in items if i.source == "user") for v in args.values())
```
