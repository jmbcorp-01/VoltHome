"""결과를 사람이 읽는 표로 출력한다."""
from __future__ import annotations

import csv

from .engine import Result


def _won(x: float) -> str:
    return f"{x / 10000:,.0f}만 원"


def summary(r: Result) -> str:
    d = 365.0
    lines = [
        f"[{r.scenario}] {r.description}",
        "",
        "전기 (연평균 하루 기준)",
        f"  원래 소비량          {r.baseline_load / d:6.2f} kWh/일",
        f"  절감 후 소비량       {r.load / d:6.2f} kWh/일",
        f"  발전량               {r.generation / d:6.2f} kWh/일",
    ]
    for name, kwh in r.generation_by_source.items():
        lines.append(f"    - {name:<14} {kwh / d:6.2f} kWh/일")
    lines += [
        f"  바로 사용            {r.direct_use / d:6.2f} kWh/일",
        f"  배터리에서 사용      {r.battery_out / d:6.2f} kWh/일",
        f"  축열에 사용          {r.to_heat_el / d:6.2f} kWh/일",
        f"  계통으로 내보냄      {r.export / d:6.2f} kWh/일",
        f"  계통에서 구매        {r.grid_import / d:6.2f} kWh/일",
        "",
        f"  자급률               {r.self_sufficiency * 100:5.1f} %",
        f"  상계 후 자급률       {r.net_self_sufficiency * 100:5.1f} %",
        f"  자가 소비율          {r.self_consumption * 100:5.1f} %",
        "",
        "열 (연평균 하루 기준)",
        f"  온수 열 수요         {r.hot_water_demand / d:6.2f} kWh열/일",
        f"  탱크가 공급          {r.hot_water_from_tank / d:6.2f} kWh열/일",
        "",
        "돈 (연간, 추정)",
        f"  전기요금 전 -> 후    {_won(r.bill_before)} -> {_won(r.bill_after)}",
        f"  온수 연료비 절감     {_won(r.heat_saving)}",
        f"  연 절감 합계         {_won(r.annual_saving)}",
        f"  정가 / 보조금        {_won(r.capex)} / {_won(r.subsidy)}",
        f"  자부담               {_won(r.net_cost)}",
        f"  회수 기간            {r.payback_years:5.1f} 년",
        f"  에너지 단가          {r.energy_cost_per_kwh:5.0f} 원/kWh ({r.lifetime_years}년 기준)",
        "",
        f"  에너지 보존 오차     {r.balance_error():8.3f} kWh (0 이어야 정상)",
    ]
    return "\n".join(lines)


def comparison(results: list[Result]) -> str:
    head = (f"{'시나리오':<20}{'발전':>7}{'구매':>7}{'자급률':>8}{'상계후':>8}"
            f"{'연절감':>10}{'자부담':>10}{'회수':>7}{'단가':>8}")
    unit = (f"{'':<20}{'kWh/일':>7}{'kWh/일':>7}{'%':>8}{'%':>8}"
            f"{'만원':>10}{'만원':>10}{'년':>7}{'원/kWh':>8}")
    rows = [head, unit, "-" * 96]
    for r in results:
        rows.append(
            f"{r.scenario:<20}{r.generation / 365:>7.2f}{r.grid_import / 365:>7.2f}"
            f"{r.self_sufficiency * 100:>8.1f}{r.net_self_sufficiency * 100:>8.1f}"
            f"{r.annual_saving / 10000:>10.1f}{r.net_cost / 10000:>10.0f}"
            f"{r.payback_years:>7.1f}{r.energy_cost_per_kwh:>8.0f}")
    return "\n".join(rows)


def write_hourly_csv(r: Result, path: str) -> None:
    if not r.hourly:
        raise ValueError("시간별 기록이 없습니다. run(..., keep_hourly=True) 로 실행하세요.")
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(r.hourly[0].keys()))
        writer.writeheader()
        writer.writerows(r.hourly)
