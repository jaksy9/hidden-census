"""The comparison at the end of research/atlas/all.sh must notice what can go wrong in a run. The numbers here are made up."""
from pathlib import Path
import pandas as pd, pytest

@pytest.fixture
def faults(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "research/atlas"))
    import same_as_before
    return lambda new, old, **k: same_as_before.faults(new, old, ["region", "year"], ["people", "hyde"], "test", **k)

def table():
    return pd.DataFrame({"region": ["A", "A", "B"], "year": [1500, 1600, 1500], "people": [1000., 2000., 50.], "hyde": [900., 0., 40.], "evidence": ["count", "guess", "count"]})

def test_the_same_table_has_no_faults(faults):
    assert faults(table(), table()) == []
    assert faults(table().sample(frac=1, random_state=1), table()) == []

@pytest.mark.parametrize("column, value", [("people", 1020.), ("people", 1000.1), ("people", float("nan")), ("hyde", 950.), ("evidence", "guess"), ("evidence", None), ("region", "C"), ("year", 1600)])
def test_one_changed_cell_is_a_fault(faults, column, value):
    new = table(); new.loc[0, column] = value
    assert faults(new, table()) and faults(table(), new)

def test_missing_double_and_no_rows_are_faults(faults):
    t = table()
    for new in (t[:2], t[:0], pd.concat([t, t[:1]]), t.drop(columns="hyde"), t.assign(more=1)):
        assert faults(new, t) and faults(t, new)

def test_a_number_from_nothing_is_a_fault(faults):
    new = table(); new.loc[1, "hyde"] = 5.
    assert faults(new, table())

def test_one_person_is_rounding_only_in_tables_of_whole_people(faults, capsys):
    new = table(); new.loc[2, "people"] = 51.
    assert faults(new, table()) and faults(new, table(), whole=True) == []
    assert "1 numbers with one person more or less" in capsys.readouterr().out
    new.loc[2, "people"] = 52.
    assert faults(new, table(), whole=True)
