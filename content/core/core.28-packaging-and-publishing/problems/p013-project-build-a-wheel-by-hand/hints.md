## Hint 1

Build the contents **before** you write the zip: a dict from path to bytes. Which files can you build first, and which
one can only be built **last**? Think about what `RECORD` has to know about the other files, and why it cannot contain
its own hash. Which module gives the SHA-256 digest, and which gives base64 that is safe in a URL? What must you remove
from the end of the base64 text?

## Hint 2

```
def record_hash(data): "sha256=" + urlsafe_b64encode(sha256(data).digest()).rstrip(b"=").decode()

contents = {path: text.encode("utf-8") for path, text in files.items()}
contents[dist_info + "/METADATA"] = ...bytes
contents[dist_info + "/WHEEL"]    = ...bytes
lines = [f"{path},{record_hash(data)},{len(data)}" for path, data in contents.items()]
lines.append(dist_info + "/RECORD,,")
contents[dist_info + "/RECORD"] = "\n".join(lines) + "\n" encoded
write all of contents to a ZipFile on an io.BytesIO; return buffer.getvalue()
```
