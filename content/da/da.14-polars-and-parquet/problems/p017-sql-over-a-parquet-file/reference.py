import duckdb


def sql_totals(path, min_total):
    file_name = path.as_posix()
    query = (
        "SELECT country, SUM(total) AS revenue, COUNT(*) AS orders "
        f"FROM '{file_name}' WHERE total >= {float(min_total)} "
        "GROUP BY country ORDER BY country"
    )
    return duckdb.sql(query).pl()
