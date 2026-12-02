## Hint 1

Check each reply against the layers **in order** and stop at the first that rejects it. The stop reason is checked before anything is parsed. The lenient parser ignores sentences around the object.

## Hint 2

The model validator (the total rule) only runs when every field is valid, and it raises a `ValueError` (Pydantic reports it with the type `value_error`). A field constraint such as `ge=1` is a schema error.
