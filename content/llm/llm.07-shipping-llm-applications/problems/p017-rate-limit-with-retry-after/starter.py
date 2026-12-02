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
        """0.0 if the request is allowed (one token is used), otherwise the seconds until one token is available."""
        raise NotImplementedError


def create_app(clock, capacity=3, rate=1.0):
    app = FastAPI(title="rate limited service")
    bucket = TokenBucket(clock, capacity, rate)

    @app.post("/ask")
    def ask(body: AskRequest):
        # Ask the bucket first. A refused request gets 429, the Retry-After header and the JSON body described in problem.md.
        return {"answer": f"ok for {body.user_id}"}

    return app
