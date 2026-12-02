import httpx
import pytest

from conftest import FakeProvider, ok
from solution import make_body

HI = [{"role": "user", "content": "hi"}]


def test_the_basic_shape():
    b = make_body(HI, system="Be brief.", max_tokens=50)
    assert b == {"model": "fake-small", "max_tokens": 50, "temperature": 0.0, "messages": HI, "system": "Be brief."}, f"got {b}"
    assert all(m["role"] != "system" for m in b["messages"]), "the system prompt is a top-level field, not a message."


def test_optional_fields():
    b = make_body(HI)
    assert "system" not in b and "stream" not in b, "leave out system and stream when they are not used."
    assert "system" not in make_body(HI, system=""), "an empty system prompt is not sent."
    assert make_body(HI, stream=True)["stream"] is True, "stream=True must put \"stream\": True in the body; check the key name and the value."
    assert make_body(HI, model="fake-large", temperature=0.7)["model"] == "fake-large", "model and temperature given by the caller must be used (the model name must not stay at the default)."


def test_max_tokens_is_checked():
    for bad in (0, -5, 2.5, "100", None):
        with pytest.raises(ValueError):
            make_body(HI, max_tokens=bad)


def test_roles_must_alternate_starting_with_user():
    with pytest.raises(ValueError, match="0"):
        make_body([{"role": "assistant", "content": "hello"}])
    with pytest.raises(ValueError, match="2"):
        make_body([{"role": "user", "content": "a"}, {"role": "assistant", "content": "b"}, {"role": "assistant", "content": "c"}])
    with pytest.raises(ValueError, match="1"):
        make_body([{"role": "user", "content": "a"}, {"role": "system", "content": "be nice"}])
    with pytest.raises(ValueError):
        make_body([])


def test_the_body_is_a_copy():
    msgs = [{"role": "user", "content": "hi"}]
    b = make_body(msgs)
    msgs.append({"role": "assistant", "content": "later"})
    msgs[0]["content"] = "changed"
    assert len(b["messages"]) == 1 and b["messages"][0]["content"] == "hi", "copy the messages: the caller may change its list later."


def test_the_fake_provider_accepts_it():
    provider = FakeProvider([ok("A token is a small piece of text.")])
    http = httpx.Client(transport=provider.transport(), base_url="https://api.fake-llm.test")
    r = http.post("/v1/messages", json=make_body([{"role": "user", "content": "What is a token?"}], system="Be brief.", max_tokens=50), headers={"x-api-key": "test-key"})
    assert r.status_code == 200 and r.json()["content"][0]["text"] == "A token is a small piece of text.", "The fake provider must accept your body (status 200) and return the text: check the keys messages, max_tokens and model."
    assert provider.requests[0]["system"] == "Be brief.", "The system prompt must be sent as the top-level \"system\" field, not as a message."
