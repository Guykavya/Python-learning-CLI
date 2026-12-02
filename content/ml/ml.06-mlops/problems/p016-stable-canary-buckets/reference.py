import hashlib


def bucket(customer_id, salt="churn-canary-1"):
    """A sticky bucket from 0 to 99 for a customer id."""
    return int(hashlib.sha256(f"{salt}:{customer_id}".encode("utf-8")).hexdigest()[:8], 16) % 100
