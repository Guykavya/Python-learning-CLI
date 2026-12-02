import hashlib
import json
import re


def normalise_question(q):
    """Lower-case, keep runs of [a-z0-9$.-] as words, join with one space."""
    raise NotImplementedError


def cache_key(question, *, scope, model_id, prompt_version, index_version):
    """SHA-256 hex digest of the JSON list [scope, model_id, prompt_version, index_version, normalised question]."""
    raise NotImplementedError
