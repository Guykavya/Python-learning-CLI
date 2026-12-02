import json
from dataclasses import dataclass

ALIASES = ("latest", "stable", "default")
REQUIRED = ("price_in_per_m", "price_out_per_m", "ttft_s", "tokens_per_s")


@dataclass(frozen=True)
class ModelSpec:
    name: str                 # e.g. "kestrel-chat"
    version: str              # e.g. "2025-01-15". ALWAYS an exact version.
    price_in_per_m: float     # dollars per million input tokens (illustrative)
    price_out_per_m: float
    ttft_s: float             # time to first token
    tokens_per_s: float
    behaviour: str = "v1"

    @property
    def id(self) -> str:
        return f"{self.name}@{self.version}"


def _no_duplicates(pairs):
    seen = {}
    for key, value in pairs:
        if key in seen:
            raise ValueError(f"{key!r}: listed twice in the registry")
        seen[key] = value
    return seen


def load_registry(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f, object_pairs_hook=_no_duplicates)
    registry = {}
    for model_id, row in data["models"].items():
        name, _, version = model_id.partition("@")
        if not name or not version or version.lower() in ALIASES:
            raise ValueError(f"{model_id!r}: pin an exact version, not an alias")
        for field in REQUIRED:
            if field not in row:
                raise ValueError(f"{model_id!r}: missing {field}")
        values = {field: float(row[field]) for field in REQUIRED}
        if values["price_in_per_m"] < 0 or values["price_out_per_m"] < 0:
            raise ValueError(f"{model_id!r}: a price must not be negative (price_in_per_m / price_out_per_m)")
        if values["tokens_per_s"] <= 0:
            raise ValueError(f"{model_id!r}: tokens_per_s must be above 0")
        registry[model_id] = ModelSpec(name, version, values["price_in_per_m"], values["price_out_per_m"], values["ttft_s"], values["tokens_per_s"],
                                       row.get("behaviour", "v1"))
    return registry
