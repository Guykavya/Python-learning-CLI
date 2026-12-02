import hashlib
import json
import re


def normalise_question(q):
    return " ".join(re.findall(r"[a-z0-9$.\-]+", q.lower()))


def cache_key(question, *, scope, model_id, prompt_version, index_version):
    parts = [scope, model_id, prompt_version, index_version, normalise_question(question)]
    return hashlib.sha256(json.dumps(parts).encode("utf-8")).hexdigest()
