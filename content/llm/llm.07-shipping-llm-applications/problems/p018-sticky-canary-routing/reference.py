import hashlib


def sticky_bucket(user_id, salt="canary"):
    return int(hashlib.sha256((salt + user_id).encode("utf-8")).hexdigest(), 16) % 100


class ModelRouter:
    def __init__(self, stable, salt="canary"):
        self.stable, self.salt = stable, salt
        self.canary = None
        self.percent = 0

    def model_for(self, user_id):
        if self.canary is not None and sticky_bucket(user_id, self.salt) < self.percent:
            return self.canary
        return self.stable

    def start_canary(self, model_id, percent):
        if isinstance(percent, bool) or not isinstance(percent, int) or not 0 <= percent <= 100:
            raise ValueError(f"percent must be a whole number from 0 to 100, not {percent!r}")
        if model_id == self.stable:
            raise ValueError("the canary must be a different model from the stable one")
        self.canary, self.percent = model_id, percent

    def promote(self):
        if self.canary is None:
            raise ValueError("there is no canary to promote")
        self.stable, self.canary, self.percent = self.canary, None, 0

    def rollback(self):
        self.canary, self.percent = None, 0
