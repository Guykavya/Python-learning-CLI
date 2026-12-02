import contextlib
import datetime as dt
import hashlib
import json
import pathlib
import platform
import shutil
import time


def file_sha256(path, n=16):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:n]


class RunHandle:
    def __init__(self, record, folder):
        self.record, self.folder = record, folder

    def log_metric(self, key, value):
        self.record["metrics"][key] = float(value)

    def log_artifact(self, path):
        shutil.copy(path, self.folder / pathlib.Path(path).name)
        self.record["artifacts"].append(pathlib.Path(path).name)


@contextlib.contextmanager
def tracked_run(root, name, params, data_file):
    root = pathlib.Path(root)
    root.mkdir(parents=True, exist_ok=True)
    run_id = f"run{len(list(root.iterdir())) + 1:03d}"
    folder = root / run_id
    folder.mkdir()
    record = {"run_id": run_id, "name": name, "started": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
              "params": params, "metrics": {}, "artifacts": [],
              "data": {"file": str(data_file), "sha256": file_sha256(data_file)},
              "env": {"python": platform.python_version()}}
    t0 = time.time()
    run = RunHandle(record, folder)
    try:
        yield run
        record["status"] = "FINISHED"
    except Exception as e:
        record["status"] = f"FAILED: {e}"
        raise
    finally:
        record["seconds"] = round(time.time() - t0, 2)
        (folder / "run.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
