import re


def file_type(path):
    if path.endswith(".py"):
        return "python"
    if path.endswith((".yaml", ".yml")):
        return "yaml"
    if path.endswith(".md"):
        return "markdown"
    return "text"


def accepts(hook, path):
    if "files" in hook and not re.search(hook["files"], path):
        return False
    if "exclude" in hook and re.search(hook["exclude"], path):
        return False
    if "types" in hook and file_type(path) not in hook["types"]:
        return False
    return True


def hooks_to_run(hooks, changed_files):
    return [hook["id"] for hook in hooks if any(accepts(hook, path) for path in changed_files)]
