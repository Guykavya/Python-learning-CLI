# Explain: `uv.lock` and `uv run`

A classmate is new to uv. They have a project folder like this:

```text
pyproject.toml     dependencies = ["requests>=2.31,<3"]
uv.lock
.python-version
.venv/
main.py
```

They ask you two questions:

1. "`pyproject.toml` already lists `requests`. Why is there a second, much longer file `uv.lock`? Do I
   have to commit it? What happens if I do not?"
2. "In the pip tutorial I had to run `source .venv/bin/activate` every time. Here I just type
   `uv run main.py` and it works. What does `uv run` do instead, and why is that better?"

Write your answer in `answer.md` in your own words, as if talking to the classmate. About 150 to 300 words
is enough. Cover: what each file holds, what goes into git, what `uv.lock` adds (versions, hashes),
what `uv run` does, and one situation where each choice protects you.

When you are done, read the model answer and rate yourself with the checklist at the end of it.
