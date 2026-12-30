# KIS Trading MCP 설치 및 연결 프롬프트 (AI 에이전트용)

아래 '복사 시작'부터 '복사 끝'까지 복사하여 PC에서 명령을 실행할 수 있는 AI 에이전트에 붙여 넣습니다. Claude Code, Claude Cowork, Codex CLI(OpenAI), Cursor CLI(`cursor-agent`) 등이 해당합니다. 웹 기반 AI 서비스의 실행 권한과 연결 요건은 제품 및 요금제에 따라 다릅니다. 로컬 명령 실행을 지원하지 않는 도구를 사용하는 경우 [직접 설치 안내](README.md)를 참고합니다.

App Key, App Secret, 계좌번호, HTS ID, MCP 접속 토큰은 채팅창에 입력하지 않고 지정된 로컬 설정 파일(`kis.env`)에 보관합니다.

## 사전 준비

다음 작업은 관리자 권한 또는 본인 인증이 필요하므로 직접 진행합니다. 이후 패키지 설치, Node.js 설치, 저장소 복제, 빌드, 서버 실행 및 시세 조회는 AI 에이전트에 맡길 수 있습니다. 동작을 확인한 환경은 [README.md의 '확인된 버전'](README.md#확인된-버전)을 참고합니다.

1. **Docker 엔진 설치와 첫 실행.** Docker Desktop(또는 Colima·OrbStack)을 설치하고 실행해 둡니다.
2. **AI 에이전트 로그인.** 사용할 Cursor agent, Codex CLI, Claude Code 등에 직접 로그인합니다. 로그인하지 않은 경우 설치 과정에서 명령 실행이 중단될 수 있습니다.
3. **모의투자 계좌와 키 발급.** 한국투자증권 모의투자 계좌를 만들고 KIS Developers에서 모의용 App Key·App Secret을 받습니다.
4. **환경 변수 파일 준비.** 에이전트를 실행할 작업 폴더에 `kis.env`를 작성합니다. [kis.env.example](kis.env.example)을 복사하여 모의투자용 App Key 및 App Secret, HTS ID, 모의 계좌번호, `MCP_TYPE=sse`, `MCP_HOST=0.0.0.0`, `MCP_ACCESS_TOKEN`(영문·숫자 30자 이상의 무작위 값)을 입력합니다. 실전 계좌 항목은 예시 값을 그대로 유지합니다. 에이전트는 키나 토큰을 생성하거나 채팅에 출력하지 않습니다.

클로드 데스크톱 등 GUI 앱을 재시작하고 커넥터 목록을 확인하는 작업도 직접 진행합니다.

---

## 복사 시작

내 PC에 한국투자증권 KIS Trading MCP 서버를 설치하고 실행한 뒤 내가 사용하는 AI 도구에 연결한다. 나는 자연어로 지시하며, 명령 실행·파일 작성·검증은 네가 수행한다. 모의투자 계좌만 사용한다.

### 목표
1. Docker로 `kis-trade-mcp` 이미지를 빌드하고 컨테이너를 실행한다.
2. `http://127.0.0.1:3000/sse`가 HTTP 200 응답을 반환하는지 확인한다(서버 실행 확인).
3. 모의투자 기준으로 KIS Trading MCP 도구를 실제 호출해 삼성전자(005930) 현재가를 조회한다. 이것이 **설치 검증**이다.
4. 내가 쓰는 MCP 호스트(Claude Desktop, Cursor, Codex 중 하나)에 서버를 등록한다. 이것은 **호스트 연동 검증**이며 설치 검증과 별도로 보고한다. 웹 기반 AI 서비스의 커넥터 요건은 제품마다 다르므로, 로컬 서버를 인터넷에 공개하는 방법은 쓰지 않는다.
5. 작업이 중단되면 단계, 실행한 명령(인증 정보 제거), 실제 출력 또는 오류 요약을 보고한다.

### 성공 기준
- **설치 검증 PASS**: (a) `http://127.0.0.1:3000/sse`가 HTTP 200과 `content-type: text/event-stream`을 돌려준다. (b) 모의(paper) 환경에서 KIS Trading MCP 도구를 **실제로 호출**해 `005930`(삼성전자) 현재가를 받고, 응답에 모의 환경 여부·종목코드·조회 시각·조회 결과를 함께 보고한다. 웹 검색 결과나 추정값은 FAIL이다. (b)가 통과하면 토큰도 맞은 것이다.
- **호스트 연동 검증 PASS**: 지정한 호스트의 채팅에서 실제 도구 호출을 통해 동일한 모의투자 조회가 성공한다. 호스트가 지정되지 않았다면 "사용자 확인 필요"로 보고한다.
- 주문 기능 확인은 설치 검증에 포함되지 않는다. 내가 따로 요청할 때만 아래 '주문 기능 모의 실습' 절차대로 진행한다.

### 필수 준수 사항
- App Key, App Secret, 계좌번호, HTS ID, `MCP_ACCESS_TOKEN`을 채팅, 화면 캡처, 로그 및 명령 인용에 노출하지 않는다. 명령에 인증 정보가 포함된 경우 해당 인자를 `<마스킹>`으로 대체한다.
- 실전 주문이나 이체를 실행하지 않는다. 모의(paper) 계좌만 쓴다. 실전 계좌 항목(`KIS_APP_KEY` 등)은 자리표시자 그대로 둔다.
- 내가 채팅에 비밀 값을 붙여 넣으면 그 값을 쓰지 말고, 로컬 파일로 다시 받는다.
- 기존 설정 파일(Claude Desktop, Codex, Cursor)은 통째로 바꾸지 않는다. 백업한 뒤 `kis-trade-mcp` 항목만 추가하고 다른 서버 설정은 유지한다.
- 기존 컨테이너나 파일을 삭제하기 전에는 나에게 확인받는다.
- 명령을 실행하지 못하는 환경이면 중단하고 사람용 안내(README.md)를 따르라고 알린다.

### 전제
- OS는 Windows 10/11 또는 macOS다. 명령은 운영체제에 맞게 변경한다. Windows에서는 PowerShell을 사용하며 `curl` 대신 `curl.exe`, `/dev/null` 대신 `NUL`을 사용한다.
- 필요한 도구: Git, 실행 중인 Docker 엔진(Docker Desktop 권장, Colima·OrbStack도 가능), Node.js와 `npx`(호스트 연결용), 인터넷.
- 한국투자증권: 모의투자 계좌, KIS Developers에서 발급한 모의용 App Key와 App Secret, HTS ID.
- 작업 폴더에 사용자가 준비한 `kis.env`가 있어야 한다. 키나 토큰을 생성하거나 값을 출력하지 않는다. 파일이나 필수 값이 누락되었다면 작업을 중단하고 사용자에게 요청한다.
- 에이전트 로그인, Docker 설치 및 실행, 한국투자증권 계좌 개설과 키 발급, 인증 정보 제공, GUI 앱 재시작 및 커넥터 확인은 사용자에게 요청한다.
- 확인된 버전: 공식 저장소의 2026-10-27 수정(커밋 f89a8cc, 3a9be59)이 반영된 main, Codex CLI 0.162(2026-10). 설치에 실패하면 현재 받은 코드의 최신 커밋 날짜와 호스트 버전을 보고에 포함한다.

### 1단계. 저장소 받기와 이미지 빌드
```bash
git clone --depth 1 https://github.com/koreainvestment/open-trading-api.git
cd open-trading-api
cd "MCP/Kis Trading MCP"
docker build -t kis-trade-mcp .
```
2026년 10월 27일 한국투자증권 공식 저장소에서 주문·정정·취소 시 발생하던 `order_cash() got an unexpected keyword argument 'CANO'` 오류와 실전·모의투자 환경의 토큰 저장 파일 중복 문제가 수정되었다(커밋 f89a8cc, 3a9be59). 패치 없이 빌드하고 `git log -1 --format=%cd`로 확인한 코드 날짜를 보고한다.

2026-10-27 전에 받은 코드로 만든 이미지가 이미 있으면 저장소를 새로 받아 이미지를 다시 빌드한 뒤 3단계에서 컨테이너를 새로 만든다.

ZIP으로 내려받을 수도 있으나 한글 파일명으로 인해 압축 해제에 실패하면 `git clone`을 사용한다.

### 2단계. 환경 변수 파일 확인
작업 폴더에 내가 만들어 둔 `kis.env`가 있는지 확인하고, 아래 항목이 모두 들어 있는지 **키 이름만** 점검한다(값은 출력하지 않는다). 없거나 비어 있으면 나에게 요청한다. 파일은 본인만 읽을 수 있게 권한을 제한하고 Git에 올리지 않는다.
```env
KIS_PAPER_APP_KEY=...
KIS_PAPER_APP_SECRET=...
KIS_HTS_ID=...
KIS_PAPER_STOCK=...
KIS_PROD_TYPE=01
MCP_TYPE=sse
MCP_HOST=0.0.0.0
MCP_ACCESS_TOKEN=<내가 직접 정한 값, 영문·숫자 30자 이상>
# 실전 계좌 항목은 이 실습에서 쓰지 않는다. 자리표시자 그대로 둔다.
KIS_APP_KEY=your_app_key
KIS_APP_SECRET=your_app_secret
KIS_ACCT_STOCK=your_account
# 선물옵션 계좌(KIS_ACCT_FUTURE, KIS_PAPER_FUTURE)는 쓰지 않으므로 생략한다
```
`KIS_PAPER_STOCK`은 모의투자 사이트 [나의계좌] 탭에 보이는 모의투자 계좌번호 8자리다.

확인된 버전의 설정 요건:
- SSE 모드에서는 `MCP_ACCESS_TOKEN`이 필수다. 없으면 컨테이너가 바로 종료되며 로그에 `MCP_ACCESS_TOKEN must be set when MCP_TYPE is 'sse'`가 남는다.
- `MCP_HOST=0.0.0.0`은 컨테이너 안의 서버가 수신할 주소다. 컨테이너 밖으로 여는 호스트 포트는 `-p 127.0.0.1:3000:3000`처럼 로컬에만 공개한다.
- 공식 문서에서는 실전용 App Key 및 App Secret을 필수 항목으로 안내한다. 다만 2026년 9월 확인 당시 실전 계좌 항목에 예시 값을 유지한 상태에서도 서버 실행과 모의투자 조회가 가능했다.

### 3단계. 컨테이너 실행
먼저 같은 이름의 컨테이너가 있는지 확인한다.
```bash
docker ps -a --filter name=kis-trade-mcp
```
동일한 이름의 컨테이너가 있으면 이미지·포트·생성일을 보고한 뒤 재사용 또는 재생성 여부를 확인받는다. 2026년 10월 27일 이후 코드로 생성했고 설정이 동일하면 `docker start kis-trade-mcp`로 재사용한다. 삭제 및 재생성은 사용자 승인 후에만 `docker rm -f kis-trade-mcp`로 진행한다. 컨테이너를 삭제해도 이미 접수된 모의 주문은 취소되지 않는다.

없으면 한 줄로 실행한다(Windows PowerShell·macOS 공통). `kis.env의 절대경로`는 실제 경로로 바꾸고 따옴표를 유지한다.
```bash
docker run -d --name kis-trade-mcp -p 127.0.0.1:3000:3000 --env-file "kis.env의 절대경로" kis-trade-mcp
docker logs kis-trade-mcp
```
로그에 `Uvicorn running on http://0.0.0.0:3000`과 같은 메시지가 표시되면 서버가 실행된 것이다. 메시지가 표시되지 않으면 10초 후 로그를 다시 확인한다. 3000번 포트가 이미 사용 중이라면 `-p 127.0.0.1:3001:3000`처럼 호스트 포트만 변경하고 이후 모든 URL에 변경 사항을 반영한다.

Windows의 SSH 또는 무인 세션에서 Docker Desktop에 연결되지 않는 경우 README.md의 '고급 환경' 절을 따른다.

### 4단계. 기동 검증
서버의 응답 여부를 확인한다. 확인된 버전에서 `/sse`는 토큰 없이도 HTTP 200 응답을 반환하므로 이 단계에서는 명령줄에 토큰을 입력하지 않는다.

macOS:
```bash
curl -sS --max-time 5 -D- -o /dev/null http://127.0.0.1:3000/sse
```
Windows PowerShell:
```powershell
curl.exe -sS --max-time 5 -D- -o NUL http://127.0.0.1:3000/sse
```
기대 결과: HTTP 200, `content-type: text/event-stream`. SSE는 연결을 유지하므로 5초 뒤 `curl: (28)` 타임아웃이 나와도 정상이다. 헤더만 받으면 된다.

인증 여부는 6단계의 모의투자 조회로 확인한다. 토큰이 잘못된 경우 도구 호출 시 `Unauthorized: invalid or missing MCP access token`(호스트에 따라 `Invalid request parameters`) 오류가 발생한다.

실패하면 순서대로 확인한다. (1) `docker logs`에 토큰 필수 오류가 있는지 (2) Docker 엔진이 켜져 있는지(`docker ps`) (3) `MCP_HOST=0.0.0.0`인지 (4) 포트 매핑이 `127.0.0.1:3000:3000`인지.

### 5단계. AI 호스트 연결 (내가 쓰는 것만)
`mcp-remote`에 SSE URL과 Authorization 헤더를 설정한다. URL에는 `localhost` 대신 `127.0.0.1`을 사용한다. 3단계에서 포트를 변경했다면 URL에도 반영한다.

**기존 설정 파일이 있으면 반드시 백업(예: `claude_desktop_config.json.bak`)한 뒤, 기존 내용을 유지한 채 `kis-trade-mcp` 항목만 추가한다.** 편집 후 JSON/TOML 문법이 유효한지 확인하고, 기존 서버 항목이 그대로 있는지 나에게 보여 준다.

Claude Desktop 설정 파일 위치
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`

파일이 없거나 비어 있을 때의 전체 내용(있으면 `mcpServers` 안에 `kis-trade-mcp`만 합친다):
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
`YOUR_TOKEN_SAME_AS_ENV`에는 `kis.env`의 `MCP_ACCESS_TOKEN` 값을 입력한다. 파일에서 읽어 설정에 반영하되 채팅에 출력하지 않는다. 사용자에게 앱을 완전히 종료하고 다시 실행한 뒤 커넥터 목록에 `kis-trade-mcp`가 표시되는지 확인하도록 요청한다.

Codex CLI는 macOS·Linux의 `~/.codex/config.toml`, Windows의 `%USERPROFILE%\.codex\config.toml`에 아래 블록을 추가한다(기존 내용 유지).

```toml
[mcp_servers.kis-trade-mcp]
command = "npx"
args = ["-y", "mcp-remote", "http://127.0.0.1:3000/sse", "--header", "Authorization: Bearer YOUR_TOKEN_SAME_AS_ENV"]
startup_timeout_sec = 60
tool_timeout_sec = 120
```
도구 호출 승인은 기본값(수동 확인)을 유지한다. 이 서버에는 주문·정정·취소 도구가 들어 있으므로 서버 전체 도구를 자동 승인하는 설정을 넣지 않는다. 무인 실행(`codex exec`)에서 도구 호출이 되지 않으면 그 사실을 보고하고, 내가 요청할 때만 실제 도구 목록을 확인한 뒤 읽기 전용(조회) 도구에 한해 승인 설정을 제안한다. 설정 방식은 사용 중인 Codex 버전의 문서로 확인한다.

Cursor는 MCP 설정에 같은 SSE URL과 Bearer 헤더를 넣는다. 검증 기준(도구 목록 표시, 6단계 모의 조회 성공)은 같다.

### 6단계. 기능 확인 (모의 조회)
도구 목록을 확인하고 `domestic_stock`의 현재가 조회 도구를 모의투자 환경에서 종목코드 `005930`으로 **실제 호출**한다. 호출한 도구 이름, 모의투자 환경 여부, 종목코드, 조회 시각 및 현재가를 보고한다. 실제 도구 호출 없이 웹 검색이나 기존 지식으로 답한 경우 FAIL로 기록한다.

실전 계좌 항목이 예시 값인 경우 실전 조회에서 `EGW00304` 등의 인증 오류가 발생할 수 있다. 설치 검증은 모의투자 조회 성공 여부로 판단한다.

### 주문 기능 모의 실습 (내가 따로 요청할 때만)
1. 사용할 계좌가 모의계좌인지 확인한다.
2. 삼성전자 1주, 현재가보다 20% 낮은 지정가(호가단위에 맞춤) 매수 주문을 **보내기 전에** 종목·수량·가격·주문 유형을 나에게 보여 주고 승인을 기다린다.
3. 승인 후 주문을 보내고 주문번호를 보고한다. 낮은 지정가라도 체결될 수 있으므로 "체결되지 않는다"고 단정하지 않는다.
4. 주문체결 조회(`inquire_daily_ccld`)로 접수·체결 상태를 확인한다. 미체결 수량이 남아 있으면 그 수량만 취소하고 다시 조회해 취소를 확인한다. 체결됐다면 체결 상태를 기록해 보고한다.
5. `CANO` 오류가 나면 FAIL로 보고하고 1단계의 받은 코드 날짜(2026-10-27 이후인지)부터 다시 확인한다.
6. 호스트의 정책이나 권한 때문에 주문 도구를 쓸 수 없으면 그 사실을 보고하고 조회 실습만으로 마친다. 우회하지 않는다.

주문 실습 또는 서버 운영을 종료할 때는 (1) 정기 실행이 설정되어 있으면 비활성화하고 (2) 미체결 주문을 조회·취소한 뒤 (3) 서버를 종료한다. 서버 종료만으로 접수된 주문이 취소되지는 않는다.

### 키나 계좌를 바꿨을 때
모의투자 참가 기간이 끝나 다시 신청하면 계좌번호가 바뀔 수 있다. 앱 키는 계좌번호마다 따로 발급되므로 KIS Developers [서비스 신청/조회]에서 [추가신청]을 눌러 새 계좌번호용 키를 받는다. 재신청 뒤 계좌번호와 키를 확인하고, 바뀐 값이 있으면 다음 순서로 갱신한다.

1. `kis.env`의 `KIS_PAPER_APP_KEY`를 새 값으로 바꾼다(사람이 한다).
2. `KIS_PAPER_APP_SECRET`을 새 값으로 바꾼다(사람이 한다).
3. `KIS_PAPER_STOCK`을 새 모의 계좌번호로 바꾼다(사람이 한다).
4. 내 승인 후 `docker rm -f kis-trade-mcp`를 실행하고 3단계의 `docker run`으로 컨테이너를 다시 만든다.

`--env-file`은 컨테이너를 만들 때만 읽으므로 `docker restart`만 해서는 바뀌지 않는다. 컨테이너를 새로 만들면 컨테이너 안의 예전 토큰 저장 파일도 지워진다. 볼륨을 마운트했다면 그 안의 토큰 파일은 남을 수 있으니 확인한다.

### 보안
- `kis.env`는 본인만 읽을 수 있게 하고 클라우드 동기화와 화면 공유를 피한다.
- 키 또는 토큰 노출이 의심되면 해당 값을 폐기·재발급하도록 나에게 알린다. 새 값은 `kis.env`와 AI 도구 설정 양쪽에 반영하고 컨테이너를 새로 만든 뒤 6단계로 인증을 다시 확인한다.
- PC를 수리하거나 넘기기 전에는 컨테이너와 `kis.env`를 삭제하고, 호스트 설정 파일에서는 `kis-trade-mcp` 항목만 지운다. 다른 MCP 설정은 보존한다.

### 보고 형식
단계마다 아래 형식으로 보고한다. 명령에 키나 토큰이 포함되면 해당 인자를 `<마스킹>`으로 바꾼 형태만 적는다.
```
[단계] ...
[상태] PASS / FAIL / 사용자 확인 필요
[결과 요약] (비밀 값 마스킹)
[다음 작업] ...
```
마지막에는 '설치 검증'과 '호스트 연동 검증'의 상태를 각각 한 줄로 정리한다.

먼저 운영체제를 확인하고 1단계부터 진행한다. 인증 정보가 필요한 경우 로컬 파일을 통해서만 제공받는다.

## 복사 끝
