"""conftest: the chapter's code (section 1.2 and section 3), copied verbatim: the test bench. You never import this file in solution.py."""
from __future__ import annotations

import json
import math
import random
import re
import time
from dataclasses import dataclass, field

import httpx


class LLMError(Exception):
    """Base class. `retryable` says whether trying the same request again can help."""
    retryable = False

    def __init__(self, message: str, status: int | None = None, retry_after: float | None = None):
        super().__init__(message)
        self.message, self.status, self.retry_after = message, status, retry_after


class BadRequestError(LLMError):          # 400, 422: our request is wrong; the same request will fail again
    pass


class ContextLengthError(BadRequestError):  # 400 "prompt is too long": a model with a bigger window might work
    pass


class AuthError(LLMError):                # 401, 403: wrong key or no permission
    pass


class NotFoundError(LLMError):            # 404: usually a wrong model name
    pass


class RateLimitError(LLMError):           # 429: too many requests; wait and retry
    retryable = True


class ServerError(LLMError):              # 500, 502, 503, 529 and dropped connections: the provider's problem
    retryable = True


class RequestTimeout(LLMError):           # we gave up waiting
    retryable = True


class MalformedResponse(LLMError):        # HTTP 200 but the body is not what the API promises
    retryable = True


class StreamInterrupted(LLMError):        # a stream broke after some text had arrived
    retryable = False

    def __init__(self, message: str, partial_text: str = ""):
        super().__init__(message)
        self.partial_text = partial_text


class RetriesExhausted(LLMError):         # we tried the allowed number of times
    def __init__(self, last_error: LLMError, attempts: int):
        super().__init__(f"gave up after {attempts} attempts: {last_error.message}", last_error.status)
        self.last_error, self.attempts = last_error, attempts


class DeadlineExceeded(LLMError):         # the whole call (all retries together) ran out of time
    pass


class BudgetExceeded(LLMError):           # our own token budget, not the provider's
    pass


class AllProvidersFailed(LLMError):
    def __init__(self, errors: list):
        super().__init__("every provider failed: " + "; ".join(f"{n}: {e.message}" for n, e in errors))
        self.errors = errors


def classify_status(status: int, message: str, retry_after: float | None = None) -> LLMError:
    """Turn an HTTP error status into the right exception type."""
    if status == 400 and "too long" in message.lower():
        return ContextLengthError(message, status)
    if status in (400, 413, 422):
        return BadRequestError(message, status)
    if status in (401, 403):
        return AuthError(message, status)
    if status == 404:
        return NotFoundError(message, status)
    if status == 408:
        return RequestTimeout(message, status)
    if status == 429:
        return RateLimitError(message, status, retry_after)
    if status >= 500:
        return ServerError(message, status, retry_after)
    return BadRequestError(message, status)                     # any other 4xx: treat as our fault

import json
import math
from dataclasses import dataclass, field

import httpx


class VirtualClock:
    """Time that only moves when we say so, so a test can 'wait' 30 seconds instantly."""

    def __init__(self) -> None:
        self.now = 0.0

    def time(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += max(0.0, seconds)


def estimate_tokens(text: str) -> int:
    return math.ceil(len(text) / 4) if text else 0


@dataclass
class Step:
    kind: str                       # "ok" | "status" | "slow" | "garbage"
    text: str = ""
    code: int = 200
    stop_reason: str = "end_turn"
    retry_after: float | None = None
    seconds: float = 0.0
    message: str = ""
    fail_after: int | None = None   # streaming only: send this many chunks, then an error event


def ok(text: str, stop_reason: str = "end_turn", fail_after: int | None = None) -> Step:
    return Step("ok", text=text, stop_reason=stop_reason, fail_after=fail_after)


def status(code: int, message: str = "", retry_after: float | None = None) -> Step:
    return Step("status", code=code, message=message or f"scripted error {code}", retry_after=retry_after)


def slow(seconds: float, text: str = "late answer") -> Step:
    """Answer only after `seconds` (or time out if the client's read timeout is shorter)."""
    return Step("slow", seconds=seconds, text=text)


def hang() -> Step:
    return Step("slow", seconds=float("inf"))


def garbage() -> Step:
    return Step("garbage")


ERROR_TYPES = {400: "invalid_request_error", 401: "authentication_error", 403: "permission_error", 404: "not_found_error",
               413: "request_too_large", 429: "rate_limit_error", 500: "api_error", 502: "api_error",
               503: "service_unavailable", 529: "overloaded_error"}

MODELS = {"fake-small": (0.3, 120.0, 8_000), "fake-large": (1.0, 40.0, 100_000)}      # ttft s, tokens/s, window


def error_response(code: int, message: str, retry_after: float | None = None) -> httpx.Response:
    headers = {"retry-after": str(retry_after)} if retry_after is not None else {}
    body = {"type": "error", "error": {"type": ERROR_TYPES.get(code, "api_error"), "message": message}}
    return httpx.Response(code, json=body, headers=headers)


def _sse(event: str, data: dict) -> bytes:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n".encode()


class FakeProvider:
    """A scripted provider. `steps` are used in order; the last one repeats when `repeat_last` is true."""

    def __init__(self, steps, clock: VirtualClock | None = None, api_key: str = "test-key", repeat_last: bool = True):
        self.steps = list(steps)
        self.clock = clock or VirtualClock()
        self.api_key, self.repeat_last = api_key, repeat_last
        self.requests: list[dict] = []          # every accepted request body, for assertions
        self.calls = 0                          # every HTTP call, including rejected ones

    def transport(self) -> httpx.MockTransport:
        return httpx.MockTransport(self.handler)

    def _next_step(self) -> Step | None:
        if not self.steps:
            return None
        return self.steps.pop(0) if (len(self.steps) > 1 or not self.repeat_last) else self.steps[0]

    def handler(self, request: httpx.Request) -> httpx.Response:
        self.calls += 1
        if request.url.path != "/v1/messages":
            return error_response(404, f"no such route {request.url.path}")
        if request.headers.get("x-api-key") != self.api_key:
            return error_response(401, "invalid x-api-key")
        try:
            body = json.loads(request.content)
        except ValueError:
            return error_response(400, "request body is not valid JSON")
        model = body.get("model")
        if model not in MODELS:
            return error_response(404, f"model {model!r} not found")
        if not body.get("messages") or not isinstance(body.get("max_tokens"), int) or body["max_tokens"] < 1:
            return error_response(400, "messages must be a non-empty list and max_tokens a positive integer")
        ttft, speed, window = MODELS[model]
        n_in = sum(estimate_tokens(m.get("content", "")) + 4 for m in body["messages"]) + estimate_tokens(body.get("system", ""))
        if n_in > window:
            return error_response(400, f"prompt is too long: {n_in} tokens > context window {window}")
        self.requests.append(body)

        step = self._next_step()
        if step is None:
            return error_response(500, "fake provider has no scripted steps")
        if step.kind == "status":
            return error_response(step.code, step.message, step.retry_after)
        if step.kind == "garbage":
            return httpx.Response(200, text="<html><body>Bad gateway</body></html>", headers={"content-type": "text/html"})
        if step.kind == "slow":
            read_timeout = request.extensions.get("timeout", {}).get("read")
            if read_timeout is not None and step.seconds >= read_timeout:
                self.clock.sleep(read_timeout)
                raise httpx.ReadTimeout("read timed out", request=request)
            self.clock.sleep(step.seconds)
            step = ok(step.text)

        text, stop = step.text, step.stop_reason
        if estimate_tokens(text) > body["max_tokens"]:                       # the cap cuts the reply off
            text, stop = text[: body["max_tokens"] * 4], "max_tokens"
        n_out = estimate_tokens(text)
        if body.get("stream"):
            return httpx.Response(200, headers={"content-type": "text/event-stream"},
                                  content=self._stream_body(model, n_in, text, stop, ttft, speed, step.fail_after))
        self.clock.sleep(ttft + n_out / speed)
        return httpx.Response(200, json={"id": f"msg_{self.calls:04d}", "model": model, "stop_reason": stop,
                                         "content": [{"type": "text", "text": text}],
                                         "usage": {"input_tokens": n_in, "output_tokens": n_out}})

    def _stream_body(self, model, n_in, text, stop, ttft, speed, fail_after):
        yield _sse("message_start", {"type": "message_start", "message": {"id": f"msg_{self.calls:04d}", "model": model,
                                                                             "usage": {"input_tokens": n_in, "output_tokens": 0}}})
        self.clock.sleep(ttft)
        chunks = [text[i:i + 8] for i in range(0, len(text), 8)] or [""]
        for i, chunk in enumerate(chunks):
            if fail_after is not None and i >= fail_after:
                yield _sse("error", {"type": "error", "error": {"type": "overloaded_error", "message": "stream interrupted"}})
                return
            self.clock.sleep(len(chunk) / 4 / speed)
            yield _sse("content_block_delta", {"type": "content_block_delta", "delta": {"type": "text_delta", "text": chunk}})
        yield b": keep-alive comment\n\n"
        yield _sse("message_delta", {"type": "message_delta", "delta": {"stop_reason": stop}, "usage": {"output_tokens": estimate_tokens(text)}})
        yield _sse("message_stop", {"type": "message_stop"})

import random
import time
from dataclasses import dataclass, field

import httpx



class RealClock:
    def time(self) -> float:
        return time.monotonic()

    def sleep(self, seconds: float) -> None:
        time.sleep(max(0.0, seconds))


@dataclass(frozen=True)
class RetryPolicy:
    max_attempts: int = 4            # total tries, including the first
    base_delay: float = 0.5          # seconds; the first retry waits up to this
    max_delay: float = 8.0           # the cap on any single wait
    request_timeout_s: float = 10.0  # how long ONE attempt may wait for the provider
    deadline_s: float = 30.0         # how long the WHOLE call (all attempts and waits) may take


def backoff_delay(attempt: int, policy: RetryPolicy, rng: random.Random, retry_after: float | None = None) -> float:
    """Seconds to wait after failed attempt number `attempt` (1, 2, 3, ...). Exponential backoff with FULL jitter:
    a random wait between 0 and min(max_delay, base * 2**(attempt-1)). A Retry-After from the provider is a floor."""
    ceiling = min(policy.max_delay, policy.base_delay * 2 ** (attempt - 1))
    delay = rng.uniform(0.0, ceiling)
    return max(delay, retry_after) if retry_after is not None else delay


@dataclass(frozen=True)
class Completion:
    text: str
    input_tokens: int
    output_tokens: int
    stop_reason: str
    model: str
    attempts: int = 1
    elapsed_s: float = 0.0


@dataclass
class LLMClient:
    transport: httpx.BaseTransport
    api_key: str = "test-key"
    model: str = "fake-small"
    base_url: str = "https://api.fake-llm.test"
    policy: RetryPolicy = field(default_factory=RetryPolicy)
    clock: object = field(default_factory=RealClock)
    rng: random.Random = field(default_factory=random.Random)
    events: list = field(default_factory=list)          # a log of what happened, for tests and debugging

    def __post_init__(self):
        self._http = httpx.Client(transport=self.transport, base_url=self.base_url)

    # ---------------------------------------------------------------- helpers
    def _body(self, messages, system, max_tokens, temperature, model, stream=False) -> dict:
        body = {"model": model or self.model, "max_tokens": max_tokens, "temperature": temperature, "messages": messages}
        if system:
            body["system"] = system
        if stream:
            body["stream"] = True
        return body

    def _headers(self) -> dict:
        return {"x-api-key": self.api_key, "content-type": "application/json"}

    @staticmethod
    def _error_from(resp: httpx.Response) -> LLMError:
        try:
            message = resp.json()["error"]["message"]
        except (ValueError, KeyError, TypeError):
            message = f"HTTP {resp.status_code}"
        retry_after = resp.headers.get("retry-after")
        return classify_status(resp.status_code, message, float(retry_after) if retry_after else None)

    def _log(self, kind: str, **info) -> None:
        self.events.append({"t": round(self.clock.time(), 3), "event": kind, **info})

    def _wait_or_raise(self, err: LLMError, attempt: int, started: float) -> None:
        """After a failed attempt: raise if we must stop, otherwise sleep the backoff delay."""
        if not err.retryable:
            raise err
        if attempt >= self.policy.max_attempts:
            raise RetriesExhausted(err, attempt)
        delay = backoff_delay(attempt, self.policy, self.rng, err.retry_after)
        if self.clock.time() - started + delay >= self.policy.deadline_s:
            raise DeadlineExceeded(f"deadline of {self.policy.deadline_s}s would be exceeded by waiting {delay:.1f}s more", err.status)
        self._log("retry", attempt=attempt, error=type(err).__name__, wait=round(delay, 3))
        self.clock.sleep(delay)

    # ---------------------------------------------------------------- one reliable call
    def complete(self, messages, *, system=None, max_tokens=512, temperature=0.0, model=None) -> Completion:
        body = self._body(messages, system, max_tokens, temperature, model)
        started = self.clock.time()
        attempt = 0
        while True:
            attempt += 1
            remaining = self.policy.deadline_s - (self.clock.time() - started)
            if remaining <= 0:
                raise DeadlineExceeded(f"deadline of {self.policy.deadline_s}s used up", None)
            timeout = min(self.policy.request_timeout_s, remaining)
            err = None
            try:
                resp = self._http.post("/v1/messages", json=body, headers=self._headers(), timeout=timeout)
            except httpx.TimeoutException:
                err = RequestTimeout(f"no answer within {timeout:.1f}s")
            except httpx.TransportError as exc:
                err = ServerError(f"connection failed: {exc}")
            else:
                if resp.is_success:
                    try:
                        data = resp.json()
                        done = Completion(text="".join(b["text"] for b in data["content"] if b.get("type") == "text"),
                                          input_tokens=data["usage"]["input_tokens"], output_tokens=data["usage"]["output_tokens"],
                                          stop_reason=data["stop_reason"], model=data["model"], attempts=attempt,
                                          elapsed_s=self.clock.time() - started)
                        self._log("ok", attempt=attempt, model=done.model)
                        return done
                    except (ValueError, KeyError, TypeError):
                        err = MalformedResponse("HTTP 200 but the body is not the expected JSON", resp.status_code)
                else:
                    err = self._error_from(resp)
            self._log("error", attempt=attempt, error=type(err).__name__, message=err.message)
            self._wait_or_raise(err, attempt, started)
