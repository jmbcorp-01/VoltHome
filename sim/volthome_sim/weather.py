"""합성 날씨 모델 (서울 기준).

실측 기상 데이터가 아니라, 태양 위치 계산과 월별 평균값으로 만든 합성 1년치다.
같은 seed 는 항상 같은 날씨를 만든다. 수치는 추정이며 실측 데이터로 교체할 수 있다.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass

LATITUDE_DEG = 37.5          # 서울
SOLAR_TIME_OFFSET_H = -0.53  # 표준시(동경 135도)와 서울(동경 127도)의 차이
DAYS_IN_MONTH = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]

# 월별 맑음 비율(일조율 근사), 평균 기온(도C), 풍속 계절 계수. [추정]
CLEAR_FRACTION = [0.55, 0.57, 0.56, 0.57, 0.57, 0.47, 0.30, 0.40, 0.52, 0.60, 0.52, 0.52]
MEAN_TEMP_C = [-2.0, 1.0, 6.0, 13.0, 18.0, 22.0, 25.0, 26.0, 21.0, 15.0, 7.0, 0.0]
WIND_SEASON = [1.15, 1.15, 1.20, 1.15, 1.00, 0.85, 0.85, 0.85, 0.85, 0.90, 1.00, 1.10]

# 최적 경사(남향 30도) 연 발전량이 약 1,300kWh/kWp 가 되도록 맞춘 보정 계수.
# tests/test_engine.py 의 test_reference_yield 가 이 값을 검증한다.
IRRADIANCE_CAL = 1.03


@dataclass
class HourWeather:
    month: int            # 0~11
    day_of_year: int      # 1~365
    hour: int             # 0~23
    dni: float            # 직달 일사 W/m2
    dhi: float            # 산란 일사 W/m2
    ghi: float            # 수평면 전일사 W/m2
    sun_east: float       # 태양 방향 단위벡터 (동, 북, 위)
    sun_north: float
    sun_up: float
    temp_c: float
    wind_ms: float        # 기준 풍속 1.0 일 때의 상대 풍속 (사이트 평균 풍속을 곱해 사용)


def _sun_vector(day_of_year: int, clock_hour: float) -> tuple[float, float, float]:
    lat = math.radians(LATITUDE_DEG)
    decl = math.radians(23.45) * math.sin(math.radians(360.0 * (284 + day_of_year) / 365.0))
    solar_hour = clock_hour + SOLAR_TIME_OFFSET_H
    h = math.radians(15.0 * (solar_hour - 12.0))
    east = -math.cos(decl) * math.sin(h)
    north = math.cos(lat) * math.sin(decl) - math.sin(lat) * math.cos(decl) * math.cos(h)
    up = math.sin(lat) * math.sin(decl) + math.cos(lat) * math.cos(decl) * math.cos(h)
    return east, north, up


def _clear_sky(sin_el: float) -> tuple[float, float]:
    """맑은 날 직달·산란 일사 (W/m2)."""
    if sin_el <= 0.01:
        return 0.0, 0.0
    el_deg = math.degrees(math.asin(sin_el))
    air_mass = 1.0 / (sin_el + 0.50572 * (el_deg + 6.07995) ** -1.6364)
    dni = 1361.0 * 0.7 ** (air_mass ** 0.678)
    dhi = 0.10 * 1361.0 * sin_el
    return dni, dhi


def generate_year(seed: int = 1) -> list[HourWeather]:
    """8,760시간의 합성 날씨를 만든다."""
    rng = random.Random(seed)
    hours: list[HourWeather] = []
    day_of_year = 0
    for month, ndays in enumerate(DAYS_IN_MONTH):
        mean_clear = CLEAR_FRACTION[month]
        for _ in range(ndays):
            day_of_year += 1
            # 하루의 맑음 정도: 맑은 날과 흐린 날이 섞이도록 베타 분포 사용
            a = 1.2 * mean_clear / (1.0 - mean_clear) if mean_clear < 1 else 5.0
            clear = min(1.0, max(0.02, rng.betavariate(max(a, 0.3), 1.2)))
            day_temp_shift = rng.gauss(0.0, 2.5)
            day_wind = max(0.2, rng.weibullvariate(1.128, 2.0))  # 평균 약 1.0
            for hour in range(24):
                east, north, up = _sun_vector(day_of_year, hour + 0.5)
                dni_c, dhi_c = _clear_sky(up)
                ghi_c = dni_c * max(up, 0.0) + dhi_c
                dni = dni_c * clear * IRRADIANCE_CAL
                dhi = (dhi_c * clear + (1.0 - clear) * 0.35 * ghi_c) * IRRADIANCE_CAL
                ghi = dni * max(up, 0.0) + dhi
                temp = MEAN_TEMP_C[month] + day_temp_shift + 4.0 * math.cos(math.radians(15.0 * (hour - 15)))
                gust = max(0.1, rng.gauss(1.0, 0.25))
                wind = day_wind * gust * WIND_SEASON[month]
                hours.append(HourWeather(month, day_of_year, hour, dni, dhi, ghi,
                                         east, north, up, temp, wind))
    return hours
