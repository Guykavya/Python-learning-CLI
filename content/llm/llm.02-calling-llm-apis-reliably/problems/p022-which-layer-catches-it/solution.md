## Walk-through

| reply | first rejecting layer | why |
|---|---|---|
| prose around the JSON | none: ok | the lenient parser finds the object |
| trailing comma | parse | `json.loads` rejects `,}` |
| quantity is a word | schema | `"two"` is not an int |
| negative quantity | schema | `ge=1` field constraint |
| total does not add up | rule | fields are valid, the model validator raises `ValueError` |
| invented vendor | grounding | valid invoice, but "Globex Corporation" is not in the document |
| cut off | truncated | `stop_reason == "max_tokens"`, checked first |
| valid | ok | |

## The lesson

Each layer catches what the earlier ones cannot: shape, then invariants across fields, then a link to the source. The order matters for the message you send back to the model (a precise complaint repairs better) and for cost (a truncated reply should not even be parsed).
