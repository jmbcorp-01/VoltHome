# VoltHome

집 안이나 베란다에 설치해 여러 발전원을 한 장치에서 조합하고, 3인 가구의 하루 전기(약 10kWh)를 자급하도록 돕는 모듈형 가정용 에너지 플랫폼.

처음 읽는다면 **[한눈에 보기](docs/00-overview.md)** 부터 보면 된다.

## 문서

| 문서 | 내용 |
|---|---|
| [00 한눈에 보기](docs/00-overview.md) | 목표, 결정 사항, 핵심 숫자, 문서 지도 |
| [01 목표 사양서](docs/01-target-spec.md) | 목표, 에너지 예산, 갭, 요구사항 |
| [02 발전 방식 전체 목록](docs/02-generation-catalog.md) | 발전 방식 평가, 합산부 요구사항, 샘플 구성 |
| [03 공기·열 활용 검토](docs/03-air-and-heat.md) | 열 회수, 히트펌프, 풍력, 습기 발전 |
| [04 유사 제품·특허 조사](docs/04-prior-art.md) | 경쟁 제품, 선행 특허, 차별점 |
| [05 제품 기획서](docs/05-product-plan.md) | 하드웨어 스펙, 기능, 아키텍처 |
| [06 가격·보조금](docs/06-pricing-and-subsidy.md) | 단계별 가격, 보조금, 회수 기간 |
| [07 두 트랙 전략](docs/07-two-track-strategy.md) | 기술 혁신, 금융·정부 협약 |
| [부록 수소 선택 모듈](docs/appendix-hydrogen-option.md) | 수소 생산 모듈, 공급·교체 주기 |

## 가상 검증 엔진

[sim/](sim/README.md): 제품 구성을 가상으로 조립해 1년치 발전, 저장, 절감, 전기요금을 계산하는 시뮬레이터.

```bash
cd sim && python -m volthome_sim compare
```

## 상태

기획 단계. 문서와 시뮬레이터의 수치는 추정치이며 `[확인 필요]` 항목은 공식 확인 전이다.
