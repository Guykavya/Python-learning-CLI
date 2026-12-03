# A cache key

A CI cache is only correct if its **key changes exactly when the right contents change** (chapter section 4.2). The
usual recipe is: the operating system, the Python version and a hash of the lock file. Write

```python
cache_key(os_name, python, lock_text)
```

It returns the text

```text
uv-<os>-<python>-<digest>
```

where `<os>` and `<python>` are the two arguments **unchanged** (they are texts such as `"linux"` and `"3.13"`) and
`<digest>` is the **first 12 hexadecimal characters** (lower case) of the **SHA-256** of the lock file text, encoded as
**UTF-8**. The key is made of four parts joined with a hyphen, the first one being the fixed word `uv`.

So the same inputs always give the same key, and changing one character of the lock text, the OS or the Python version
gives a different key.

**Example**

```python
lock = 'version = 1\n[[package]]\nname = "ruff"\nversion = "0.17.6"\n'
cache_key("linux", "3.13", lock)
# 'uv-linux-3.13-71070ce6ea62'
cache_key("linux", "3.13", lock.replace("0.17.6", "0.17.7"))
# 'uv-linux-3.13-273a413d10bd'
cache_key("windows", "3.13", lock)
# 'uv-windows-3.13-71070ce6ea62'
```

(These are the numbers of the chapter's own run. Your tests compute the digest with `hashlib` themselves.)
