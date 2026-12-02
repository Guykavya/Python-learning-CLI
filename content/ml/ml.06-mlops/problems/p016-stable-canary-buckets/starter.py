import hashlib


def bucket(customer_id, salt="churn-canary-1"):
    """A sticky bucket from 0 to 99 for a customer id."""
    return 0
