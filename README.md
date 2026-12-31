# 코딩 없이 시작하는 AI 주식 투자

《코딩 없이 시작하는 AI 주식 투자》(위키북스) 실습 자료입니다. 아래에서 스킬을 내려받고 설치 안내와 실습 질문을 확인할 수 있습니다.

웹 페이지: [wikibook.github.io/claude-stock](https://wikibook.github.io/claude-stock/)

## 클로드 스킬

책에서 다룬 투자 리서치 프롬프트 작성과 주식 지표 해석을 실습할 수 있는 스킬입니다. KIS Trading MCP를 설치하지 않아도 사용할 수 있습니다.

| 스킬 | 내용 | 다운로드 |
| --- | --- | --- |
| 투자 리서치 프롬프트 코치 | 투자 분석에 사용할 프롬프트의 조건을 점검하고 개선합니다. | [invest-prompt-coach.zip](https://github.com/wikibook/claude-stock/raw/main/skills/downloads/invest-prompt-coach.zip) |
| 지표 해석·분석 체크리스트 | PER, PBR, ROE 등의 재무 지표와 이동평균, RSI, MACD, 볼린저 밴드를 해석합니다. 일봉 CSV를 이용한 지표 계산도 지원합니다. | [stock-indicator-checklist.zip](https://github.com/wikibook/claude-stock/raw/main/skills/downloads/stock-indicator-checklist.zip) |

- [스킬 설치 및 사용 방법](skills/README.md)
- [실습 질문 예시](skills/EXAMPLES.md)
- [연습용 가상 시세 CSV 다운로드](https://raw.githubusercontent.com/wikibook/claude-stock/main/skills/samples/sample_prices.csv) ([원본 보기](https://github.com/wikibook/claude-stock/blob/main/skills/samples/sample_prices.csv))

두 클로드 스킬은 종목을 추천하거나 주문을 실행하지 않습니다. 최신 시세를 조회하려면 웹 검색이나 별도의 조회 도구가 필요합니다.

## KIS Trading MCP 설치

한국투자증권의 KIS Trading MCP를 로컬 PC에 설치하고 AI 도구에 연결하는 실습입니다.

- [설치 및 연결 가이드](setup/README.md) ([English](setup/README.en.md))
- [환경 변수 파일 예시 `kis.env.example`](setup/kis.env.example)

책의 실습에서는 모의투자 계좌만 사용합니다.

## 텔레그램 알림

실습 결과와 오류 메시지 등을 텔레그램으로 전송하는 예제입니다.

- [텔레그램 봇 설정 및 사용 방법](telegram/README.md) ([English](telegram/README.en.md))

## 유의 사항

교육용 실습 자료이며 한국투자증권·Anthropic·OpenAI의 공식 자료가 아닙니다. 투자 판단과 그 결과에 대한 책임은 사용자에게 있습니다. 모의투자 계좌를 사용하고 로컬 MCP 서버를 외부에 공개하지 않습니다. 설치 검증 환경은 설치 안내의 [확인된 버전](setup/README.md#확인된-버전)을 참고합니다.

API 키, 계좌번호, 접속 토큰은 지정된 로컬 설정 파일에 보관합니다. 채팅, 공개 저장소, 화면 캡처에 노출하지 않도록 주의합니다.

실습 중 오류가 발생하거나 수정할 내용을 발견하면 [GitHub 이슈](https://github.com/wikibook/claude-stock/issues)에 사용 환경과 오류 내용을 남겨 주시기 바랍니다. 공유하기 전에 개인정보와 인증 정보를 제거합니다.

## 라이선스

[MIT License](LICENSE)
