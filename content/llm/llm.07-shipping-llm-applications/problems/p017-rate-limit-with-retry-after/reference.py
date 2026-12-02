import math

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    user_id: str = Field(min_length=1, max_length=64, pattern=r"^[\w.@-]+$")


class TokenBucket:
    def __init__(self, clock, capacity, rate):
        self.clock, self.capacity, self.rate = clock, capacity, rate
        self.levels = {}                 # user -> (tokens at the last look, time of the last look)

    def take(self, user):
        now = self.clock.time()
        level, last = self.levels.get(user, (self.capacity, now))
        level = min(self.capacity, level + (now - last) * self.rate)
        if level >= 1:
            self.levels[user] = (level - 1, now)
            return 0.0
        self.levels[user] = (level, now)
        return (1 - level) / self.rate


def create_app(clock, capacity=3, rate=1.0):
    app = FastAPI(title="rate limited service")
    bucket = TokenBucket(clock, capacity, rate)

    @app.post("/ask")
    def ask(body: AskRequest):
        wait = bucket.take(body.user_id)
        if wait > 0:
            seconds = max(1, math.ceil(wait))
            return JSONResponse(status_code=429, content={"error": "rate_limited", "retry_after_s": seconds}, headers={"Retry-After": str(seconds)})
        return {"answer": f"ok for {body.user_id}"}

    return app
