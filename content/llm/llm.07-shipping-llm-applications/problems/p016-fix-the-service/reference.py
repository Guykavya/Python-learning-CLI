import hashlib
import json
import re
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

SYSTEM = ("You answer questions using ONLY the sources. Cite the source number in square brackets, like [1]. "
          "If the sources do not contain the answer, say that you could not find it.")


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    user_id: str = Field(min_length=1, max_length=64, pattern=r"^[\w.@-]+$")


def normalise_question(q):
    return " ".join(re.findall(r"[a-z0-9$.\-]+", q.lower()))


def cache_key(question, *, scope, model_id, prompt_version, index_version):
    """Everything that can change the answer is part of the key."""
    parts = [scope, model_id, prompt_version, index_version, normalise_question(question)]
    return hashlib.sha256(json.dumps(parts).encode("utf-8")).hexdigest()


def build_prompt(question, sources):
    blocks = [f'<source n="{s["n"]}" title="{s["title"]}">\n{s["text"].replace("</source>", "[/source]")}\n</source>' for s in sources]
    return "\n\n".join(blocks) + f"\n\nQuestion: {question}"


def create_app(rag, router, cache, *, prompt_version="p1", index_version="idx-1"):
    """rag: has .retrieve(question) -> chunk indexes and .chunks (each with .title and .text).
    router: .backend_for(user_id) -> (backend, model_id the router chose for this user); the backend has .complete(system, user, max_tokens, timeout)
    and, after a call, .used_fallback (True when the primary was not used).
    cache: .get(key) -> value or None, .put(key, value)."""
    app = FastAPI(title="Kestrel QA service")

    @app.middleware("http")
    async def request_id(request: Request, call_next):
        incoming = request.headers.get("x-request-id", "")
        request.state.request_id = incoming if re.fullmatch(r"[\w-]{1,64}", incoming) else uuid.uuid4().hex[:12]
        response = await call_next(request)
        response.headers["X-Request-ID"] = request.state.request_id
        return response

    @app.post("/ask")
    def ask(body: AskRequest, request: Request):
        backend, model_id = router.backend_for(body.user_id)
        key = cache_key(body.question, scope="public", model_id=model_id, prompt_version=prompt_version, index_version=index_version)
        cached = cache.get(key)
        if cached is not None:
            return {**cached, "request_id": request.state.request_id, "cache_hit": True}
        order = rag.retrieve(body.question)
        sources = [{"n": i, "title": rag.chunks[c].title, "text": rag.chunks[c].text} for i, c in enumerate(order[:3], 1)]
        try:
            completion = backend.complete(SYSTEM, build_prompt(body.question, sources), 300, 5.0)
        except Exception as exc:
            if not hasattr(exc, "status"):
                raise                                           # not a provider error: let it be a real 500
            code = "timeout" if exc.status == 504 else "provider_unavailable"
            return JSONResponse(status_code=exc.status, content={"error": code, "message": "the language model is not available right now",
                                                                 "request_id": request.state.request_id})
        result = {"answer": completion.text, "model": completion.model_id, "fallback": bool(getattr(backend, "used_fallback", False))}
        if not result["fallback"]:
            cache.put(key, result)                              # never cache an answer from the fallback model under the primary's key
        return {**result, "request_id": request.state.request_id, "cache_hit": False}

    return app
