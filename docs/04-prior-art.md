# VoltHome: 유사 제품·특허 조사

> 상태: 초안 v0.1 (2026-11-29). 웹 검색 기반 1차 조사.
> 표기: **[확인]** 은 이번 조사에서 원문 기사·문서를 직접 읽어 확인한 내용, **[기억]** 은 원문을 열지 못해 기존 지식으로 적은 내용(재확인 필요)이다.
> 한계: 짧은 시간의 1차 조사다. 특허는 1건만 확인했으며, 사업화 전에 변리사의 정식 선행기술 조사가 필요하다.

---

## 1. 결론 요약

1. **"완전히 같은 제품"은 찾지 못했다.** 그러나 시장은 예상보다 빠르게 같은 방향으로 움직이고 있다.
2. **베란다용 태양광 + 대용량 배터리 올인원은 이미 나왔다.** 2026년 7월 출시된 앵커 제품은 태양광 5kW 입력, 배터리 5~30kWh다. "아파트용 올인원"이라는 차별점은 약해졌다.
3. **여러 발전원을 슬롯에 꽂는 공통 DC 버스 구조는 선행 특허가 있다** (미국 Kohler, 2010년 출원). 핵심 구상인 "만능 에너지 합산부"와 겹칠 수 있어 가장 주의할 항목이다.
4. **아직 비어 있는 자리**: 미세 발전(μW~mW)까지 한 버스로 합산, 전기와 열(PVT·축열)을 한 장치에서 통합 제어, 한국 아파트 외벽·창호 조건에 맞춘 제품, 세대별 사전 진단.

---

## 2. 유사 제품

| 제품 (회사, 국가) | 구성 | 규모 | 대상 | VoltHome과의 차이 | 출처 |
|---|---|---|---|---|---|
| Solarbank 4 E5000 Pro (Anker SOLIX, 중국) | 하이브리드 인버터 + LFP 배터리 일체형, MPPT 4채널 | 태양광 최대 5kW, 배터리 5~30kWh, 콘센트 출력 800W, 정전 시 2.5kW | 베란다·플러그인 (독일 중심) | 발전원은 태양광뿐. 열 통합 없음 | [확인] |
| STREAM 시리즈 (EcoFlow, 중국) | 베란다 태양광 + 배터리 | 배터리 출력 최대 1.2kW, 2대 병렬 2.3kW | 베란다 | 위와 같음 | [확인] |
| SigenStore Neo (Sigenergy, 중국) | ESS + 하이브리드 인버터 + 에너지 관리, 스마트 포트로 히트펌프·EV 충전기·타사 인버터·발전기 연결 | 15kW, 36~45kWh | 단독주택 | 전기·열 연동은 가장 가까움. 대형·주택용, 발전원은 태양광 중심 | [확인] |
| 개방형 에너지 플랫폼 (BLUETTI, 중국) | 베란다 태양광 + ESS + 에너지 관리, 스마트홈·변동 요금제 연동, 히트펌프 연동 | 미공개 | 베란다·주택 | 소프트웨어 연동 중심. 발전원 다양화 없음 | [확인] |
| X3-Hybrid G4 등 (SolaX, 중국) | 하이브리드 인버터에 풍력 연결용 입력 포트 지원 | 미확인 | 주택 | 태양광 + 풍력 2종 수준 | [확인] (상세 사양 미확인) |
| Picea (HPS, 독일) | 태양광 + 배터리 + 수전해 + 수소 저장 + 연료전지 + 열 회수 | 미확인 | 단독주택 | 수소 계절 저장 통합. 고가·대형 | [기억] |
| 에네팜 (일본 여러 회사) | 도시가스 연료전지 + 온수 | 약 0.7kW | 주택·아파트 | 가스 연료 사용 | [기억] |

### 시장 동향

- 독일의 베란다 태양광 등록 대수는 **2025년 6월에 약 100만 대**에 도달했다 [확인].
- 배터리를 함께 사는 비율이 2023년 20% → 2025년 40%로 늘었고, 배터리 가격은 kWh당 약 1,000유로에서 **300~400유로**로 내려왔다 [확인].
- 2026년 전시회(Intersolar Europe)의 흐름은 "올인원 + 히트펌프·EV 연동 + 에너지 관리 소프트웨어"다 [확인].

> 시사점: 태양광 + 배터리 하드웨어는 중국 대기업이 빠르게 싸게 만들고 있어 정면 경쟁이 어렵다. 반면 이들 제품은 모두 **유럽 플러그인 규격(800W 제한)과 유럽 주택** 기준이며, 한국 아파트 전용 제품과 한국 인증·상계거래 연동은 비어 있다.

---

## 3. 선행 특허

| 항목 | 내용 |
|---|---|
| 특허 | US 9,118,213 "Portal for harvesting energy from distributed electrical power sources" |
| 권리자 | Kohler Co. (미국) |
| 출원 / 등록 | 2010-11-24 / 2015-08-25 |
| 청구 내용 요약 | 여러 전원에서 전력을 받는 모듈형 시스템. 전원마다 전처리기가 공통 DC 전압으로 변환하고, 인버터가 AC로 바꾼다. 모듈 슬롯이 있는 백플레인, DC 버스, AC 출력 버스, 계통 연결 제어기, 모듈 제거 시 DC 버스 잔류 에너지를 빼는 회로를 포함 |
| 존속 기간 | 미국 특허는 출원 후 20년이므로 **2030년 11월 전후까지 유효할 가능성** (연차료 납부 여부 미확인) |
| 관련 | 유럽 EP 2637279 (같은 계열, AC 구조) |

> 주의: 위 요약은 공개 페이지 일부와 자동 요약에 근거한다 [청구항 원문 재확인 필요]. VoltHome의 "공통 48V 버스 + 모듈 슬롯" 구조와 겹칠 수 있다. 미국 특허는 미국 내에서만 효력이 있으나, 한국·유럽 대응 특허 존재 여부와 글로벌 진출 시 영향은 변리사 검토가 필요하다.

---

## 4. VoltHome의 차별점 재평가

| 처음 생각한 차별점 | 조사 후 평가 | 판단 |
|---|---|---|
| 아파트 베란다용 올인원 | 유럽에서 이미 제품화 (태양광 5kW, 배터리 30kWh급) | 약함. 단 한국 아파트 전용은 비어 있음 |
| 여러 발전원을 같은 규격으로 꽂는 포트 | 선행 특허 존재, 일부 인버터가 풍력 포트 지원 | 구조 자체는 새롭지 않음. 특허 회피 설계 필요 |
| 전기와 열의 통합 제어 | 히트펌프 "연동"은 흔해지는 중. PVT 열 회수와 축열을 한 장치에 넣은 베란다형은 찾지 못함 | **유효** |
| 미세 발전(μW~mW) 합산과 모듈 교체형 확장 | 가정용 제품에서 찾지 못함 | **유효**하나 발전량 기여는 작음 |
| 세대별 사전 진단 (일사·풍속·그림자) | 찾지 못함 | **유효** |
| 에너지 기본소득 모델 (보급·판매 구조) | 제품이 아닌 사업·정책 모델 | **유효**. 하드웨어보다 이쪽이 핵심 차별점일 수 있음 |

### 제안하는 방향

1. **하드웨어를 전부 새로 만들지 않는다.** 배터리·인버터는 검증된 시판 부품을 쓰고, VoltHome은 (a) 한국 아파트용 외벽·창호 발전 구조, (b) 전기+열 통합 본체와 제어, (c) 진단과 보급 모델에 집중한다.
2. **모듈 규격은 선행 특허를 검토한 뒤 설계한다.** 2단계 착수 전 청구항 원문을 확인한다.
3. **샘플 검증은 그대로 진행한다.** 여러 발전원 합산, 열 회수, 절감 제어를 실측하는 것은 어느 방향에서도 필요한 근거 자료다.

---

## 5. 출처

- [EcoFlow reports storage surge as Germany reaches 1 million balcony power systems registered (ESS News, 2025-06-13)](https://www.ess-news.com/2025/06/13/ecoflow-reports-storage-surge-as-germany-reaches-1-million-balcony-power-systems-registered/)
- [Anker SOLIX Displays Feed-In Limited PV Storage At Intersolar (TaiyangNews, 2026-07-02)](https://taiyangnews.info/storage/anker-solix-balcony-plug-in-pv-storage-intersolar-2026)
- [Sigenergy's ESS Unifies Heat Pump & EV Charger (TaiyangNews, 2026-06-26)](https://taiyangnews.info/storage/sigenergy-heat-pump-ev-charger-ess-intersolar-europe-2026)
- [BLUETTI's Platform For Connected Home Energy Ecosystem (TaiyangNews, 2026-06-29)](https://taiyangnews.info/storage/bluetti-heat-pump-intersolar-europe-2026)
- [Introduction of home solar and wind power systems (SolaX, 2025-07-02)](https://www.solaxpower.com/blogs/introduction-of-home-solar-and-wind-power-systems.html)
- [US 9,118,213 Portal for harvesting energy from distributed electrical power sources (Justia Patents)](https://patents.justia.com/patent/9118213)
- 열지 못한 자료 (재확인 대상): [HPS Picea (pv magazine, 2023-11-02)](https://www.pv-magazine.com/2023/11/02/hps-home-power-solutions-unveils-hydrogen-residential-storage-system/), [9-in-1 heat pump (pv magazine, 2026-06-12)](https://www.pv-magazine.com/2026/06/12/first-9-in-1-heat-pump-transforms-load-into-an-energy-hub/)
