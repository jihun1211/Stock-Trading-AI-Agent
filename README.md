# GenAI & Python 기반 실시간 주식 데이터 수집 및 업무 자동화 에이전트

기간: 2026/07/27 → 2026/07/31
대표 이미지: 8ab692b7-4976-4011-9541-91a6c4394805.png
종류: AI

### ✿ 개요

- **프로젝트명**: GenAI & Python 기반 실시간 주식 데이터 수집 및 업무 자동화 에이전트
- **담당 역할**: 프로세스 설계, API 연동, LLM 프롬프트 엔지니어링, DB 구축, 자동화 파이프라인 전 과정 구현 (100%)
- **핵심 목표**: 반복적인 시장 데이터 수집·분석·보고 과정을 **100% 무인 프로세스로 자동화**하여 업무 리드타임 단축 및 인사이트 제공

#### 💡 개발 배경

**1. [Pain Point: 업무 집중도 저하 및 시장 대응의 한계]**
직장인으로서 바쁜 본업을 수행하며 실시간 주식 시장 변동과 관련 호재/악재 뉴스를 일일이 모니터링하기란 현실적으로 불가능했습니다. 주식창을 계속 확인하는 것은 본업의 집중도를 떨어뜨릴 뿐만 아니라, 장중 급변하는 재료나 기술적 지표를 제때 캐치하지 못해 매매 타이밍을 놓치는 페인 포인트(Pain Point)가 존재했습니다.

**2. [Solution: '내가 실제로 사용할' AI 오토 트레이딩 에이전트 구축]**
"매번 주식창을 켜지 않고도, 내가 자리에 없을 때 AI가 알아서 시장을 감시하고 분석 리포트를 보내주면 어떨까?"라는 개인적인 필요에서 시작되었습니다. 단순 알림에 그치지 않고, 차트 데이터(정량)와 뉴스 이슈(정성)를 스스로 종합 판단할 수 있도록 Gemini LLM을 결합했습니다.

**3. [Expansion: RPA 경험과 GenAI의 융합]**
기존 현업에서 다루던 룰 기반(Rule-based) RPA의 한계를 넘어, **LLM의 추론 능력을 결합한 '스마트 업무 에이전트'를 직접 설계 및 검증**하고자 했습니다. 수집부터 분석, DB 누적, 대시보드 기록, 메신저 푸시 및 메일 발송까지 100% 무인화된 파이프라인을 구현하여 '나에게 필요한 문제를 기술로 해결하는 능력'을 완성했습니다.

### ✿ 주요 기능 및 프로세스 아키텍처 (Workflow)

1. **자동 데이터 수집 (Data Ingestion)**
- **Naver API HUB**: 관심 종목별 최신 뉴스 및 시장 재료 데이터 실시간 Crawling & Parsing
- **yfinance / KIS API**: 이동평균선(20일), RSI(14) 등 기술적 지표 및 주가 데이터 가공

1. **LLM 기반 융합 분석 (AI Insight Engine)**
- 차트 데이터(정량) + 뉴스 재료(정성)를 융합 분석하는 **Gemini 3.5 Flash 프롬프트 오케스트레이션**
- 종목별 매수/매도/보유(`BUY/SELL/HOLD`) 판정, 목표가/손절가 및 투자 포인트 자동 생성

1. **데이터 지속성 및 대시보드 구축 (Data Management)**
- **SQLite DB**: 과거 추천 타점, 판정 기준가, RSI 지표 등 이력 누적 관리
- **CSV/Excel 대시보드**: 업무 대시보드 용도의 표준 데이터 자동 인덱싱 및 저장

![image.png](image.png)

1. **Multi-channel 자동 보고 시스템 (Reporting Automation)**
- **Telegram Bot**: 장중 특이사항 및 AI 분석 리포트 실시간 메신저 푸시 알림
- **SMTP Email**: 장 마감 후 담당자/팀장 제출용 일일 종합 모니터링 리포트 자동 발송

### ✿ 핵심 기술 스택

- **Language**: Python 3.10+
- **AI Engine**: Google Gemini API (`gemini-3.5-flash`), Prompt Engineering
- **Database & File**: SQLite3, Pandas, CSV/Excel
- **API Integration**: NAVER API HUB, yfinance, KIS Developers, Telegram Bot API, SMTP
- **Environment**: Windows, `python-dotenv` (보안 키 관리)

### ✿ 성과

1. **프로세스 End-to-End 완전 자동화**
- [수집 ➔ 분석 ➔ DB 저장 ➔ 대시보드 기록 ➔ 메신저 알림 ➔ 메일 보고] 6단계 워크플로우 전면 자동화

![image.png](image%201.png)

1. **업무 공수 단축**
- 일일 주식 모니터링 및 리포팅 작업 시간 **90% 이상 절감 (매일 1시간 $\rightarrow$ 시스템 자동 처리)**
1. **예외 처리 기반 시스템 신뢰성 제고**
- API 인증 실패 및 엔드포인트 오류 방지를 위한 예외 처리(Error Handling)로 파이프라인 무결성 확보
1. **멀티 채널 통합 보고 체계 구축 (운영 성과)**
- 메신저(Telegram)를 통한 **실시간 이슈 알림**과 **CSV/Excel 대시보드 데이터 자동 누적 및 메일 보고서 발송**을 분리하여 현업 중심의 보고 체계 완성

[📊 [AI 업무 자동화] 일일 주식 모니터링 종합 보고서.pdf](_AI_%EC%97%85%EB%AC%B4_%EC%9E%90%EB%8F%99%ED%99%94_%EC%9D%BC%EC%9D%BC_%EC%A3%BC%EC%8B%9D_%EB%AA%A8%EB%8B%88%ED%84%B0%EB%A7%81_%EC%A2%85%ED%95%A9_%EB%B3%B4%EA%B3%A0%EC%84%9C.pdf)

[stockagent.png](stockagent.png)