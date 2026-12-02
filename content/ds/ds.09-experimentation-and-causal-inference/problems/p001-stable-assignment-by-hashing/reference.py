import hashlib


def bucket(user_id, salt, n_buckets=1000):
    digest = hashlib.sha256(f"{salt}:{user_id}".encode("utf-8")).hexdigest()
    return int(digest[:12], 16) % n_buckets


def arm(user_id, salt, treatment_share=0.5):
    return "treatment" if bucket(user_id, salt) < treatment_share * 1000 else "control"
