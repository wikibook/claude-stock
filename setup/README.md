# KIS Trading MCP 설치 및 연결 가이드

> [!TIP]
> **AI에게 자동 설치 시키기**
>
> Claude Code, Claude Cowork, Codex CLI(OpenAI), Cursor CLI(`cursor-agent`) 등 PC에서 명령을 실행할 수 있는 AI 에이전트에 설치를 맡기려면 '설치 전에 직접 진행할 작업'과 2단계의 `kis.env` 작성을 마친 뒤 아래 상자의 내용을 복사하여 에이전트에 붙여 넣습니다.
>
> ```text
> 내 PC에 한국투자증권 KIS Trading MCP 서버를 설치하고 실행한 뒤 내가 사용하는 AI 도구에 연결한다. 나는 자연어로 지시하며, 명령 실행·파일 작성·검증은 네가 수행한다. 모의투자 계좌만 사용한다.
> 설치 절차는 https://raw.githubusercontent.com/wikibook/claude-stock/main/setup/README.md 를 요약본이 아닌 원문 그대로 읽고 1단계부터 6단계까지 순서대로 따른다. 주소를 읽을 수 없으면 git clone https://github.com/wikibook/claude-stock 으로 받아 setup/README.md를 읽는다.
> 설치 검증: 모의투자 기준으로 KIS Trading MCP 도구를 실제 호출해 삼성전자(005930) 현재가를 조회한다. 웹 검색 결과나 추정값은 FAIL이다. 내가 쓰는 MCP 호스트(Claude Desktop, Cursor, Codex 중 하나)에 서버를 등록하는 호스트 연동 검증은 설치 검증과 별도로 보고한다. 호스트가 지정되지 않았다면 먼저 나에게 묻는다.
> 필수 준수 사항: App Key, App Secret, 계좌번호, HTS ID, MCP_ACCESS_TOKEN은 작업 폴더의 kis.env에서만 읽고 채팅·로그·명령 인용에 노출하지 않는다. kis.env가 없거나 값이 비어 있으면 생성하지 말고 나에게 요청한다. 내가 채팅에 비밀 값을 붙여 넣으면 그 값을 쓰지 말고 파일로 다시 받는다. 실전 주문이나 이체를 실행하지 않는다. 기존 설정 파일은 통째로 바꾸지 않고 백업한 뒤 kis-trade-mcp 항목만 추가한다. 기존 컨테이너나 파일을 삭제하기 전에는 나에게 확인받는다. 로컬 서버를 인터넷에 공개하지 않는다. 서버 전체 도구를 자동 승인하는 설정은 넣지 않는다.
> Windows에서는 PowerShell을 사용하며 curl 대신 curl.exe, /dev/null 대신 NUL을 사용한다. Docker 설치와 실행, 에이전트 로그인, 계좌 개설과 키 발급, GUI 앱 재시작과 커넥터 확인은 나에게 요청한다. 명령을 실행하지 못하는 환경이면 중단하고 알린다.
> 작업이 중단되면 단계, 실행한 명령(인증 정보는 <마스킹>), 실제 출력 또는 오류 요약, 받은 코드의 최신 커밋 날짜(git log -1 --format=%cd)를 보고한다. 마지막에 설치 검증과 호스트 연동 검증 결과를 각각 PASS, FAIL, 사용자 확인 필요 중 하나로 정리한다.
> ```

한국투자증권 KIS Trading MCP 서버를 PC에 설치하고 클로드 데스크톱(Claude Desktop) 등의 AI 도구에 연결하는 방법입니다. 설치 시간은 사용 환경에 따라 달라집니다. English version: [README.en.md](README.en.md).

이 문서는 로컬 PC에서 실행하는 MCP 서버의 연결을 기준으로 작성했습니다. 웹 기반 AI 서비스의 연결 요건과 실행 권한은 제품 및 요금제에 따라 다릅니다. 실습을 위해 로컬 서버를 인터넷에 공개하지 않습니다.

## 시작하기 전에

준비 사항
- Windows 10/11 또는 macOS
- Git (저장소를 내려받는 데 사용)
- Docker Desktop (설치 및 실행 필요). 공식 안내에서는 Docker Desktop을 권장하지만 Colima, OrbStack 등 다른 Docker 엔진도 사용할 수 있습니다.
- Node.js (AI 도구 연결에 필요한 `npx` 포함)
- 한국투자증권 모의투자 계좌, KIS Developers에서 발급받은 모의투자용 App Key 및 App Secret, HTS ID

유의 사항
- App Key, App Secret, 계좌번호, HTS ID, MCP 접속 토큰은 지정된 로컬 설정 파일에 보관합니다. 채팅, 공개 저장소, 화면 캡처에 노출하지 않도록 주의합니다.
- **설치 및 주문 실습에는 모의투자 계좌만 사용합니다.** 실전 계좌 항목은 예시에 제시된 기본 문자열을 그대로 유지합니다. 실전용 키 없이도 설치와 동작 확인이 가능합니다.

## 설치 전에 직접 진행할 작업

관리자 권한, 본인 인증 또는 앱 조작이 필요한 다음 작업은 직접 진행합니다.
1. Docker 엔진 설치와 첫 실행
2. 한국투자증권 계좌 개설(모의투자 계좌 포함)과 KIS Developers에서 App Key·App Secret 발급
3. AI 도구 설치와 로그인
4. 설정 후 AI 도구를 완전히 종료하고 다시 실행한 뒤 커넥터 목록 확인

## 확인된 버전

아래 표는 동작을 확인한 환경입니다. 설치에 실패하면 사용 중인 버전과 비교합니다. 공식 저장소의 최신 main 브랜치에서 동일하게 동작하는지는 별도로 확인해야 합니다.

| 항목 | 확인한 내용 | 확인일 |
| --- | --- | --- |
| 공식 저장소 | [koreainvestment/open-trading-api](https://github.com/koreainvestment/open-trading-api) main. 2026-10-27 수정([f89a8cc](https://github.com/koreainvestment/open-trading-api/commit/f89a8cc), [3a9be59](https://github.com/koreainvestment/open-trading-api/commit/3a9be59))이 반영된 버전 | 2026-10 |
| 운영체제 | Windows 10/11, macOS | 2026-09 |
| 컨테이너 | Docker Desktop (확인 당시 버전 미기록) | 2026-09 |
| AI 도구 | Cursor CLI, Codex CLI 0.162(주문·취소 확인), Claude Desktop | 2026-09, 2026-10 |
| 연결 도구 | 확인 당시 최신 `mcp-remote`(`npx -y mcp-remote`, 버전 미고정). 필요 시 `npx -y mcp-remote@<버전>`으로 특정 버전 지정 | 2026-10 |

## 1. 저장소 받기와 이미지 만들기

터미널(Windows는 PowerShell, macOS는 터미널)에서 차례로 실행합니다.

```bash
git clone --depth 1 https://github.com/koreainvestment/open-trading-api.git
cd open-trading-api
cd "MCP/Kis Trading MCP"
docker build -t kis-trade-mcp .
```

2026년 10월 27일 한국투자증권 공식 저장소에서 주문·정정·취소 시 발생하던 `order_cash() got an unexpected keyword argument 'CANO'` 오류와 실전·모의투자 환경의 접속 토큰 저장 파일 중복 문제가 수정되었습니다(위 표의 커밋 참조). 수정 사항이 반영된 버전은 별도 패치 없이 빌드합니다.

2026년 10월 27일 이전 코드로 이미지를 빌드했다면 저장소를 다시 내려받아 이미지를 빌드하고 3단계에서 컨테이너를 재생성합니다.

빌드에는 수 분이 소요될 수 있습니다. ZIP으로 내려받는 것도 가능하지만 한글 파일명으로 인해 압축 해제에 실패한 경우 `git clone`을 사용합니다.

## 2. 환경 변수 파일 만들기

키와 계좌 정보는 명령줄에 입력하지 않고 환경 변수 파일에 저장합니다. 클라우드 동기화 폴더나 공개 저장소 밖의 작업 폴더에 `kis.env` 파일을 생성한 뒤 아래 항목을 입력합니다. [kis.env.example](kis.env.example)을 복사하여 사용할 수도 있습니다. AI 에이전트에게 설치를 맡기는 경우 에이전트를 실행할 작업 폴더에 파일을 저장합니다.

```env
KIS_PAPER_APP_KEY=모의용 App Key
KIS_PAPER_APP_SECRET=모의용 App Secret
KIS_HTS_ID=HTS 아이디
KIS_PAPER_STOCK=모의투자 계좌번호 8자리(모의투자 사이트 [나의계좌] 탭)
KIS_PROD_TYPE=01
MCP_TYPE=sse
MCP_HOST=0.0.0.0
MCP_ACCESS_TOKEN=충분히 긴 무작위 문자열(영문·숫자 30자 이상)
# 실전 계좌 항목은 이 책의 실습에서 사용하지 않습니다. 아래 세 줄은 예시 값을 그대로 유지합니다.
KIS_APP_KEY=your_app_key
KIS_APP_SECRET=your_app_secret
KIS_ACCT_STOCK=your_account
```

환경 변수의 주요 설정은 다음과 같습니다.
- `MCP_ACCESS_TOKEN`은 AI 도구가 MCP 서버에 접속할 때 사용하는 인증 정보입니다. 위 표의 확인 환경에서는 SSE 모드에 필수이며, 값이 없으면 서버가 시작 직후 종료됩니다. 비밀번호 생성기 등을 이용해 충분히 긴 무작위 문자열을 생성하고 채팅 및 화면 공유에 노출하지 않습니다.
- `MCP_HOST=0.0.0.0`은 컨테이너 내부의 서버가 모든 인터페이스에서 연결을 수신하도록 하는 설정입니다. 3단계에서 호스트 포트를 `127.0.0.1`에만 공개하면 해당 PC에서만 접속할 수 있습니다.
- 선물옵션 계좌 항목(`KIS_ACCT_FUTURE`, `KIS_PAPER_FUTURE`)은 실습에서 사용하지 않으므로 생략합니다. 실전 계좌 항목에 예시 값이 입력된 상태에서도 서버 기동과 모의투자 조회가 가능함을 확인했습니다(2026년 9월).

파일은 본인만 읽을 수 있도록 접근 권한을 제한하고 Git이나 메신저에 공유하지 않습니다.

## 3. MCP 서버 실행

같은 이름의 컨테이너가 이미 있는지 먼저 확인합니다.

```bash
docker ps -a --filter name=kis-trade-mcp
```

목록이 비어 있으면 다음 명령으로 컨테이너를 생성합니다. Windows PowerShell과 macOS에서 공통으로 사용할 수 있습니다. `kis.env의 절대경로`를 실제 파일 경로로 변경합니다(예: Windows `C:\Users\이름\kis\kis.env`, macOS `/Users/이름/kis/kis.env`). 공백이 포함된 경로도 인식할 수 있도록 따옴표를 유지합니다.

```bash
docker run -d --name kis-trade-mcp -p 127.0.0.1:3000:3000 --env-file "kis.env의 절대경로" kis-trade-mcp
docker logs kis-trade-mcp
```

로그에 `Uvicorn running on http://0.0.0.0:3000`과 같은 메시지가 표시되면 서버가 실행된 것입니다. 실행 직후 메시지가 표시되지 않으면 약 10초 후 `docker logs kis-trade-mcp`를 다시 실행합니다.

같은 이름의 컨테이너가 이미 있다면 이미지, 포트, 사용 목적을 먼저 확인합니다. 이전 코드로 생성한 컨테이너가 아니고 설정도 동일하다면 `docker start kis-trade-mcp`로 재사용합니다. 재생성이 필요한 경우에만 `docker rm -f kis-trade-mcp`로 삭제한 뒤 위 명령을 다시 실행합니다. 컨테이너를 삭제해도 증권사에 이미 접수된 모의 주문은 취소되지 않습니다.

다른 프로그램이 3000번 포트를 사용 중이라면 `-p 127.0.0.1:3001:3000`처럼 호스트 포트만 변경합니다. 이후 안내의 모든 접속 주소에도 변경한 포트 번호를 사용합니다.

`127.0.0.1:3000`은 해당 PC에서만 서버에 접속하도록 제한하는 설정입니다. 서버에 주문 기능이 포함되어 있으므로 이 제한을 유지합니다.

## 4. 서버 실행 확인

이 단계에서는 서버의 응답 여부를 확인합니다. 확인한 버전의 `/sse`는 토큰 없이도 HTTP 200 응답을 반환하므로 명령줄에 토큰을 입력하지 않습니다. 인증 여부는 6단계의 모의투자 조회로 확인합니다.

macOS:
```bash
curl -sS --max-time 5 -D- -o /dev/null http://127.0.0.1:3000/sse
```

Windows PowerShell (`curl`이 아니라 `curl.exe`, `/dev/null`이 아니라 `NUL`):
```powershell
curl.exe -sS --max-time 5 -D- -o NUL http://127.0.0.1:3000/sse
```

응답 헤더에 `HTTP/1.1 200 OK`와 `content-type: text/event-stream`이 표시되면 서버가 실행 중인 것입니다. SSE는 연결을 유지하므로 `--max-time 5` 옵션에 의해 5초 후 `curl: (28) Operation timed out`이 표시될 수 있습니다. 위 응답 헤더를 확인했다면 정상입니다.

잘못된 토큰을 사용하면 도구 호출 시 `Unauthorized: invalid or missing MCP access token` 오류가 발생합니다. AI 도구에 따라 `Invalid request parameters`로 표시될 수도 있습니다. 오류 메시지는 공식 저장소 버전에 따라 달라질 수 있습니다.

## 5. AI 도구에 연결하기

AI 도구는 `mcp-remote`를 통해 로컬 MCP 서버(`http://127.0.0.1:3000/sse`)에 접속하고 `kis.env`의 토큰을 `Authorization: Bearer` 헤더로 전달합니다. 3단계에서 호스트 포트를 변경했다면 아래 접속 주소도 변경합니다. 일부 환경에서는 `localhost`가 IPv6 주소로 해석되어 연결에 실패할 수 있으므로 `127.0.0.1`을 사용합니다.

### 클로드 데스크톱(Claude Desktop)

클로드 데스크톱에서 설정 → 개발자 → 구성 편집을 선택하면 설정 파일을 열 수 있습니다. 파일을 직접 여는 경우 경로는 다음과 같습니다.
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`

**기존 설정 파일을 백업한 뒤 `mcpServers` 객체에 `kis-trade-mcp` 항목만 추가합니다.** 다른 MCP 서버의 설정은 유지합니다. 설정 파일이 없거나 비어 있는 경우에만 아래 내용을 전체 입력합니다. `YOUR_TOKEN_SAME_AS_ENV`를 `kis.env`의 `MCP_ACCESS_TOKEN` 값으로 변경합니다.

```json
{
  "mcpServers": {
    "kis-trade-mcp": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote",
        "http://127.0.0.1:3000/sse",
        "--header",
        "Authorization: Bearer YOUR_TOKEN_SAME_AS_ENV"
      ]
    }
  }
}
```

설정 파일을 저장한 뒤 클로드 데스크톱을 완전히 종료(파일 → 종료)하고 다시 실행합니다. 채팅창의 커넥터 목록에서 `kis-trade-mcp`가 표시되는지 확인합니다. 실제 도구 호출 여부는 6단계에서 확인합니다.

### Codex CLI

설정 파일은 macOS·Linux의 `~/.codex/config.toml`, Windows의 `%USERPROFILE%\.codex\config.toml`입니다. 기존 파일이 있으면 백업한 뒤 아래 블록을 추가하고, `YOUR_TOKEN_SAME_AS_ENV`를 `kis.env`의 `MCP_ACCESS_TOKEN`과 같은 값으로 바꿉니다.

```toml
[mcp_servers.kis-trade-mcp]
command = "npx"
args = ["-y", "mcp-remote", "http://127.0.0.1:3000/sse", "--header", "Authorization: Bearer YOUR_TOKEN_SAME_AS_ENV"]
startup_timeout_sec = 60
tool_timeout_sec = 120
```

도구 호출 승인은 기본값(수동 확인)을 유지합니다. 서버에는 주문·정정·취소 도구가 포함되어 있으므로 모든 도구에 자동 승인 설정을 적용하지 않습니다. 승인 요청이 불가능한 `codex exec` 등의 무인 실행에서 KIS 도구가 호출되지 않고 웹 검색 결과로 응답한 사례가 있었습니다(2026년 10월, Codex CLI 0.162). 무인 실행이 필요한 경우 실제 도구 목록을 확인한 후 읽기 전용 도구만 허용하고, 주문 관련 도구는 등록하지 않거나 명시적인 승인을 요구하도록 설정합니다. 도구별 승인 설정 방법은 사용 중인 Codex 버전의 문서를 참고합니다.

### Cursor

MCP 설정 화면에 주소 `http://127.0.0.1:3000/sse`와 헤더 `Authorization: Bearer <토큰>`을 입력합니다. 도구 목록이 표시되는지 확인한 뒤 6단계의 모의투자 조회를 진행합니다.

## 6. 동작 확인

AI 도구 채팅창에 "모의계좌로 삼성전자(005930) 현재가를 KIS Trading MCP로 조회해 줘. 조회 시각과 모의 환경 여부도 함께 알려줘"라고 입력합니다.

설치가 완료되었는지 판단하기 위해 다음 항목을 확인합니다.
- KIS Trading MCP의 실제 도구 호출 여부(도구 호출 표시 또는 도구 이름)
- 모의투자(paper) 환경 여부, 종목코드 005930, 조회 시각 및 조회된 현재가

웹 검색 결과나 AI가 추정한 값은 설치 검증 결과로 인정하지 않습니다. 실제 도구 호출이 확인되지 않으면 5단계의 연결 설정과 토큰을 확인합니다. 실전 계좌 항목에 예시 값을 입력한 상태에서 실전 조회를 요청하면 `EGW00304` 등의 오류가 발생할 수 있습니다. 설치 검증에는 실전 조회가 필요하지 않습니다.

## 7. 주문 기능 모의 실습 (선택)

설치 검증은 6단계의 조회 실습으로 완료됩니다. 주문 기능을 확인하려면 모의투자 계좌에서 다음 실습을 별도로 진행합니다.

1. 사용 중인 계좌가 모의계좌인지 먼저 확인합니다.
2. AI 도구에 "모의계좌에서 삼성전자 1주를 현재가보다 20% 낮은 가격으로 지정가 매수 주문을 준비해 줘. 가격은 호가단위에 맞추고, 주문을 보내기 전에 종목·수량·가격·주문 유형을 보여 주고 내 승인을 기다려"라고 입력합니다.
3. 종목, 수량, 가격, 주문 유형을 확인한 뒤 승인합니다. **낮은 가격의 지정가 주문도 장중 급락 시 체결될 수 있습니다.** 모의투자 계좌에서는 실제 자금이 거래되지 않지만 주문의 체결 여부는 확인해야 합니다.
4. 주문번호가 표시되면 "방금 주문의 체결 여부를 조회해 줘"라고 입력하여 접수 및 체결 상태를 확인합니다.
5. 미체결 수량이 남아 있으면 "남은 미체결 수량만 취소해 줘"라고 입력하고 주문을 다시 조회하여 취소 여부를 확인합니다. 이미 체결된 경우에는 체결 상태를 기록합니다.

`CANO` 오류가 발생하면 2026년 10월 27일 수정 사항이 반영된 코드인지 확인합니다. 이전 버전이라면 1단계부터 다시 진행하여 이미지를 빌드합니다.

AI 도구의 정책이나 권한에 따라 주문 기능이 제한될 수 있습니다. 이 경우 증권사 모의투자 화면에서 직접 주문하고, AI 도구로는 조회 기능만 실습합니다.

주문 실습 중 문제가 발생하거나 실습을 종료할 때는 다음 순서로 진행합니다.
1. AI 도구에 정기 실행(스케줄, 루틴)을 설정했다면 먼저 비활성화합니다.
2. 주문체결 조회로 미체결 주문이 남아 있는지 확인하고 필요하면 취소합니다.
3. 서버를 종료합니다. **서버를 종료하거나 컨테이너를 삭제해도 이미 접수된 주문은 취소되지 않습니다.**

## 8. 모의투자 계좌 갱신

모의투자 참가 기간(2026년 10월 화면 기준 3개월)이 만료되어 재신청하면 계좌번호가 변경될 수 있습니다. App Key는 계좌별로 발급되므로 KIS Developers의 [서비스 신청/조회]에서 [추가신청]을 선택하여 새 계좌에 해당하는 키를 발급받습니다. 재신청 후 계좌번호와 발급된 키를 확인하고 변경 사항이 있으면 다음 순서로 갱신합니다.

1. `kis.env`의 `KIS_PAPER_APP_KEY`를 새 값으로 바꿉니다.
2. `KIS_PAPER_APP_SECRET`을 새 값으로 바꿉니다.
3. `KIS_PAPER_STOCK`을 새 모의 계좌번호로 바꿉니다.
4. `docker rm -f kis-trade-mcp`를 실행한 뒤 3단계의 `docker run`으로 컨테이너를 다시 만듭니다.

`--env-file`은 컨테이너를 생성할 때만 읽으므로 `docker restart`만 실행하면 환경 변수의 변경 사항이 반영되지 않습니다. 컨테이너를 재생성하면 기존 컨테이너 내부의 접속 토큰 저장 파일도 삭제됩니다. 단, 연결한 볼륨에 토큰 파일이 저장되어 있으면 남아 있을 수 있으므로 확인합니다.

## 문제가 생겼을 때

아래 표는 오류별 대표 원인과 해결 방법입니다. 해결되지 않으면 API 키, 모의·실전 환경 설정, 서버 코드 버전 및 `docker logs`를 차례로 확인합니다.

| 증상 | 대표 원인 | 해결 |
| --- | --- | --- |
| 컨테이너 시작 직후 종료. 로그에 `MCP_ACCESS_TOKEN must be set when MCP_TYPE is 'sse'` 표시 | 접속 토큰 누락 | `kis.env`에 `MCP_ACCESS_TOKEN`을 입력하고 3단계 재실행 |
| `curl` 연결 거부 | Docker 엔진 미실행 또는 컨테이너 종료 | Docker 엔진 실행 후 `docker ps`로 확인하고 필요 시 3단계 재실행 |
| 서버 실행 중이나 호스트에서 접속 불가 | `MCP_HOST`가 `127.0.0.1`로 설정됨 | `MCP_HOST=0.0.0.0`으로 수정 후 컨테이너 재생성 |
| `/sse`는 200인데 AI 도구에서 `Unauthorized: invalid or missing MCP access token`(도구에 따라 `Invalid request parameters`) | 토큰이 다르거나 헤더 누락(`/sse`는 토큰과 무관하게 200) | `kis.env`와 AI 도구 설정의 토큰이 같은지, 헤더가 `Authorization: Bearer <토큰>`인지 확인 |
| 포트가 이미 사용 중 | 3000번을 다른 프로그램이 점유 | `-p 127.0.0.1:3001:3000`으로 바꾸고 모든 주소도 3001로 |
| 클로드 데스크톱 커넥터 목록에 표시되지 않음 | JSON 문법 오류, 토큰 불일치, 앱이 완전히 종료되지 않음 | 설정 파일 문법 및 토큰 확인 후 파일 → 종료, 앱 재실행 |
| 실전 조회에서 `EGW00304` | 실전 App Secret이 자리표시자 | 정상. 모의 조회로 검증 |
| 주문·정정·취소에서 `order_cash() got an unexpected keyword argument 'CANO'` | 2026-10-27 전에 받은 공식 서버 코드 | 1단계대로 저장소를 새로 받아 이미지를 다시 빌드한 뒤 컨테이너 새로 만들기 |
| `기간이 만료된 token 입니다` (`EGW00123`) | 키 변경 후 이전 토큰 파일이 남아 있거나 2026-10-27 이전 코드에서 실전·모의 환경을 같은 날 호출 | 컨테이너 재생성. 이전 코드 사용 시 저장소를 다시 내려받아 빌드 |
| `모의투자 처리계좌의 ID와 사용자정보가 상이` | 기간이 끝난 모의 계좌의 키 | 8절에 따라 새 계좌와 키로 바꾸기 |
| `INVALID_CHECK_ACNO` (`OPSQ2000`) | 예전 계좌로 받은 키에 새 계좌번호를 사용 | 8절에 따라 새 계좌번호용 키 받기 |
| 정정·취소 가능 주문 조회(`inquire_psbl_rvsecncl`)에서 `OPSQ0002 없는 서비스 코드` | 모의투자에서 지원하지 않는 조회 | 주문체결 조회(`inquire_daily_ccld`)로 미체결 확인(2026-10 확인) |
| AI 에이전트가 첫 명령을 실행하지 못함 | 에이전트 로그인 누락 또는 작업 폴더에 `kis.env` 없음 | 에이전트에 직접 로그인하고 `kis.env`를 생성한 뒤 재실행 |

### 고급 환경: SSH·무인 세션의 Windows, WSL2

일반적인 데스크톱 환경에서는 이 절을 생략합니다.

- Windows의 SSH 또는 무인 세션에서 `docker` 명령이 Docker Desktop에 연결되지 않는 경우: Docker Desktop은 GUI와 named pipe에 의존합니다. WSL2 배포판에 Docker 엔진을 설치한 뒤 해당 환경에서 빌드하고 실행합니다. 배포판 패키지 저장소의 `docker.io`와 Docker 공식 저장소의 Docker CE는 서로 다른 패키지이므로 하나만 설치합니다.
- WSL2의 포트 공유 방식은 네트워크 설정(NAT 모드, 미러 모드 등)에 따라 달라집니다. 기본 설정에서는 배포판별 파일 시스템이 분리되어 있어도 `localhost`를 Windows 호스트와 공유하므로 여러 배포판을 동시에 실행하면 3000번 포트가 충돌할 수 있습니다. 이 경우 배포판별로 다른 호스트 포트(`-p 127.0.0.1:3001:3000` 등)를 지정합니다.

## 보안

- 클로드 데스크톱, Cursor, Codex 등의 설정 파일에 입력한 `MCP_ACCESS_TOKEN`은 평문으로 저장됩니다. 공용 PC를 사용하거나 화면 또는 백업 파일을 공유할 때는 해당 설정 항목을 제거하거나 토큰을 교체합니다.
- `kis.env`의 접근 권한은 본인으로 제한하고 클라우드 동기화 및 화면 공유로 노출되지 않도록 주의합니다.
- 키 또는 토큰 노출이 의심되면 해당 인증 정보를 폐기하고 새 값을 발급받거나 생성합니다. KIS 키는 KIS Developers에서 재발급받고 MCP 접속 토큰은 새 무작위 값으로 교체합니다. 변경한 값을 `kis.env`와 관련 AI 도구 설정에 반영하고 컨테이너를 재생성한 뒤 6단계의 인증 검증을 진행합니다.
- PC를 수리 또는 양도하기 전 컨테이너(`docker rm -f kis-trade-mcp`)와 `kis.env`를 삭제하고 AI 도구 설정 파일에서 `kis-trade-mcp` 항목만 제거합니다. 다른 MCP 서버 설정은 유지합니다.

## 참고

- 공식 저장소: https://github.com/koreainvestment/open-trading-api (MCP/Kis Trading MCP)
- 한국투자증권 공식 연결 안내: 공식 저장소의 "MCP AI 도구 연결 방법.md" (클로드 데스크톱, Cursor)
- Windows의 `curl`과 `curl.exe` 차이: https://learn.microsoft.com/windows/curl/
