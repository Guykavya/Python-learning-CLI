## Approach

A **recursive descent parser**: one function per precedence level, each calling the next tighter level, so the shape of
the code is the table of precedence. The loosest level (`||`) is the entry point; `!` and parentheses are the tightest and
live in `operand`. A parenthesis calls the top function again, which is how the grammar nests. The tokenizer does the
character work once, so the parser only sees whole tokens: operators, `("str", text)` and `("word", text)`.

Evaluation happens while parsing, so no tree is built. Errors have one source each: a character the tokenizer cannot use,
a token the parser did not expect, running out of tokens (`take` checks), or a name the context does not have.

## Code

```python
def _lookup(path, context):
    value = context
    for part in path.split("."):
        if not isinstance(value, dict) or part not in value:
            raise ValueError(f"unknown context value: {path}")
        value = value[part]
    return value


def _tokenize(expr):
    tokens, i = [], 0
    while i < len(expr):
        ch = expr[i]
        if ch.isspace():
            i += 1
        elif expr.startswith(("&&", "||", "==", "!="), i):
            tokens.append(expr[i:i + 2])
            i += 2
        elif ch in "!()":
            tokens.append(ch)
            i += 1
        elif ch == "'":
            end = expr.find("'", i + 1)
            if end == -1:
                raise ValueError(f"unterminated string in {expr!r}")
            tokens.append(("str", expr[i + 1:end]))
            i = end + 1
        else:
            j = i
            while j < len(expr) and (expr[j].isalnum() or expr[j] in "._-"):
                j += 1
            if j == i:
                raise ValueError(f"unexpected character {ch!r} in {expr!r}")
            tokens.append(("word", expr[i:j]))
            i = j
    return tokens


def should_run(expr, ctx, status="success"):
    tokens = _tokenize(expr)
    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else None

    def take():
        nonlocal pos
        if pos >= len(tokens):
            raise ValueError(f"unexpected end of {expr!r}")
        pos += 1
        return tokens[pos - 1]

    def operand():
        token = take()
        if token == "!":
            return not operand()
        if token == "(":
            value = or_expr()
            if take() != ")":
                raise ValueError(f"missing ) in {expr!r}")
            return value
        if isinstance(token, str):
            raise ValueError(f"unexpected {token!r} in {expr!r}")
        kind, text = token
        if kind == "str":
            return text
        if peek() == "(":
            take()
            if take() != ")":
                raise ValueError(f"missing ) after {text} in {expr!r}")
            functions = {"success": status == "success", "failure": status == "failure",
                         "always": True, "cancelled": status == "cancelled"}
            if text not in functions:
                raise ValueError(f"unknown function {text}()")
            return functions[text]
        return _lookup(text, ctx)

    def comparison():
        left = operand()
        while peek() in ("==", "!="):
            op = take()
            right = operand()
            left = (left == right) if op == "==" else (left != right)
        return left

    def and_expr():
        left = comparison()
        while peek() == "&&":
            take()
            right = comparison()
            left = bool(left) and bool(right)
        return left

    def or_expr():
        left = and_expr()
        while peek() == "||":
            take()
            right = and_expr()
            left = bool(left) or bool(right)
        return left

    result = or_expr()
    if pos != len(tokens):
        raise ValueError(f"unexpected {tokens[pos]!r} in {expr!r}")
    return bool(result)
```

The three status functions that depend on `status` are in one small table; `always()` is always true. `take()` raises
`ValueError` at the end of the tokens, so `success() &&` is an error and not an `IndexError`.

## Complexity

O(n) in the length of the expression: one pass for the tokens, one pass for the parser.

## Another way

Convert the tokens to **reverse Polish notation** with the shunting-yard algorithm and evaluate with a stack, or build a
tree of tuples first and evaluate it afterwards (useful when the same condition is evaluated many times). Python's own
`ast` module can parse a similar syntax, but `&&` and single-quoted strings are not Python, and feeding untrusted text to
`eval` is the mistake this problem forbids.
