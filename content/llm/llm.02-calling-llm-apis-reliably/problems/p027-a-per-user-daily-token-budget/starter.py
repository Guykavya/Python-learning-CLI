class BudgetExceeded(Exception):
    pass


class TokenBudget:
    def __init__(self, daily_limit):
        self.daily_limit = daily_limit

    def check(self, user, day, estimated):
        pass

    def record(self, user, day, tokens):
        pass

    def remaining(self, user, day):
        return self.daily_limit

    def run(self, user, day, estimated, call):
        return call()[0]
