"""검증 엔진 자체의 검증. 실행: cd sim && python -m pytest -q"""
import math

import pytest

from volthome_sim import ems, engine, scenario
from volthome_sim.models import Battery, HotWaterTank, PVArray
from volthome_sim.tariff import Tariff
from volthome_sim.weather import generate_year


@pytest.fixture(scope="module")
def weather():
    return generate_year(1)


@pytest.fixture(scope="module")
def results(weather):
    return {name: engine.run(sc, seed=1, weather=weather) for name, sc in scenario.presets().items()}


def annual_yield(weather, tilt, azimuth):
    arr = PVArray("ref", 1.0, tilt, azimuth)
    return sum(arr.power_kw(h) for h in weather)


def test_weather_is_one_year_and_deterministic(weather):
    assert len(weather) == 8760
    again = generate_year(1)
    assert [h.dni for h in again[:500]] == [h.dni for h in weather[:500]]


def test_reference_yield(weather):
    """남향 30도 경사 1kWp 의 연 발전량이 국내 통상값(약 1,300kWh) 근처여야 한다."""
    assert 1230 <= annual_yield(weather, 30, 180) <= 1370


def test_vertical_south_is_about_two_thirds_of_optimal(weather):
    ratio = annual_yield(weather, 90, 180) / annual_yield(weather, 30, 180)
    assert 0.60 <= ratio <= 0.75


def test_east_and_west_walls_yield_less_than_south(weather):
    south = annual_yield(weather, 90, 180)
    assert annual_yield(weather, 90, 90) < south
    assert annual_yield(weather, 90, 270) < south


def test_no_generation_at_night(weather):
    arr = PVArray("ref", 1.0, 90, 180)
    night = [h for h in weather if h.hour in (0, 1, 2, 3)]
    assert all(arr.power_kw(h) == 0 for h in night)


def test_energy_balance_holds_for_every_preset(results):
    for r in results.values():
        assert abs(r.balance_error()) < 1e-6, r.scenario


def test_generation_is_fully_accounted_for(results):
    for r in results.values():
        used = r.direct_use + r.battery_in + r.to_heat_el + r.export + r.curtailed
        assert used == pytest.approx(r.generation, rel=1e-9), r.scenario


def test_load_is_fully_served(results):
    for r in results.values():
        assert r.direct_use + r.battery_out + r.grid_import == pytest.approx(r.load, rel=1e-9), r.scenario


def test_battery_losses_match_round_trip_efficiency(results):
    r = results["apt_plus"]
    eff = math.sqrt(0.90)
    assert r.battery_in * eff - r.battery_out / eff == pytest.approx(r.battery_soc_change, abs=1e-6)


def test_baseline_load_is_about_10_kwh_per_day(results):
    for r in results.values():
        assert 9.5 <= r.baseline_load / 365 <= 10.5


def test_stages_increase_self_sufficiency(results):
    order = ["apt_start", "apt_core", "apt_plus", "apt_full"]
    values = [results[n].self_sufficiency for n in order]
    assert values == sorted(values)


def test_bad_site_is_worse_than_good_site(results):
    assert results["apt_full_east_low"].self_sufficiency < results["apt_full"].self_sufficiency


def test_bill_never_increases(results):
    for r in results.values():
        assert r.bill_after <= r.bill_before


def test_battery_stays_within_limits():
    b = Battery(5.0)
    for _ in range(50):
        b.charge(10.0)
    assert b.soc_kwh <= 5.0 + 1e-9
    for _ in range(50):
        b.discharge(10.0)
    assert b.soc_kwh >= 0.5 - 1e-9


def test_ems_priority_surplus_goes_battery_then_heat_then_export():
    b, t = Battery(2.0, max_power_kw=1.0), HotWaterTank(liters=100, heater_kw=0.5)
    b.soc_kwh, t.stored_kwh = 1.0, 0.0
    f = ems.decide(3.0, 0.5, b, t, inverter_kw=5.0, can_export=True)
    assert f.direct_use == pytest.approx(0.5)
    assert f.to_battery == pytest.approx(1.0)      # 배터리 출력 한도
    assert f.to_heat_el == pytest.approx(0.5)      # 히터 한도
    assert f.export == pytest.approx(1.0)
    assert f.grid_import == 0


def test_ems_shortfall_uses_battery_before_grid():
    b, t = Battery(2.0, max_power_kw=1.0), HotWaterTank()
    b.soc_kwh = 2.0
    f = ems.decide(0.0, 1.5, b, t, inverter_kw=5.0, can_export=True)
    assert f.from_battery == pytest.approx(1.0)
    assert f.grid_import == pytest.approx(0.5)


def test_tariff_tiers():
    t = Tariff(adders_per_kwh=0.0, vat=0.0, fund=0.0)
    assert t.monthly_bill(0, 100) == pytest.approx(910 + 100 * 120.0)
    assert t.monthly_bill(0, 300) == pytest.approx(1600 + 200 * 120.0 + 100 * 214.6)
    assert t.monthly_bill(7, 300) == pytest.approx(910 + 300 * 120.0)   # 8월은 1구간이 300kWh 까지


def test_custom_json_scenario_runs(weather):
    sc = scenario.load_json("examples/custom_scenario.json")
    r = engine.run(sc, weather=weather)
    assert r.generation > 0 and abs(r.balance_error()) < 1e-6
