import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from solution import BatchRequest, Customer

GOOD = {"tenure_months": 8.5, "monthly_spend": 47.0, "support_tickets": 4, "plan": "standard", "region": "north"}


@pytest.fixture(scope="module")
def client():
    app = FastAPI()

    @app.post("/one")
    def one(customer: Customer):
        return customer.model_dump()

    @app.post("/many")
    def many(req: BatchRequest):
        return {"n": len(req.customers)}

    return TestClient(app)


def test_a_good_request_is_accepted_and_echoed(client):
    r = client.post("/one", json=GOOD)
    assert r.status_code == 200 and r.json() == GOOD, f"A valid customer must pass unchanged; got {r.status_code} {r.text[:200]}"


@pytest.mark.parametrize("field,value", [
    ("tenure_months", 0), ("tenure_months", 600), ("monthly_spend", 0), ("monthly_spend", 10_000), ("support_tickets", 0), ("support_tickets", 500),
    ("plan", "basic"), ("plan", "premium"), ("region", "east"), ("region", "west"),
])
def test_the_limits_themselves_are_allowed(client, field, value):
    assert client.post("/one", json={**GOOD, field: value}).status_code == 200, f"{field}={value} is on the border and must be accepted (ge/le are inclusive)."


@pytest.mark.parametrize("field,value", [
    ("tenure_months", -3), ("tenure_months", 601), ("tenure_months", "long"),
    ("monthly_spend", -0.01), ("monthly_spend", 10_000.5), ("monthly_spend", "lots"),
    ("support_tickets", -1), ("support_tickets", 501), ("support_tickets", 2.5), ("support_tickets", "many"),
    ("plan", "gold"), ("plan", "Standard"), ("plan", 3),
    ("region", "centre"), ("region", ""),
])
def test_bad_values_give_422_naming_the_field(client, field, value):
    r = client.post("/one", json={**GOOD, field: value})
    assert r.status_code == 422, f"{field}={value!r} must be rejected with 422, got {r.status_code}. Add the range (Field(ge=, le=)), the integer type or the Literal."
    assert r.json()["detail"][0]["loc"][-1] == field, f"The error must point at '{field}'; got loc {r.json()['detail'][0]['loc']}."


@pytest.mark.parametrize("field", ["tenure_months", "monthly_spend", "support_tickets", "plan", "region"])
def test_every_field_is_required(client, field):
    r = client.post("/one", json={k: v for k, v in GOOD.items() if k != field})
    assert r.status_code == 422 and r.json()["detail"][0]["loc"][-1] == field, f"Missing '{field}' must give 422 naming it (no default values)."


def test_extra_fields_are_forbidden(client):
    r = client.post("/one", json={**GOOD, "discount": 5})
    assert r.status_code == 422, "An unknown field must be an error, not silently ignored: model_config = {'extra': 'forbid'}."
    assert r.json()["detail"][0]["loc"][-1] == "discount", "The error should name the unexpected field."


def test_batch_size_limits(client):
    assert client.post("/many", json={"customers": [GOOD]}).json() == {"n": 1}, "A batch of one is fine."
    assert client.post("/many", json={"customers": [GOOD] * 1000}).status_code == 200, "1000 customers is the maximum and must be accepted."
    r = client.post("/many", json={"customers": []})
    assert r.status_code == 422 and "customers" in r.json()["detail"][0]["loc"], "An empty batch must be rejected: Field(min_length=1)."
    assert client.post("/many", json={"customers": [GOOD] * 1001}).status_code == 422, "More than 1000 customers must be rejected: Field(max_length=1000)."


def test_an_error_inside_a_batch_points_at_the_item(client):
    r = client.post("/many", json={"customers": [GOOD, {**GOOD, "plan": "gold"}]})
    assert r.status_code == 422, "A bad item inside a batch must make the whole request fail with 422."
    assert r.json()["detail"][0]["loc"] == ["body", "customers", 1, "plan"], f"The path must show the item index and the field; got {r.json()['detail'][0]['loc']}."
