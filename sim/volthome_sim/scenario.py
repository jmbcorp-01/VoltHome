"""시나리오(가상 제품 구성) 정의와 기본 프리셋."""
from __future__ import annotations

import copy
import json
from dataclasses import dataclass, field

from .models import Battery, ConstantSource, HotWaterTank, Household, PVArray, WindTurbine
from .tariff import Tariff


@dataclass
class Scenario:
    name: str
    description: str = ""
    pv: list = field(default_factory=list)            # list[PVArray]
    wind: list = field(default_factory=list)          # list[WindTurbine]
    micro: list = field(default_factory=list)         # list[ConstantSource]
    battery: Battery = field(default_factory=Battery)
    tank: HotWaterTank = field(default_factory=HotWaterTank)
    household: Household = field(default_factory=Household)
    tariff: Tariff = field(default_factory=Tariff)
    inverter_kw: float = 1.5
    net_metering: bool = False        # 상계거래: 내보낸 전기를 같은 달 사용량에서 차감
    standby_w: float = 0.0            # 장치 자체 대기 소비
    gas_heat_price: float = 95.0      # 온수 열 1kWh 를 가스로 만들 때 비용 (원) [추정]
    capex_won: float = 0.0            # 시스템 정가
    subsidy_won: float = 0.0          # 보조금
    lifetime_years: int = 15


def _south_railing(kwp: float, shading: float = 0.05, pvt: bool = False, name: str = "난간·외벽 패널") -> PVArray:
    return PVArray(name=name, kwp=kwp, tilt_deg=90, azimuth_deg=180, shading=shading, pvt=pvt)


def presets() -> dict[str, Scenario]:
    """문서 05·06 의 제품 구성을 그대로 옮긴 프리셋. 가격은 06 문서의 추정 정가."""
    p: dict[str, Scenario] = {}

    p["apt_start"] = Scenario(
        name="apt_start", description="아파트 1단계 Start: 남향 난간 패널 1kWp",
        pv=[_south_railing(1.0)], inverter_kw=1.0, standby_w=2,
        capex_won=2_000_000, subsidy_won=1_200_000)

    p["apt_core"] = Scenario(
        name="apt_core", description="아파트 2단계 Core: + 본체, ESS 2.5kWh, 절감 제어",
        pv=[_south_railing(1.0)], battery=Battery(2.56), inverter_kw=1.5, standby_w=5,
        household=Household(saving_control=True),
        capex_won=4_500_000, subsidy_won=1_200_000)

    p["apt_plus"] = Scenario(
        name="apt_plus", description="아파트 3단계 Plus: 패널 2kWp, ESS 5kWh",
        pv=[_south_railing(2.0)], battery=Battery(5.12), inverter_kw=1.5, standby_w=5,
        household=Household(saving_control=True),
        capex_won=7_500_000, subsidy_won=1_200_000)

    p["apt_full"] = Scenario(
        name="apt_full", description="아파트 4단계 Full: 남향 고층, PVT 2kWp + 창호 0.6kWp, ESS 5kWh, 탱크 150L, 풍력",
        pv=[_south_railing(2.0, pvt=True), PVArray("창호 반투명 패널", 0.6, 90, 180, shading=0.05)],
        wind=[WindTurbine(site_mean_wind_ms=4.5)],
        micro=[ConstantSource("열전·미세 발전", 5.0)],
        battery=Battery(5.12), tank=HotWaterTank(liters=150), inverter_kw=1.5, standby_w=5,
        household=Household(saving_control=True),
        capex_won=10_500_000, subsidy_won=1_200_000)

    p["apt_full_east_low"] = copy.deepcopy(p["apt_full"])
    p["apt_full_east_low"].name = "apt_full_east_low"
    p["apt_full_east_low"].description = "아파트 4단계 Full: 동향 저층 (그림자 30%, 풍속 2.5m/s)"
    for arr in p["apt_full_east_low"].pv:
        arr.azimuth_deg, arr.shading = 90, 0.30
    p["apt_full_east_low"].wind = [WindTurbine(site_mean_wind_ms=2.5)]

    p["house_3kw"] = Scenario(
        name="house_3kw", description="단독주택: 지붕 태양광 3kWp (보조금 대상), 상계거래",
        pv=[PVArray("지붕 패널", 3.0, tilt_deg=30, azimuth_deg=180)],
        inverter_kw=3.0, net_metering=True, standby_w=2,
        capex_won=4_500_000, subsidy_won=2_580_000)

    p["house_full"] = Scenario(
        name="house_full", description="단독주택: 지붕 3kWp + Core, ESS 5kWh, 탱크 200L, 절감 제어",
        pv=[PVArray("지붕 패널", 3.0, tilt_deg=30, azimuth_deg=180, pvt=True, area_m2=6.0)],
        micro=[ConstantSource("열전·미세 발전", 5.0)],
        battery=Battery(5.12), tank=HotWaterTank(liters=200), inverter_kw=5.0,
        net_metering=True, standby_w=5, household=Household(saving_control=True),
        capex_won=8_500_000, subsidy_won=2_580_000)
    return p


# ---------------------------------------------------------------- JSON 으로 직접 구성
_KINDS = {"pv": PVArray, "wind": WindTurbine, "micro": ConstantSource}


def from_dict(d: dict) -> Scenario:
    """JSON 설정에서 시나리오를 만든다. examples/custom_scenario.json 참고."""
    s = Scenario(name=d.get("name", "custom"), description=d.get("description", ""))
    for key, cls in _KINDS.items():
        setattr(s, key, [cls(**item) for item in d.get(key, [])])
    if "battery" in d:
        s.battery = Battery(**d["battery"])
    if "tank" in d:
        s.tank = HotWaterTank(**d["tank"])
    if "household" in d:
        s.household = Household(**d["household"])
    if "tariff" in d:
        s.tariff = Tariff(**d["tariff"])
    for key in ("inverter_kw", "net_metering", "standby_w", "gas_heat_price",
                "capex_won", "subsidy_won", "lifetime_years"):
        if key in d:
            setattr(s, key, d[key])
    return s


def load_json(path: str) -> Scenario:
    with open(path, encoding="utf-8") as fh:
        return from_dict(json.load(fh))
