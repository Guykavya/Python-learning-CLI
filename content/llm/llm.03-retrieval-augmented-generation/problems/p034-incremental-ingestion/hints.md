## Hint 1

Load what the database knows (`path → sha256`) once. Then one loop over the files decides per file (unchanged / added / updated), and one loop over the known names that are no longer in the folder handles the deletions. Where must the old chunks of an updated file be deleted?

## Hint 2

```text
known = dict(db.execute("SELECT path, sha256 FROM docs"))
for f in sorted(folder.glob("*.pdf")): digest = file_sha256(f); if known.get(f.name) == digest: unchanged; continue
    with db: delete old rows of f.name; insert docs row; for page, text in enumerate(read_pdf_pages(f), 1): if clean_text(text): insert chunk
for gone in sorted(known - names in folder): with db: delete
```
