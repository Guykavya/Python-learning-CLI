import base64
import hashlib
import io
import zipfile


def make_wheel(files, name, version):
    """files: {path in the wheel: text}. Return the bytes of a wheel (a zip with a dist-info folder)."""
    # TODO: 1) contents = {path: bytes}   2) add dist-info/METADATA and dist-info/WHEEL
    #       3) RECORD last: one line per file "path,sha256=<urlsafe b64 no padding>,<size>", then "dist-info/RECORD,,"
    #       4) write contents to a ZipFile in io.BytesIO and return getvalue()
    return b""
