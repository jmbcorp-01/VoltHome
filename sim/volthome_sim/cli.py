"""명령줄 실행.

  python -m volthome_sim list
  python -m volthome_sim run apt_full
  python -m volthome_sim run --config examples/custom_scenario.json --csv out.csv
  python -m volthome_sim compare
"""
from __future__ import annotations

import argparse

from . import engine, report, scenario


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="volthome_sim", description="VoltHome 가상 검증 엔진")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="기본 시나리오 목록")

    p_run = sub.add_parser("run", help="시나리오 하나를 1년 실행")
    p_run.add_argument("preset", nargs="?", help="기본 시나리오 이름")
    p_run.add_argument("--config", help="JSON 설정 파일")
    p_run.add_argument("--seed", type=int, default=1, help="날씨 난수 씨앗")
    p_run.add_argument("--csv", help="시간별 기록을 저장할 CSV 경로")

    p_cmp = sub.add_parser("compare", help="기본 시나리오 전체 비교")
    p_cmp.add_argument("--seed", type=int, default=1)

    args = parser.parse_args(argv)
    presets = scenario.presets()

    if args.cmd == "list":
        for name, sc in presets.items():
            print(f"{name:<20} {sc.description}")
        return 0

    if args.cmd == "run":
        if args.config:
            sc = scenario.load_json(args.config)
        elif args.preset in presets:
            sc = presets[args.preset]
        else:
            parser.error("시나리오 이름 또는 --config 가 필요합니다. 'list' 로 목록을 확인하세요.")
        result = engine.run(sc, seed=args.seed, keep_hourly=bool(args.csv))
        print(report.summary(result))
        if args.csv:
            report.write_hourly_csv(result, args.csv)
            print(f"\n시간별 기록 저장: {args.csv}")
        return 0

    if args.cmd == "compare":
        from .weather import generate_year
        weather = generate_year(args.seed)
        results = [engine.run(sc, seed=args.seed, weather=weather) for sc in presets.values()]
        print(report.comparison(results))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
