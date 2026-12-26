import numpy as np
import pandas as pd
import pytest

from hidden_census import data, fetch, score
from hidden_census.methods import BASELINES, simple_rule, steady_growth, straight_line


def toy(total=None, disasters=()):
    known = pd.DataFrame({1000: [100.0, 400.0], 1200: [400.0, 400.0]}, index=["a", "b"])
    d = pd.DataFrame(disasters, columns=["start", "end", "loss", "kind"])
    return data.Task("toy", 1100, known, pd.DataFrame(index=known.index), d, total)


def test_straight_line_and_growth():
    assert straight_line(toy()).tolist() == [250, 400]
    assert steady_growth(toy()).round(6).tolist() == [200, 400]


def test_total_is_met():
    for f in BASELINES.values():
        assert f(toy(total=1000.0)).sum() == pytest.approx(1000)


def test_simple_rule_puts_the_loss_at_the_right_time():
    before, after = toy(disasters=[(1150, np.nan, 0.5, "shock")]), toy(disasters=[(1050, np.nan, 0.5, "shock")])
    # unit b has 400 people at both ends and loses half in between
    assert simple_rule(before)["b"] == pytest.approx(400 * 2**0.5)
    assert simple_rule(after)["b"] == pytest.approx(400 / 2**0.5)


def test_measures():
    truth = pd.Series({"a": 100.0, "b": 300.0})
    region = pd.Series({"a": "x", "b": "y"})
    guess = pd.DataFrame({"people": {"a": 200.0, "b": 200.0}, "low": {"a": 50.0, "b": 100.0}, "high": {"a": 250.0, "b": 250.0}})
    m = score.measures(guess, truth, region)
    assert m["wrong_region"] == pytest.approx(25)  # 50/50 instead of 25/75
    assert m["total_miss"] == pytest.approx(0)
    assert m["typical_miss"] == pytest.approx((100 + 100 / 3) / 2)
    assert m["in_range"] == 50


def test_missing_unit_is_refused():
    with pytest.raises(ValueError):
        score.measures(pd.DataFrame({"people": {"a": 1.0}}), pd.Series({"a": 1.0, "b": 1.0}), pd.Series({"a": "x", "b": "y"}))


def test_no_method_sees_the_hidden_year():
    for c in data.cases():
        for given in (False, True):
            t = data.task(c, given)
            assert c.hidden not in t.known.columns
            assert t.known.notna().all().all() and (t.known > 0).all().all()
            assert t.units.region.notna().all()
            assert (t.total is not None) == given


def test_tables_add_up():
    assert fetch.check() == 0


def test_hyde_covers_every_hidden_year():
    h = pd.read_csv(data.ROOT / "baselines" / "hyde35_regions.csv")
    for c in data.cases():
        if c.country in ("Brabant", "Hainaut"):
            continue  # no map of their old borders yet
        q = h[(h.country == c.country) & (h.hidden == c.hidden)]
        assert set(q.region) == set(data.units(c.country).region.reindex(c.truth.index)), (c.country, c.hidden)


def test_spanish_census_fits_itself():
    d = pd.read_csv(data.DATA / "spain_census_1787_1797.csv")
    assert (d.people_1797 - d.people_1787 == d.printed_difference).all()
    assert d.people_1797.sum() == 10541221


def test_names():
    assert fetch.french_name("VIENNE(HAUTE-)") == "Haute-Vienne"
    assert fetch.french_name("PUY-DE-DOME") == "Puy-de-Dome"
