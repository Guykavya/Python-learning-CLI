## Hint 1

Three checks before rendering: does the version exist, are all placeholders given, are there fields that no placeholder uses? `string.Formatter().parse(template)` yields tuples whose second item is the field name (or `None` for plain text).

## Hint 2

```text
needed = {name for (_, name, _, _) in Formatter().parse(template) if name}
missing = needed - fields;  extra = fields - needed  -> ValueError naming them
text = template.format(**fields);  sha256 = hashlib.sha256(text.encode("utf-8")).hexdigest()
```
