import polars as pl

from solution import write_partitioned


def frame():
    return pl.DataFrame(
        {
            "country": ["DE", "FR", "DE", "ES", "FR", "DE"],
            "order_id": [1, 2, 3, 4, 5, 6],
            "total": [10.0, 5.0, 20.0, 7.5, 1.0, 2.0],
        }
    )


def test_one_folder_per_value(tmp_path):
    root = tmp_path / "ds"
    write_partitioned(frame(), root, "country")
    assert root.is_dir(), "root must be a folder: pass partition_by to write_parquet and give it the folder path."
    assert sorted(p.name for p in root.iterdir()) == ["country=DE", "country=ES", "country=FR"], (
        "Expected one folder per country named column=value: country=DE, country=ES, country=FR."
    )


def test_folders_hold_only_their_rows(tmp_path):
    root = tmp_path / "ds"
    write_partitioned(frame(), root, "country")
    for folder in root.iterdir():
        value = folder.name.split("=", 1)[1]
        files = list(folder.glob("*.parquet"))
        assert files, "The folder %s has no .parquet file." % folder.name
        part = pl.concat([pl.read_parquet(f) for f in files])
        assert set(part["country"].to_list()) == {value}, "Folder %s holds rows of another country." % folder.name


def test_filtered_read_back(tmp_path):
    root = tmp_path / "ds"
    write_partitioned(frame(), root, "country")
    got = pl.scan_parquet(root).filter(pl.col("country") == "DE").collect()
    assert sorted(got["order_id"].to_list()) == [1, 3, 6], "Reading back with country == 'DE' must give orders 1, 3, 6."


def test_no_rows_lost(tmp_path):
    root = tmp_path / "ds"
    write_partitioned(frame(), root, "country")
    back = pl.scan_parquet(root).collect()
    assert back.height == 6 and sorted(back["order_id"].to_list()) == [1, 2, 3, 4, 5, 6], "All six rows must be in the dataset."
    assert abs(back["total"].sum() - 45.5) < 1e-9, "The totals must be unchanged."


def test_partition_by_another_column(tmp_path):
    root = tmp_path / "ds2"
    df = pl.DataFrame({"k": ["x", "y", "x"], "v": [1, 2, 3]})
    write_partitioned(df, root, "k")
    assert sorted(p.name for p in root.iterdir()) == ["k=x", "k=y"], "The column name comes from the argument: do not hard-code 'country'."
