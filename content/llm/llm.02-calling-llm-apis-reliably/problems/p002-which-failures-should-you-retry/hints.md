## Hint 1

Go through `classify_status` from the top for each case: the **first** `if` that matches decides. Then look up `retryable` on the class (a subclass inherits it unless it sets its own).

## Hint 2

Watch the cases where two branches could both match, such as a 400 whose message mentions the length. Which `if` comes first? Which class does the winner create, and where does its `retryable` value come from?
