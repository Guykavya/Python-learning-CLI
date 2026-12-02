import json
import math
import os
import subprocess
import sys
import zlib
from pathlib import Path

import numpy as np
import pytest

from solution import HashingEmbedder, tokenize


def test_shape_unit_length_and_empty_text():
    v = HashingEmbedder(64).embed(["red apple tent", "", "the of and"])
    assert v.shape == (3, 64), "embed must return one row per text and dim columns."
    assert np.linalg.norm(v[0]) == pytest.approx(1.0), "rows are unit vectors."
    assert not v[1].any() and not v[2].any(), "no tokens (or only stop words): a zero row, not nan."


def test_the_exact_hashing_rule():
    text = "tent tent stove"
    expected = np.zeros(32)
    for word, count in {"tent": 2, "stove": 1}.items():
        h = zlib.crc32(word.encode())
        expected[h % 32] += (1 if (h >> 16) & 1 else -1) * (1 + math.log(count))
    expected /= np.linalg.norm(expected)
    np.testing.assert_allclose(HashingEmbedder(32).embed([text])[0], expected, err_msg="slot crc32 % dim, sign from bit 16, weight 1 + log(count), then unit length.")


def test_same_text_same_vector_and_similar_texts_are_closer():
    e = HashingEmbedder(256)
    a, b, c = e.embed(["waterproof tent fly", "the tent fly is waterproof", "gift cards never expire"])
    assert a @ b > 0.99 and abs(a @ c) < 0.3, "the same words (after stop words) give the same direction."


def test_stable_across_processes():
    here = Path(__file__).parent
    code = "import json; from solution import HashingEmbedder; print(json.dumps(HashingEmbedder(64).embed(['red apple tent stove']).tolist()))"
    env = dict(os.environ, PYTHONHASHSEED="12345", PYTHONPATH=str(here))
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=here, env=env, timeout=60)
    assert out.returncode == 0, out.stderr
    other = np.array(json.loads(out.stdout))[0]
    np.testing.assert_allclose(HashingEmbedder(64).embed(["red apple tent stove"])[0], other,
                               err_msg="a different PYTHONHASHSEED gave a different vector: use zlib.crc32, not hash().")
