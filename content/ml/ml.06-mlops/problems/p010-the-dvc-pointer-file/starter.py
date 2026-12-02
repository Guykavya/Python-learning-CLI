import hashlib
import pathlib

import yaml


def write_pointer(path):
    """Write path + '.dvc' in DVC's format and return its Path."""
    return pathlib.Path(str(path) + ".dvc")


def read_pointer(dvc_file):
    """Return {'md5': ..., 'size': int, 'path': ...} from a pointer file."""
    return {}
