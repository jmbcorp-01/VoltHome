"""에너지 관리 로직 (EMS).

이 파일의 decide() 는 순수 함수다. 하드웨어에 의존하지 않으므로
나중에 펌웨어의 에너지 관리 모듈과 같은 규칙으로 옮겨 쓸 수 있다.

우선순위 (제품 기획서 4.2절)
  전기를 쓸 때: 발전 전력 -> ESS -> 계통 구매
  전기가 남을 때: 가정 부하 -> ESS 충전 -> 축열 -> 계통 판매
"""
from __future__ import annotations

from dataclasses import dataclass

from .models import Battery, HotWaterTank


@dataclass
class Flows:
    """1시간 동안의 에너지 흐름 (kWh)."""
    generation: float = 0.0
    load: float = 0.0
    direct_use: float = 0.0       # 발전 -> 부하
    to_battery: float = 0.0
    from_battery: float = 0.0
    to_heat_el: float = 0.0       # 축열에 쓴 전기
    export: float = 0.0           # 계통으로 내보낸 양
    curtailed: float = 0.0        # 쓸 곳이 없어 버린 양
    grid_import: float = 0.0


def decide(generation_kwh: float, load_kwh: float, battery: Battery, tank: HotWaterTank,
           inverter_kw: float, can_export: bool) -> Flows:
    """1시간의 발전량과 소비량을 받아 흐름을 결정한다."""
    f = Flows(generation=generation_kwh, load=load_kwh)

    # 인버터가 한 시간에 AC 로 넘길 수 있는 양
    ac_budget = inverter_kw

    f.direct_use = min(generation_kwh, load_kwh, ac_budget)
    ac_budget -= f.direct_use
    surplus = generation_kwh - f.direct_use
    shortfall = load_kwh - f.direct_use

    if shortfall > 0:
        f.from_battery = battery.discharge(min(shortfall, ac_budget))
        ac_budget -= f.from_battery
        f.grid_import = shortfall - f.from_battery

    if surplus > 0:
        f.to_battery = battery.charge(surplus)
        surplus -= f.to_battery
        f.to_heat_el, _ = tank.electric_to_heat(surplus)
        surplus -= f.to_heat_el
        if can_export:
            f.export = min(surplus, ac_budget)
            surplus -= f.export
        f.curtailed = surplus

    return f
