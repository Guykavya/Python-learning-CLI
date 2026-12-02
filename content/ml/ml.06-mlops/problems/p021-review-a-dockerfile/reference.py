def _instructions(text):
    logical, current = [], ""
    for raw in text.splitlines():
        line = raw.rstrip()
        if not current and (not line.strip() or line.strip().startswith("#")):
            continue
        if current and line.strip().startswith("#"):
            continue
        if line.endswith("\\"):
            current += line[:-1] + " "
            continue
        logical.append((current + line).strip())
        current = ""
    if current.strip():
        logical.append(current.strip())
    out = []
    for line in logical:
        if not line:
            continue
        name, _, rest = line.partition(" ")
        out.append((name.upper(), rest.strip()))
    return out


def dockerfile_problems(text):
    """Sorted list of the rule ids that the Dockerfile text breaks."""
    found = set()
    stages = set()
    seen_pip = False
    last_user = None
    for name, args in _instructions(text):
        words = [w for w in args.split() if not w.startswith("--")]
        if name == "FROM":
            image = words[0] if words else ""
            alias = words[2] if len(words) >= 3 and words[1].upper() == "AS" else None
            is_stage, has_digest = image in stages, "@" in image
            tag = image.rsplit("/", 1)[-1].partition(":")[2]
            if image != "scratch" and not is_stage and not has_digest and (tag == "" or tag == "latest"):
                found.add("base-not-pinned")
            if alias:
                stages.add(alias)
        elif name in ("COPY", "ADD"):
            sources = words[:-1]
            from_other_stage = any(w.startswith("--from=") for w in args.split())
            if not from_other_stage:
                if any(s.startswith(("/", "..", "~")) for s in sources):
                    found.add("model-outside-context")
                if not seen_pip and any(s in (".", "./") for s in sources):
                    found.add("code-before-requirements")
        elif name == "RUN":
            if "pip install" in args or "pip3 install" in args:
                seen_pip = True
                if "--no-cache-dir" not in args:
                    found.add("pip-cache")
        elif name == "USER":
            last_user = words[0] if words else None
    if last_user is None or last_user in ("root", "0"):
        found.add("runs-as-root")
    return sorted(found)
