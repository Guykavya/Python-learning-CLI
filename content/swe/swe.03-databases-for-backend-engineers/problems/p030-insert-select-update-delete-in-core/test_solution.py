import pytest
from sqlalchemy import create_engine, select

from solution import add_many, by_city, customers, metadata, remove, rename


@pytest.fixture
def engine():
    e = create_engine("sqlite://")
    metadata.create_all(e)
    return e


def names(engine):
    with engine.connect() as conn:
        return sorted(r[0] for r in conn.execute(select(customers.c.name)))


def test_add_many_and_by_city(engine):
    n = add_many(engine, [{"name": "Ravi", "city": "Pune"}, {"name": "Asha", "city": "Pune"}, {"name": "Meena", "city": "Goa"}])
    assert n == 3, f"add_many must return the number of rows inserted (3); got {n!r}."
    assert by_city(engine, "Pune") == ["Asha", "Ravi"], "Names of that city only, sorted."
    assert by_city(engine, "Goa") == ["Meena"] and by_city(engine, "Nowhere") == [], "by_city must return only the names of that city, and [] for a city nobody lives in."


def test_add_many_commits(engine, tmp_path):
    e = create_engine(f"sqlite:///{tmp_path / 'c.db'}")
    metadata.create_all(e)
    add_many(e, [{"name": "A", "city": "X"}])
    e2 = create_engine(f"sqlite:///{tmp_path / 'c.db'}")
    assert names(e2) == ["A"], "Writes must be committed: use engine.begin()."


def test_empty_list(engine):
    assert add_many(engine, []) == 0, "An empty list inserts nothing and must return 0 without an error."
    assert names(engine) == [], "Nothing may be stored when the list is empty."


def test_add_many_is_all_or_nothing(engine):
    with pytest.raises(Exception):
        add_many(engine, [{"name": "Good", "city": "X"}, {"name": None, "city": "X"}])
    assert names(engine) == [], "A failing row must roll back the whole batch."


def test_rename_and_remove_return_counts(engine):
    add_many(engine, [{"name": "Asha", "city": "Pune"}])
    assert rename(engine, 1, "Asha K.") == 1 and names(engine) == ["Asha K."], "rename must return the number of rows changed (1) and really change the name."
    assert rename(engine, 99, "Nobody") == 0, "Renaming an id that does not exist must return 0."
    assert remove(engine, 99) == 0 and names(engine) == ["Asha K."], "Removing an id that does not exist must return 0 and delete nothing."
    assert remove(engine, 1) == 1 and names(engine) == [], "remove must return 1 for the deleted row and the table must then be empty."


def test_city_may_be_missing(engine):
    add_many(engine, [{"name": "NoCity"}])
    assert names(engine) == ["NoCity"] and by_city(engine, "Pune") == [], "A customer without a city must be stored (city is nullable) and never match a city search."
