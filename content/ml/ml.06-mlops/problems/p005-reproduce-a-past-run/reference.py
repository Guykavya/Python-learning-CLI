import hashlib
import json
import pathlib


def file_sha256(path, n=16):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:n]


def reproduce(root, run_id, data_path, run_experiment):
    """Refit from the stored record. Returns {metric: (recorded, new, same)}; ValueError if the data changed."""
    rec = json.loads((pathlib.Path(root) / run_id / "run.json").read_text(encoding="utf-8"))
    now = file_sha256(data_path)
    if now != rec["data"]["sha256"]:
        raise ValueError(f"data changed since {run_id}: recorded {rec['data']['sha256']}, now {now}")
    _, metrics = run_experiment(rec["params"], data_path)
    return {k: (rec["metrics"][k], metrics[k], rec["metrics"][k] == metrics[k]) for k in rec["metrics"]}
