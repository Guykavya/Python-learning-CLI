class Ledger:
    def __init__(self, prices):
        self.prices = prices
        self.rows = []

    def record(self, request_id, user, day, model, calls):
        row = {"request_id": request_id, "user": user, "day": day, "model": model, "attempts": 1,
               "input_tokens": calls[-1][0], "output_tokens": calls[-1][1], "cost": 0.0}
        self.rows.append(row)
        return row

    def by_user(self, day):
        return {}

    def total(self, day=None):
        return 0.0
