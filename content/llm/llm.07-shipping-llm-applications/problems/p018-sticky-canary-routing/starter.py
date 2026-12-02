import hashlib


def sticky_bucket(user_id, salt="canary"):
    """0..99, the same for the same user and salt every time."""
    raise NotImplementedError


class ModelRouter:
    def __init__(self, stable, salt="canary"):
        self.stable, self.salt = stable, salt
        self.canary = None
        self.percent = 0

    def model_for(self, user_id):
        raise NotImplementedError

    def start_canary(self, model_id, percent):
        raise NotImplementedError

    def promote(self):
        raise NotImplementedError

    def rollback(self):
        raise NotImplementedError
