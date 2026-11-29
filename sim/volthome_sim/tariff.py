"""주택용 전기요금 (저압, 누진제) 계산.

단가는 기억에 근거한 근사값이다. [추정] 실제 계산에는 한전의 최신 요금표를 넣어야 한다.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Tariff:
    # (구간 상한 kWh, 기본요금 원, 전력량요금 원/kWh)
    tiers_normal: tuple = ((200, 910, 120.0), (400, 1600, 214.6), (float("inf"), 7300, 307.3))
    tiers_summer: tuple = ((300, 910, 120.0), (450, 1600, 214.6), (float("inf"), 7300, 307.3))
    summer_months: tuple = (6, 7)          # 0 부터 세므로 7월, 8월
    adders_per_kwh: float = 14.0           # 기후환경요금 + 연료비조정요금 근사
    vat: float = 0.10
    fund: float = 0.027                    # 전력산업기반기금 근사
    export_credit_per_kwh: float = 0.0     # 상계 후 남는 잉여의 정산 단가 (보수적으로 0)

    def monthly_bill(self, month: int, kwh: float) -> float:
        kwh = max(0.0, kwh)
        tiers = self.tiers_summer if month in self.summer_months else self.tiers_normal
        energy, basic, lower = 0.0, tiers[0][1], 0.0
        for upper, base_fee, rate in tiers:
            if kwh > lower:
                energy += (min(kwh, upper) - lower) * rate
                basic = base_fee
            lower = upper
        subtotal = basic + energy + kwh * self.adders_per_kwh
        return subtotal * (1.0 + self.vat + self.fund)
