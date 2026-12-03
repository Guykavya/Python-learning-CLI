def pyo3_signature(name, hints, ret):
    """Return 'fn NAME(p: T, ...) -> PyResult<R>' for Python hints; ValueError for an unknown hint."""
    # TODO: a recursive helper that converts one hint, with a flag for owned String vs &str
    return ""
