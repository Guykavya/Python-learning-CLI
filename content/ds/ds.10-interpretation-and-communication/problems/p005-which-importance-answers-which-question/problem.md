# Which importance answers which question?

Chapter section 4.5. Each importance method answers a **different question**. The program below picks a method for each question with a small keyword rule. Hand-trace it and write **every line it prints**, in order, in `answer.txt`.

```python
rules = [
    ("training data", "impurity importance"),
    ("new data", "permutation importance (held-out)"),
    ("copies", "grouped permutation importance"),
    ("needed at all", "drop-column importance"),
    ("push", "SHAP"),
]

def choose(question):
    q = question.lower()
    for key, method in rules:
        if key in q:
            return method
    return "coefficients (linear model only)"

questions = [
    "Where did the trees find splits in the training data?",
    "Which features does accuracy on new data depend on?",
    "Do the two copies of income matter together?",
    "Is this column's information needed at all?",
    "How far did each feature push this borrower's prediction?",
    "What is the weight on income, holding the others fixed?",
    "Does accuracy on new data (not the training data) depend on it?",
]
for i, q in enumerate(questions, 1):
    print(f"{i}. {choose(q)}")
```

## Example

For the question `"How far did each feature push it?"` the keyword `push` matches (the rules are checked top to bottom, and no earlier key is in the text), so the program prints the method `SHAP`.

## After you answer

Look at the last line. Why is the answer wrong for what the person meant, and what does that say about choosing a method by matching words instead of understanding the question?
