import importlib.metadata
import json
import platform

from solution import env_record


def test_python_and_system():
    rec = env_record([])
    assert set(rec) == {"python", "system", "packages"}, f"The record needs exactly the keys python, system and packages; got {sorted(rec)}."
    assert rec["python"] == platform.python_version(), "python must be platform.python_version(), for example '3.14.4'."
    assert rec["system"] == platform.system(), "system must be platform.system(), for example 'Linux'."
    assert rec["packages"] == {}, "With no packages asked for, packages is an empty dict."


def test_installed_versions_come_from_the_metadata():
    rec = env_record(["numpy", "pytest"])
    assert rec["packages"] == {"numpy": importlib.metadata.version("numpy"), "pytest": importlib.metadata.version("pytest")}, \
        "Use importlib.metadata.version(name) for each package and store the string."


def test_missing_package_is_none_not_an_error():
    rec = env_record(["numpy", "no-such-package-zzz", "pytest"])
    assert rec["packages"]["no-such-package-zzz"] is None, "A package that is not installed must map to None (catch importlib.metadata.PackageNotFoundError)."
    assert rec["packages"]["numpy"] is not None, "A missing package must not spoil the others."


def test_order_of_the_request_is_kept():
    rec = env_record(["pytest", "zzz-missing", "numpy"])
    assert list(rec["packages"]) == ["pytest", "zzz-missing", "numpy"], "Keep the packages in the order they were asked for."


def test_json_serialisable_and_accepts_a_tuple():
    rec = env_record(("numpy", "zzz-missing"))
    again = json.loads(json.dumps(rec))
    assert again == rec, "The record goes into run.json: it may hold only strings, None and dicts."
