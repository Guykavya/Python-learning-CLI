import polars as pl


def build_dataset(csv_text, out_dir):
    """Clean the CSV text, write Parquet partitioned by month to out_dir, return the cleaned DataFrame."""
    return pl.DataFrame()


def summary(out_dir):
    """Lazy query over the dataset: month, shop, revenue, orders (month != 'unknown'), sorted."""
    return pl.DataFrame()
