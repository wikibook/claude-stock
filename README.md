# 코딩 없이 시작하는 AI 주식 투자

《코딩 없이 시작하는 AI 주식 투자》(위키북스)의 실습 자료입니다. 클로드(Claude) 스킬, KIS Trading MCP 설치 안내, 텔레그램 알림 예제를 제공합니다.

## 클로드 스킬

책에서 다룬 투자 리서치 프롬프트 작성과 주식 지표 해석을 실습할 수 있는 스킬입니다. KIS Trading MCP를 설치하지 않아도 사용할 수 있습니다.

| 스킬 | 내용 | 다운로드 |
| --- | --- | --- |
| 투자 리서치 프롬프트 코치 | 투자 분석에 사용할 프롬프트의 조건을 점검하고 개선합니다. | [invest-prompt-coach.zip](https://github.com/wikibook/claude-stock/raw/main/skills/downloads/invest-prompt-coach.zip) |
| 지표 해석·분석 체크리스트 | PER, PBR, ROE 등의 재무 지표와 이동평균, RSI, MACD, 볼린저 밴드를 해석합니다. 일봉 CSV를 이용한 지표 계산도 지원합니다. | [stock-indicator-checklist.zip](https://github.com/wikibook/claude-stock/raw/main/skills/downloads/stock-indicator-checklist.zip) |

- [스킬 설치 및 사용 방법](skills/README.md)
- [실습 질문 예시](skills/EXAMPLES.md)
- [연습용 가상 시세 CSV](skills/samples/sample_prices.csv)

두 스킬은 투자 자료 정리와 지표 해석을 지원합니다. 종목 추천과 주문 실행은 지원하지 않으며, 최신 시세 조회에는 별도의 검색 또는 조회 도구가 필요합니다.

## KIS Trading MCP 설치

한국투자증권의 KIS Trading MCP를 로컬 PC에 설치하고 AI 도구에 연결하는 실습입니다.

- [직접 설치하는 방법](setup/README.md) ([English](setup/README.en.md))
- [AI 에이전트에게 설치를 요청하는 프롬프트](setup/AGENTS.md) ([English](setup/AGENTS.en.md))
- [환경 변수 파일 예시 `kis.env.example`](setup/kis.env.example)

책의 실습에서는 모의투자 계좌만 사용합니다. 설치 오류와 해결 방법은 설치 안내를 참고합니다. `patches/` 폴더의 파일은 공식 저장소의 수정 이전 버전을 위한 것으로, 현재 설치 과정에서는 적용하지 않습니다([패치 안내](patches/README.md)).

## 텔레그램 알림

실습 결과와 오류 메시지 등을 텔레그램으로 전송하는 예제입니다.

- [텔레그램 봇 설정 및 사용 방법](telegram/README.md) ([English](telegram/README.en.md))

## 유의 사항

이 자료는 교육 목적으로 제공되며 한국투자증권, Anthropic, OpenAI의 공식 자료가 아닙니다. 투자 판단 및 그 결과에 대한 책임은 사용자에게 있습니다. KIS Trading MCP에는 주문 기능이 포함될 수 있으므로 실습에서는 모의투자 계좌만 사용하고 로컬 서버를 인터넷에 공개하지 않습니다. API 및 MCP의 동작은 [한국투자증권 공식 저장소](https://github.com/koreainvestment/open-trading-api)를 기준으로 합니다. 설치 안내는 확인 당시의 환경을 기준으로 작성했습니다.

API 키, 계좌번호, 접속 토큰은 지정된 로컬 설정 파일에 보관합니다. 채팅, 공개 저장소, 화면 캡처에 노출하지 않도록 주의합니다.

실습 중 오류가 발생하거나 수정할 내용을 발견하면 [Issues](https://github.com/wikibook/claude-stock/issues)에 사용 환경과 오류 내용을 남겨 주시기 바랍니다. 공유하기 전에 개인정보와 인증 정보를 제거합니다.

## 라이선스

[MIT License](LICENSE)
