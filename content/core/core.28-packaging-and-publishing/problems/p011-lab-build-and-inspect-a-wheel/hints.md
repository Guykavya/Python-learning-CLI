## Hint 1

The names follow the pattern of section 5.2: for the wheel `{name}-{version}-{python}-{abi}-{platform}.whl`, for the
sdist `{name}-{version}.tar.gz`. If you are not sure what was built, `ls dist` shows it. For the listing: a wheel is a
zip file and an sdist is a tar file, so each has its own listing command. What would the chapter's lab project print
for `twine check`, and what word do you look for at the end of every line?

## Hint 2

```
uv build
ls dist
python3 -m zipfile -l dist/*.whl          # wheel = a zip
tar -tzf dist/*.tar.gz                    # sdist = a tar.gz
uvx twine check dist/*                    # one line per file; each should end in PASSED
touch src/wheellab/scratch_notes.txt ; uv build --out-dir dist2 ; python3 -m zipfile -l dist2/*.whl
rm src/wheellab/scratch_notes.txt ; rm -r dist2
```
