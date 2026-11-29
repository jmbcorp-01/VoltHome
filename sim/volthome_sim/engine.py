"""시뮬레이션 엔진: 시나리오를 1년(8,760시간) 동안 돌려 결과를 집계한다."""
from __future__ import annotations

import copy
import random
from dataclasses import dataclass, field

from . import ems
from .scenario import Scenario
from .weather import HourWeather, generate_year


@dataclass
class Result:
    scenario: str
    description: str
    # 전기 (kWh/년)
    baseline_load: float = 0.0        # 장치가 없을 때의 소비
    load: float = 0.0                 # 절감 제어 후 소비 (장치 대기전력 포함)
    generation: float = 0.0
    generation_by_source: dict = field(default_factory=dict)
    direct_use: float = 0.0
    battery_out: float = 0.0
    battery_in: float = 0.0
    to_heat_el: float = 0.0
    export: float = 0.0
    curtailed: float = 0.0
    grid_import: float = 0.0
    battery_soc_change: float = 0.0
    # 열 (kWh열/년)
    hot_water_demand: float = 0.0
    hot_water_from_tank: float = 0.0
    pvt_heat_stored: float = 0.0
    # 돈 (원/년)
    bill_before: float = 0.0
    bill_after: float = 0.0
    heat_saving: float = 0.0
    capex: float = 0.0
    subsidy: float = 0.0
    lifetime_years: int = 15
    monthly: list = field(default_factory=list)   # 월별 요약
    hourly: list = field(default_factory=list)    # 시간별 기록 (keep_hourly=True 일 때)

    # ---- 파생 지표
    @property
    def self_sufficiency(self) -> float:
        """자급률: 원래 쓰던 전기 중 계통에서 사지 않게 된 비율."""
        return 1.0 - self.grid_import / self.baseline_load if self.baseline_load else 0.0

    @property
    def net_self_sufficiency(self) -> float:
        """상계 후 자급률: 내보낸 전기를 구매량에서 뺀 기준 (상계거래 가구)."""
        net = max(0.0, self.grid_import - self.export)
        return 1.0 - net / self.baseline_load if self.baseline_load else 0.0

    @property
    def self_consumption(self) -> float:
        """자가 소비율: 발전한 전기 중 집에서 쓴 비율."""
        used = self.generation - self.export - self.curtailed
        return used / self.generation if self.generation else 0.0

    @property
    def annual_saving(self) -> float:
        return self.bill_before - self.bill_after + self.heat_saving

    @property
    def net_cost(self) -> float:
        return self.capex - self.subsidy

    @property
    def payback_years(self) -> float:
        return self.net_cost / self.annual_saving if self.annual_saving > 0 else float("inf")

    @property
    def energy_cost_per_kwh(self) -> float:
        """에너지 단가: 정가 / 수명 동안 대체한 에너지 (전기 + 전기 환산 열 제외, 전기만)."""
        replaced = (self.baseline_load - self.grid_import) * self.lifetime_years
        return self.capex / replaced if replaced > 0 else float("inf")

    def balance_error(self) -> float:
        """에너지 보존 검사: 0 에 가까워야 한다 (kWh)."""
        supply = self.generation + self.grid_import + self.battery_out
        use = self.load + self.battery_in + self.to_heat_el + self.export + self.curtailed
        return supply - use


def run(scenario: Scenario, seed: int = 1, weather: list[HourWeather] | None = None,
        keep_hourly: bool = False) -> Result:
    sc = copy.deepcopy(scenario)          # 배터리·탱크 상태를 바꾸므로 사본으로 실행
    weather = weather if weather is not None else generate_year(seed)
    rng = random.Random(seed + 1000)
    r = Result(scenario=sc.name, description=sc.description, capex=sc.capex_won,
               subsidy=sc.subsidy_won, lifetime_years=sc.lifetime_years)
    sources = [("pv", a) for a in sc.pv] + [("wind", t) for t in sc.wind] + [("micro", m) for m in sc.micro]
    for _, src in sources:
        r.generation_by_source[src.name] = 0.0

    soc_start = sc.battery.soc_kwh
    month_import = [0.0] * 12
    month_export = [0.0] * 12
    month_base = [0.0] * 12
    month_gen = [0.0] * 12
    month_load = [0.0] * 12

    for w in weather:
        noise = max(0.5, rng.gauss(1.0, 0.15))
        base = sc.household.baseline_kw(w.month, w.hour, noise)
        load = sc.household.load_kw(w.month, w.hour, noise) + sc.standby_w / 1000.0

        gen = 0.0
        for _, src in sources:
            p = src.power_kw(w)
            r.generation_by_source[src.name] += p
            gen += p

        # 열: PVT 회수열 저장 -> 온수 사용 -> 손실
        pvt_heat = sum(a.heat_kw(w) for a in sc.pv)
        r.pvt_heat_stored += sc.tank.add_heat(pvt_heat)
        hw = sc.household.hot_water_kw(w.hour)
        r.hot_water_demand += hw
        r.hot_water_from_tank += sc.tank.draw(hw)

        f = ems.decide(gen, load, sc.battery, sc.tank, sc.inverter_kw,
                       can_export=True)
        sc.tank.lose()

        r.baseline_load += base
        r.load += load
        r.generation += gen
        r.direct_use += f.direct_use
        r.battery_in += f.to_battery
        r.battery_out += f.from_battery
        r.to_heat_el += f.to_heat_el
        r.export += f.export
        r.curtailed += f.curtailed
        r.grid_import += f.grid_import
        month_import[w.month] += f.grid_import
        month_export[w.month] += f.export
        month_base[w.month] += base
        month_gen[w.month] += gen
        month_load[w.month] += load
        if keep_hourly:
            r.hourly.append({
                "day": w.day_of_year, "hour": w.hour, "generation_kwh": round(gen, 4),
                "load_kwh": round(load, 4), "battery_in_kwh": round(f.to_battery, 4),
                "battery_out_kwh": round(f.from_battery, 4), "heat_el_kwh": round(f.to_heat_el, 4),
                "export_kwh": round(f.export, 4), "import_kwh": round(f.grid_import, 4),
                "battery_soc_kwh": round(sc.battery.soc_kwh, 4), "tank_kwh_th": round(sc.tank.stored_kwh, 4),
            })

    # 배터리는 손실이 있으므로 보존 검사에서는 (충전 - 방전) 을 손실 + 잔량 변화로 본다
    r.battery_soc_change = sc.battery.soc_kwh - soc_start

    # 요금: 장치가 없을 때 vs 있을 때
    carry = 0.0
    for m in range(12):
        r.bill_before += sc.tariff.monthly_bill(m, month_base[m])
        if sc.net_metering:
            billed = month_import[m] - month_export[m] - carry
            carry = max(0.0, -billed)        # 남은 잉여는 다음 달로 이월
            billed = max(0.0, billed)
        else:
            billed = month_import[m]          # 상계가 없으면 내보낸 전기는 보상받지 못한다
        r.bill_after += sc.tariff.monthly_bill(m, billed)
        r.monthly.append({"month": m + 1, "baseline_kwh": month_base[m], "load_kwh": month_load[m],
                          "generation_kwh": month_gen[m], "import_kwh": month_import[m],
                          "export_kwh": month_export[m], "billed_kwh": billed})
    r.heat_saving = r.hot_water_from_tank * sc.gas_heat_price
    return r
