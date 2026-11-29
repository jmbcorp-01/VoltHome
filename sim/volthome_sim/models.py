"""발전원·저장·열 모델. 모두 1시간 단위, 단위는 kW 와 kWh."""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from .weather import HourWeather


# ---------------------------------------------------------------- 발전원
@dataclass
class PVArray:
    """태양광 패널 묶음 (P 포트 1개에 해당)."""
    name: str
    kwp: float
    tilt_deg: float = 90.0        # 0 = 수평, 90 = 수직(난간·외벽)
    azimuth_deg: float = 180.0    # 나침반 방위: 180 = 남, 90 = 동, 270 = 서
    shading: float = 0.0          # 앞 동·난간 그림자로 잃는 직달 일사 비율 0~1
    pvt: bool = False             # 뒷면 열 회수 (패널 냉각 + 온수용 열)
    area_m2: float | None = None  # 열 회수 면적. 비우면 kWp 로 추정
    performance_ratio: float = 0.82  # 배선·변환·오염 손실 [추정]
    temp_coeff: float = 0.0035       # 셀 온도 1도당 출력 감소

    def poa(self, w: HourWeather) -> float:
        """패널 면에 닿는 일사 (W/m2)."""
        b = math.radians(self.tilt_deg)
        a = math.radians(self.azimuth_deg)
        n_east, n_north, n_up = math.sin(b) * math.sin(a), math.sin(b) * math.cos(a), math.cos(b)
        cos_inc = w.sun_east * n_east + w.sun_north * n_north + w.sun_up * n_up
        direct = w.dni * max(cos_inc, 0.0) * (1.0 - self.shading) if w.sun_up > 0 else 0.0
        diffuse = w.dhi * (1.0 + math.cos(b)) / 2.0
        ground = w.ghi * 0.2 * (1.0 - math.cos(b)) / 2.0
        return direct + diffuse + ground

    def power_kw(self, w: HourWeather) -> float:
        poa = self.poa(w)
        if poa <= 0:
            return 0.0
        heating = 15.0 if self.pvt else 25.0   # PVT 는 패널이 덜 뜨거워진다
        cell_temp = w.temp_c + poa / 1000.0 * heating
        derate = 1.0 - self.temp_coeff * (cell_temp - 25.0)
        return max(0.0, self.kwp * poa / 1000.0 * self.performance_ratio * derate)

    def heat_kw(self, w: HourWeather) -> float:
        """PVT 열 회수량 (kW 열). 일사의 약 25% 를 온수 예열에 쓴다고 가정. [추정]"""
        if not self.pvt:
            return 0.0
        area = self.area_m2 if self.area_m2 is not None else self.kwp / 0.22
        return area * self.poa(w) / 1000.0 * 0.25


@dataclass
class WindTurbine:
    """소형 풍력 (W 포트)."""
    name: str = "wind"
    rotor_diameter_m: float = 1.0
    site_mean_wind_ms: float = 4.0   # 설치 위치의 연평균 풍속. 세대별 편차가 매우 크다
    cp: float = 0.25                 # 소형 터빈의 현실적 효율
    cut_in_ms: float = 2.5
    rated_ms: float = 12.0

    def power_kw(self, w: HourWeather) -> float:
        v = w.wind_ms * self.site_mean_wind_ms
        if v < self.cut_in_ms:
            return 0.0
        v = min(v, self.rated_ms)
        area = math.pi * (self.rotor_diameter_m / 2.0) ** 2
        return 0.5 * 1.2 * area * v ** 3 * self.cp / 1000.0


@dataclass
class ConstantSource:
    """열전·미세 발전처럼 작고 거의 일정한 발전원 (W·μ 포트)."""
    name: str
    watts: float

    def power_kw(self, w: HourWeather) -> float:
        return self.watts / 1000.0


# ---------------------------------------------------------------- 저장
@dataclass
class Battery:
    capacity_kwh: float = 0.0
    max_power_kw: float | None = None    # 비우면 0.5C
    round_trip_eff: float = 0.90
    min_soc: float = 0.10
    soc_kwh: float = field(default=0.0)

    def __post_init__(self) -> None:
        if self.max_power_kw is None:
            self.max_power_kw = 0.5 * self.capacity_kwh
        self.soc_kwh = self.capacity_kwh * 0.5
        self._eff = math.sqrt(self.round_trip_eff)

    def charge(self, kwh_in: float) -> float:
        """버스에서 받을 수 있는 만큼 받고, 실제로 받은 양(버스 기준)을 돌려준다."""
        if self.capacity_kwh <= 0:
            return 0.0
        room = (self.capacity_kwh - self.soc_kwh) / self._eff
        taken = max(0.0, min(kwh_in, self.max_power_kw, room))
        self.soc_kwh += taken * self._eff
        return taken

    def discharge(self, kwh_out: float) -> float:
        """요청량 중 버스로 내보낸 양을 돌려준다."""
        if self.capacity_kwh <= 0:
            return 0.0
        available = max(0.0, self.soc_kwh - self.capacity_kwh * self.min_soc) * self._eff
        given = max(0.0, min(kwh_out, self.max_power_kw, available))
        self.soc_kwh -= given / self._eff
        return given


@dataclass
class HotWaterTank:
    """온수 축열 탱크. 저장량은 kWh(열) 로 관리한다."""
    liters: float = 0.0
    delta_t: float = 45.0             # 급수 대비 사용 가능한 온도차
    loss_per_hour: float = 0.004      # 시간당 열 손실 비율 [추정]
    heater_kw: float = 1.5            # 잉여 전기 히터
    heat_pump_cop: float = 0.0        # 0 이면 히트펌프 없음. 있으면 히터 대신 사용
    stored_kwh: float = field(default=0.0)

    @property
    def capacity_kwh(self) -> float:
        return self.liters * 1.163 * self.delta_t / 1000.0

    def __post_init__(self) -> None:
        self.stored_kwh = self.capacity_kwh * 0.5

    def add_heat(self, kwh_th: float) -> float:
        room = self.capacity_kwh - self.stored_kwh
        taken = max(0.0, min(kwh_th, room))
        self.stored_kwh += taken
        return taken

    def electric_to_heat(self, kwh_el: float) -> tuple[float, float]:
        """잉여 전기를 열로 저장. (사용한 전기, 저장한 열) 을 돌려준다."""
        if self.liters <= 0:
            return 0.0, 0.0
        factor = self.heat_pump_cop if self.heat_pump_cop > 0 else 1.0
        room = self.capacity_kwh - self.stored_kwh
        el = max(0.0, min(kwh_el, self.heater_kw, room / factor))
        self.stored_kwh += el * factor
        return el, el * factor

    def draw(self, kwh_th: float) -> float:
        given = max(0.0, min(kwh_th, self.stored_kwh))
        self.stored_kwh -= given
        return given

    def lose(self) -> float:
        loss = self.stored_kwh * self.loss_per_hour
        self.stored_kwh -= loss
        return loss


# ---------------------------------------------------------------- 소비
# 3인 가구 하루 전기 사용 모양 (합계 1.0). 저녁 피크가 크다. [추정]
_LOAD_SHAPE = [0.022, 0.020, 0.019, 0.019, 0.020, 0.024, 0.040, 0.052, 0.045, 0.034, 0.032, 0.032,
               0.034, 0.032, 0.031, 0.032, 0.036, 0.052, 0.072, 0.082, 0.080, 0.070, 0.054, 0.036]
_LOAD_SEASON = [1.08, 1.05, 0.95, 0.90, 0.90, 0.98, 1.18, 1.25, 1.00, 0.90, 0.93, 1.05]
# 온수 사용 모양 (아침·저녁)
_HOT_WATER_SHAPE = [0.0, 0.0, 0.0, 0.0, 0.0, 0.02, 0.10, 0.14, 0.08, 0.03, 0.02, 0.02,
                    0.03, 0.02, 0.02, 0.02, 0.02, 0.04, 0.07, 0.10, 0.12, 0.10, 0.04, 0.01]


@dataclass
class Household:
    daily_kwh: float = 10.0              # 연평균 하루 전기 사용량
    hot_water_kwh_th: float = 6.0        # 하루 온수 열 수요 (3인) [추정]
    saving_control: bool = False         # 대기전력 차단 + 부하 시간 이동
    standby_cut_kwh: float = 0.7         # 절감 제어가 줄이는 하루 대기전력 [추정]
    shiftable_kwh: float = 1.5           # 낮으로 옮길 수 있는 하루 부하 (세탁·건조 등) [추정]

    def __post_init__(self) -> None:
        s = sum(_LOAD_SHAPE)
        self._shape = [x / s for x in _LOAD_SHAPE]
        season_mean = sum(m * d for m, d in zip(_LOAD_SEASON, [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])) / 365.0
        self._season = [m / season_mean for m in _LOAD_SEASON]
        hs = sum(_HOT_WATER_SHAPE)
        self._hw = [x / hs for x in _HOT_WATER_SHAPE]

    def baseline_kw(self, month: int, hour: int, noise: float = 1.0) -> float:
        """장치가 없을 때의 소비."""
        return self.daily_kwh * self._season[month] * self._shape[hour] * noise

    def load_kw(self, month: int, hour: int, noise: float = 1.0) -> float:
        """절감 제어를 반영한 소비."""
        base = self.baseline_kw(month, hour, noise)
        if not self.saving_control:
            return base
        load = base - self.standby_cut_kwh / 24.0
        # 저녁(18~22시) 부하 일부를 발전 시간(11~15시)으로 이동
        if 18 <= hour <= 22:
            load -= self.shiftable_kwh / 5.0
        elif 11 <= hour <= 15:
            load += self.shiftable_kwh / 5.0
        return max(0.05, load)

    def hot_water_kw(self, hour: int) -> float:
        return self.hot_water_kwh_th * self._hw[hour]
