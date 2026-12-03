import polars as pl
import pytest

from solution import row_group_info


def write(tmp_path, ids, size, name="d.parquet"):
    df = pl.DataFrame({"id": ids, "tag": ["t%d" % (i % 3) for i in ids]})
    path = tmp_path / name
    df.write_parquet(path, row_group_size=size)
    return path


def slow_version(ids, size):
    return [(len(ids[i:i + size]), min(ids[i:i + size]), max(ids[i:i + size])) for i in range(0, len(ids), size)]


def test_sorted_ids(tmp_path):
    ids = list(range(100))
    got = row_group_info(write(tmp_path, ids, 25), "id")
    assert got == [(25, 0, 24), (25, 25, 49), (25, 50, 74), (25, 75, 99)], (
        "Expected 4 groups of 25 rows with disjoint ranges (0-24, 25-49, ...). Use read_metadata and chunk.statistics.min/max."
    )


def test_uneven_last_group(tmp_path):
    ids = list(range(100))
    got = row_group_info(write(tmp_path, ids, 30), "id")
    assert got == slow_version(ids, 30), "With row_group_size=30 the last group has only 10 rows: take the rows from group.num_rows."
    assert got[-1] == (10, 90, 99), "The last group holds ids 90..99."


def test_shuffled_ids_have_overlapping_ranges(tmp_path):
    ids = [(i * 37) % 100 for i in range(100)]
    got = row_group_info(write(tmp_path, ids, 30), "id")
    assert got == slow_version(ids, 30), "Each tuple is (rows, min, max) of THAT group in file order, not of the whole column."
    spans = [hi - lo for _, lo, hi in got[:3]]
    assert all(s > 50 for s in spans), "Shuffled data: every group spans most of the range, so min/max cannot skip groups."


def test_other_column_is_found_by_name(tmp_path):
    path = write(tmp_path, list(range(10)), 5)
    got = row_group_info(path, "tag")
    assert got == [(5, "t0", "t2"), (5, "t0", "t2")], (
        "Look the column up by name (chunk.path_in_schema), not by position 0: tag is the second column."
    )


def test_does_not_need_the_data_pages(tmp_path):
    path = write(tmp_path, list(range(100)), 25)
    raw = bytearray(path.read_bytes())
    for i in range(4, 30):
        raw[i] = 0
    bad = tmp_path / "bad.parquet"
    bad.write_bytes(bytes(raw))
    with pytest.raises(Exception):
        pl.read_parquet(bad)
    got = row_group_info(bad, "id")
    assert [g[0] for g in got] == [25, 25, 25, 25], "The statistics live in the footer: read them from the metadata, not from the data."
