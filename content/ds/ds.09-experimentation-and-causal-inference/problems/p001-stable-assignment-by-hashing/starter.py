def bucket(user_id, salt, n_buckets=1000):
    return hash(f"{salt}:{user_id}") % n_buckets


def arm(user_id, salt, treatment_share=0.5):
    return "treatment" if bucket(user_id, salt) < treatment_share * 1000 else "control"
