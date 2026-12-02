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


def load_registry(path):
    """Read the JSON registry at `path` and return {model_id: ModelSpec} in file order. See problem.md for the rules."""
    raise NotImplementedError
