## Hint 1

Split the work in two. **Tokenizer**: walk the characters and cut the text into pieces (two-character operators first,
then one-character ones, then quoted strings, then words); anything else is an error. **Parser**: one function for each
level of precedence, and each level calls the next tighter one for its operands. Which level must be called first for
the whole expression? Which level handles parentheses by starting again from the top? Where do the status functions
(a word followed by `(`) belong?

## Hint 2

```
or_expr:    left = and_expr();  while next is '||':  take; left = left or  and_expr()
and_expr:   left = comparison(); while next is '&&':  take; left = left and comparison()
comparison: left = operand();   while next in ('==','!='): take; left = (left == / != operand())
operand:    '!'  -> not operand()
            '('  -> v = or_expr(); the next token must be ')'
            string -> its text
            word followed by '(' ')' -> success/failure/always/cancelled (else ValueError)
            word -> dotted lookup in ctx (missing -> ValueError)
after or_expr(): if tokens are left over -> ValueError.  Running out of tokens inside take() -> ValueError too.
```
