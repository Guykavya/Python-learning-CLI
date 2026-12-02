# A tool is a contract

Chapter section 2.2. Each tool has a **typed parameter model** (Pydantic), and the model's arguments must be checked against it before anything runs. When they are wrong, the model gets a **short, readable message** naming the field, so it can repair the call. The chapter's version accepts unknown extra arguments silently; yours rejects them (a model that sends `force=True` believes it did something).

Write `validate_args(spec, args)` returning a pair:

- valid: `(params, None)`, where `params` is `spec.params.model_validate(args)` (the parsed Pydantic object);
- invalid: `(None, message)` where `message` is **one line** starting with `invalid arguments for <tool name>: ` followed by every problem, joined with `"; "`:
  - each **unknown** argument (not in `spec.params.model_fields`): `force: unknown argument (allowed: dst, src)` (allowed names sorted);
  - each Pydantic error, from `exc.errors()`: `<field>: <msg>`, for example `dst: Field required`, `src: Input should be a valid string`;
  - `args` that is not a dict: any short message after the prefix.

The message must not contain a traceback, the word `pydantic` or a link (`str(ValidationError)` contains all three, so build it from `exc.errors()`), and must stay under 300 characters for normal mistakes.

`spec` is the chapter's `ToolSpec`; you only need `spec.name` and `spec.params` (a Pydantic model class). The tests use the chapter's tools, for example `move`:

```python
class MoveParams(BaseModel):
    src: str = Field(description="existing path")
    dst: str = Field(description="new path; must not exist")
```

## Example

```python
validate_args(tools["move"], {"src": "a", "dst": "b"})
# (MoveParams(src='a', dst='b'), None)
validate_args(tools["move"], {"src": "a", "force": True})
# (None, "invalid arguments for move: force: unknown argument (allowed: dst, src); dst: Field required")
validate_args(tools["move"], {"src": 7, "dst": "b"})
# (None, "invalid arguments for move: src: Input should be a valid string")
```
