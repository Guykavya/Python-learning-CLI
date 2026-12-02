# Review a Dockerfile

Chapter section 5.3. A Dockerfile is code that builds your model's environment, and it breaks in quiet ways. Write
`dockerfile_problems(text)`: it reads the **text** of a Dockerfile (Docker itself is never run here) and returns the **sorted list of
rule ids** that the file breaks (each id at most once; an empty list for a clean file).

**Reading the file.** Join lines that end with `\` to the next line, ignore empty lines and lines that start with `#`, split every
instruction into its **name** (case-insensitive) and its arguments. Words that start with `--` (flags such as `--chown=app`,
`--from=build`) are not part of the arguments you inspect.

**The five rules**

| id | the file breaks it when |
|---|---|
| `base-not-pinned` | a `FROM` image has **no tag**, or the tag is `latest`. An image that has a digest (`@sha256:...`), the word `scratch`, or the name of an earlier stage (`FROM base AS build` ... `FROM build`) is fine. |
| `code-before-requirements` | a `COPY` or `ADD` whose source is `.` or `./` (the whole project) comes **before** the first `RUN` that contains `pip install`. A change to any file then breaks the cached dependency layer. |
| `runs-as-root` | there is **no** `USER` instruction, or the **last** `USER` is `root` (or `0`). |
| `pip-cache` | a `RUN` contains `pip install` (or `pip3 install`) but not `--no-cache-dir`. |
| `model-outside-context` | a `COPY` or `ADD` (without `--from=`) has a source that starts with `/`, `..` or `~`: the file is outside the build context, so the image cannot be rebuilt from the repository. |

## Example

```python
>>> dockerfile_problems("FROM python:latest\nCOPY . /srv\nRUN pip install -r requirements.txt\n")
['base-not-pinned', 'code-before-requirements', 'pip-cache', 'runs-as-root']
```
