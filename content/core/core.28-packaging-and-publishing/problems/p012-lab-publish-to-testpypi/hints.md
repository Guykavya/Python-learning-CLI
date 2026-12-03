## Hint 1

Which of the steps needs a secret, and where can the secret live so that it never appears in a file or in the command
history? Remember what the answer must hold: the command you run to install and the version that came out, nothing
about how you proved who you are. And if the upload fails with a message about the version, what does section 7.2 say
you must do?

## Hint 2

```
uv build ; uvx twine check dist/*                   # both files PASSED before any upload
read -rs UV_PUBLISH_TOKEN ; export UV_PUBLISH_TOKEN # paste the token; it does not show; only this terminal has it
uv publish --publish-url https://test.pypi.org/legacy/ dist/*
unset UV_PUBLISH_TOKEN
uv venv cleantest
uv pip install --python cleantest/bin/python --index-url https://test.pypi.org/simple/ <your-name>
cleantest/bin/python -c "from importlib.metadata import version; print(version('<your-name>'))"
```
