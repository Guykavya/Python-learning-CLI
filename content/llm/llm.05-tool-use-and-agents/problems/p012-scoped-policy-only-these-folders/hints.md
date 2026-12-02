## Hint 1

Why does `"notes2/a.txt".startswith("notes")` give the wrong answer, and what would `startswith("notes/")` still get wrong (think of `notes` itself, and of `notes/./a`)? Splitting into parts and comparing the first `len(folder parts)` parts avoids both. Which path should be checked: what the model wrote, or what `resolve` returned?

## Hint 2

```text
inside(rel, folder): parts = non-empty, non-"." pieces of rel; want = same for folder
                     return want != [] and parts[:len(want)] == want
decide: name -> limit -> rels = [sandbox.rel(sandbox.resolve(v)) for each path param] (except: DENY "blocked: ...")
        risk = spec.risk(...); if risk != "read": any rel not inside any folder -> DENY
        risk in ask_for -> ASK; else ALLOW(risk)
```
