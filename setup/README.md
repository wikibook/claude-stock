# KIS Trading MCP 설치·연결 가이드 (사람용)

한국투자증권 KIS Trading MCP 서버를 PC에 설치하고 클로드 데스크톱(Claude Desktop) 같은 AI 도구에 연결하는 방법을 설명합니다. 설치 소요 시간은 컴퓨터 환경에 따라 다릅니다. Claude Code, Claude Cowork, Codex CLI, Cursor CLI처럼 내 컴퓨터에서 명령을 실행하는 AI 에이전트에게 맡기려면 [AGENTS.md](AGENTS.md)의 프롬프트를 붙여 넣습니다. English version: [README.en.md](README.en.md).

이 문서는 사용자의 PC에서 실행되는 로컬 MCP 연결을 기준으로 합니다. 웹 기반 AI 서비스의 연결 요건과 실행 권한은 제품과 요금제에 따라 다릅니다. 이 실습을 위해 로컬 서버를 인터넷에 공개하지 마세요.

## 시작하기 전에

준비물
- Windows 10/11 또는 macOS
- Git (저장소를 내려받는 데 사용)
- Docker Desktop (설치 후 실행 상태). 공식 안내는 Docker Desktop을 권장하지만 필수는 아니며, Colima·OrbStack 같은 다른 Docker 엔진이 돌아가고 있어도 됩니다.
- Node.js (AI 도구 연결에 필요한 `npx` 포함)
- 한국투자증권 모의투자 계좌, KIS Developers에서 발급한 모의용 App Key와 App Secret, HTS ID

꼭 지킬 것
- App Key, App Secret, 계좌번호, HTS ID, MCP 접속 토큰은 안내된 로컬 설정 파일에만 보관합니다. 채팅, 공개 저장소, 화면 캡처에 노출하지 마세요.
- **이 책의 설치 및 주문 실습에는 모의투자 계좌만 사용합니다.** 실전 계좌 항목은 예시의 자리표시자 그대로 둡니다. 실전 키가 없어도 설치와 검증은 끝까지 할 수 있습니다.

## 설치 전에 직접 진행할 작업

다음 작업은 관리자 권한이나 본인 인증이 필요하므로 AI 에이전트에게 맡기지 않고 직접 합니다.
1. Docker 엔진 설치와 첫 실행
2. 한국투자증권 계좌 개설(모의투자 계좌 포함)과 KIS Developers에서 App Key·App Secret 발급
3. AI 도구 설치와 로그인
4. 설정 후 AI 도구를 완전히 종료했다가 다시 켜고 커넥터를 눈으로 확인

## 확인된 버전

이 문서는 아래 조합에서 동작을 확인했습니다. 설치에 실패하면 사용 중인 버전과 비교해 보세요. 공식 저장소는 계속 바뀌므로 최신 main에서의 재시험은 별도로 필요합니다.

| 항목 | 확인한 내용 | 확인일 |
| --- | --- | --- |
| 공식 저장소 | [koreainvestment/open-trading-api](https://github.com/koreainvestment/open-trading-api) main. 2026-10-27 수정([f89a8cc](https://github.com/koreainvestment/open-trading-api/commit/f89a8cc), [3a9be59](https://github.com/koreainvestment/open-trading-api/commit/3a9be59))이 반영된 버전 | 2026-10 |
| 운영체제 | Windows 10/11, macOS | 2026-09 |
| 컨테이너 | Docker Desktop (버전 미기록. 다음 재시험 때 `docker version` 결과를 적습니다) | 2026-09 |
| AI 도구 | Cursor CLI, Codex CLI 0.162(주문·취소 확인), Claude Desktop | 2026-09, 2026-10 |
| 연결 도우미 | `npx -y mcp-remote` 최신 버전(버전 미고정. 문제가 생기면 `npx -y mcp-remote@<버전>`으로 고정) | 2026-10 |

## 1. 저장소 받기와 이미지 만들기

터미널(Windows는 PowerShell, macOS는 터미널)에서 차례로 실행합니다.

```bash
git clone --depth 1 https://github.com/koreainvestment/open-trading-api.git
cd open-trading-api
cd "MCP/Kis Trading MCP"
docker build -t kis-trade-mcp .
```

주문·정정·취소가 `order_cash() got an unexpected keyword argument 'CANO'`로 실패하던 결함과, 같은 날 실전·모의 호출의 접속 토큰 저장 파일이 서로 겹치던 문제는 한국투자증권이 2026-10-27 공식 저장소에서 고쳤습니다(위 표의 커밋). 그래서 패치 없이 그대로 빌드합니다. 이 저장소의 `patches/` 폴더에 있는 파일은 그 이전 버전용이므로 적용하지 않습니다.

2026-10-27 전에 받은 코드로 이미지를 만들었다면 저장소를 새로 받아 이미지를 다시 빌드한 뒤 3단계에서 컨테이너를 새로 만듭니다.

빌드는 몇 분 걸립니다. zip으로 내려받아도 되지만, 한글 파일명 때문에 압축 해제가 실패하면 위처럼 `git clone`을 씁니다.

## 2. 환경 변수 파일 만들기

키와 계좌 정보는 명령줄에 직접 적지 말고 파일 하나에 모읍니다. 클라우드 동기화 폴더나 공개 저장소가 아닌 작업 폴더(예: 내 문서 아래 별도 폴더)에 `kis.env`라는 이름으로 만들고 아래 내용을 채웁니다. 이 저장소의 [kis.env.example](kis.env.example)을 복사해 시작해도 됩니다. AI 에이전트에게 맡길 때는 에이전트를 실행할 그 폴더에 둡니다.

```env
KIS_PAPER_APP_KEY=모의용 App Key
KIS_PAPER_APP_SECRET=모의용 App Secret
KIS_HTS_ID=HTS 아이디
KIS_PAPER_STOCK=모의투자 계좌번호 8자리(모의투자 사이트 [나의계좌] 탭)
KIS_PROD_TYPE=01
MCP_TYPE=sse
MCP_HOST=0.0.0.0
MCP_ACCESS_TOKEN=충분히 긴 무작위 문자열(영문·숫자 30자 이상)
# 실전 계좌 항목은 이 책의 실습에서 쓰지 않습니다. 아래 세 줄은 자리표시자 그대로 둡니다.
KIS_APP_KEY=your_app_key
KIS_APP_SECRET=your_app_secret
KIS_ACCT_STOCK=your_account
```

환경 변수의 주요 설정은 다음과 같습니다.
- `MCP_ACCESS_TOKEN`은 AI 도구가 이 서버에 접속할 때 쓰는 비밀번호입니다. 위 표에서 확인한 버전의 SSE 모드에서는 필수이며, 비워 두면 서버가 켜지자마자 꺼집니다. 비밀번호 생성기 등으로 충분히 긴 무작위 값을 만들고, 화면 공유나 채팅에 복사하지 마세요.
- `MCP_HOST=0.0.0.0`은 컨테이너 **안**의 서버가 모든 인터페이스에서 수신하게 하는 설정입니다. 컨테이너 **밖**으로 열리는 호스트 포트는 3단계에서 `127.0.0.1`에만 공개하므로, 이 둘을 함께 써야 내 컴퓨터에서만 접속할 수 있습니다.
- 선물옵션 계좌 항목(`KIS_ACCT_FUTURE`, `KIS_PAPER_FUTURE`)은 쓰지 않으므로 넣지 않아도 됩니다. 실전 키가 자리표시자여도 서버는 켜지고 모의 조회는 됩니다(2026년 9월 확인).

파일을 만든 뒤에는 본인만 읽을 수 있게 권한을 제한하고, Git이나 메신저에 올리지 마세요.

## 3. 서버 켜기

같은 이름의 컨테이너가 이미 있는지 먼저 확인합니다.

```bash
docker ps -a --filter name=kis-trade-mcp
```

목록이 비어 있으면 아래 명령으로 컨테이너를 만듭니다. Windows PowerShell과 macOS에서 같은 한 줄을 씁니다. `kis.env의 절대경로` 부분은 실제 경로로 바꿉니다(예: Windows `C:\Users\이름\kis\kis.env`, macOS `/Users/이름/kis/kis.env`). 경로에 공백이 있어도 되도록 따옴표를 유지합니다.

```bash
docker run -d --name kis-trade-mcp -p 127.0.0.1:3000:3000 --env-file "kis.env의 절대경로" kis-trade-mcp
docker logs kis-trade-mcp
```

로그 끝에 `Uvicorn running on http://0.0.0.0:3000` 같은 문장이 보이면 정상입니다. 켠 직후에는 이 문장이 아직 안 보일 수 있습니다. 10초쯤 뒤 `docker logs kis-trade-mcp`를 다시 실행하세요.

같은 이름의 컨테이너가 이미 있다면 그 컨테이너의 이미지, 포트, 사용 목적을 먼저 확인합니다. 예전 코드로 만든 것이 아니고 설정도 같다면 `docker start kis-trade-mcp`로 그대로 재사용합니다. 새로 만들어야 할 때만 `docker rm -f kis-trade-mcp`로 지운 뒤 위 명령을 다시 실행합니다. 컨테이너를 지워도 이미 증권사에 접수된 모의 주문은 취소되지 않습니다.

3000번 포트를 다른 프로그램이 쓰고 있으면 `-p 127.0.0.1:3001:3000`처럼 앞 번호만 바꾸고, 이후 나오는 모든 접속 주소의 포트도 3001로 맞춥니다.

`127.0.0.1:3000`은 내 컴퓨터 안에서만 접속되게 묶어 두는 설정입니다. 주문 기능까지 들어 있는 서버이므로 이 제한은 풀지 마세요.

## 4. 잘 켜졌는지 확인하기

서버가 응답하는지만 확인합니다. 확인한 버전에서는 `/sse` 주소가 토큰 없이도 200을 돌려주므로 이 단계에서는 토큰을 명령줄에 넣지 않습니다. 토큰이 맞는지는 6단계의 모의 조회로 확인합니다.

macOS:
```bash
curl -sS --max-time 5 -D- -o /dev/null http://127.0.0.1:3000/sse
```

Windows PowerShell (`curl`이 아니라 `curl.exe`, `/dev/null`이 아니라 `NUL`):
```powershell
curl.exe -sS --max-time 5 -D- -o NUL http://127.0.0.1:3000/sse
```

응답 헤더에 `HTTP/1.1 200 OK`와 `content-type: text/event-stream`이 보이면 서버 기동을 확인한 것입니다. SSE는 연결을 유지하는 방식이므로 `--max-time 5` 때문에 5초 뒤 `curl: (28) Operation timed out`이 나올 수 있으며, 이는 정상입니다.

토큰이 틀리면 AI 도구가 실제로 도구를 호출할 때 `Unauthorized: invalid or missing MCP access token` 오류가 뜹니다. AI 도구에 따라 `Invalid request parameters`로만 보이기도 합니다. 이 동작은 공식 저장소 버전에 따라 달라질 수 있습니다.

## 5. AI 도구에 연결하기

AI 도구는 `mcp-remote`라는 작은 프로그램을 통해 로컬 MCP 서버 `http://127.0.0.1:3000/sse`에 접속하며, `kis.env`의 토큰을 `Authorization: Bearer` 헤더에 실어 보냅니다. 3단계에서 포트를 바꿨다면 아래 모든 주소의 포트도 바꿉니다. 주소는 `localhost`가 아니라 `127.0.0.1`로 적습니다. 환경에 따라 `localhost`가 IPv6 주소로 해석되어 연결이 실패할 수 있기 때문입니다.

### 클로드 데스크톱(Claude Desktop)

설정 파일을 엽니다. Claude Desktop에서 설정 → 개발자 → 구성 편집을 누르면 파일이 열립니다. 직접 찾으려면 아래 위치입니다.
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Windows: `%APPDATA%\Claude\claude_desktop_config.json`

**기존 설정 파일이 있다면 먼저 백업하고, `mcpServers` 객체 안에 `kis-trade-mcp` 항목만 추가합니다.** 이미 등록된 다른 MCP 서버와 설정은 그대로 둡니다. 파일이 아예 없거나 비어 있을 때만 아래 내용 전체를 씁니다. `YOUR_TOKEN_SAME_AS_ENV` 자리에 `kis.env`의 `MCP_ACCESS_TOKEN` 값을 그대로 넣습니다.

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

저장한 뒤 Claude Desktop을 완전히 종료(파일 → 종료)하고 다시 실행합니다. 채팅창의 커넥터 목록에 `kis-trade-mcp`가 보이면 연결된 것입니다.

### Codex CLI

설정 파일은 macOS·Linux의 `~/.codex/config.toml`, Windows의 `%USERPROFILE%\.codex\config.toml`입니다. 기존 파일이 있으면 백업한 뒤 아래 블록을 추가하고, `YOUR_TOKEN_SAME_AS_ENV`를 `kis.env`의 `MCP_ACCESS_TOKEN`과 같은 값으로 바꿉니다.

```toml
[mcp_servers.kis-trade-mcp]
command = "npx"
args = ["-y", "mcp-remote", "http://127.0.0.1:3000/sse", "--header", "Authorization: Bearer YOUR_TOKEN_SAME_AS_ENV"]
startup_timeout_sec = 60
tool_timeout_sec = 120
```

도구 호출 승인은 기본값(수동 확인)을 유지합니다. 이 서버에는 주문·정정·취소 도구가 함께 들어 있으므로, 서버 전체 도구를 자동 승인하는 설정은 넣지 않습니다. `codex exec`처럼 승인을 물을 수 없는 무인 실행에서는 도구 호출이 되지 않고 웹 검색으로 답한 사례가 있었습니다(2026-10, Codex CLI 0.162). 무인 실행이 꼭 필요하면 먼저 실제 도구 목록을 확인한 뒤 읽기 전용(조회) 도구만 허용하고, 주문 관련 도구는 등록하지 않거나 명시적 승인으로 제한합니다. 도구별 승인 설정 방식은 사용 중인 Codex 버전의 문서에서 확인하세요.

### Cursor

MCP 설정 화면에 같은 주소 `http://127.0.0.1:3000/sse`와 같은 헤더 `Authorization: Bearer <토큰>`을 넣습니다. 도구 목록이 보이고 6단계의 모의 조회가 되면 됩니다.

## 6. 동작 확인

AI 도구 채팅창에 "모의계좌로 삼성전자(005930) 현재가를 KIS Trading MCP로 조회해 줘. 조회 시각과 모의 환경 여부도 함께 알려줘"라고 입력합니다.

다음을 모두 확인할 수 있어야 설치 성공입니다.
- 응답이 KIS Trading MCP 도구를 **실제로 호출**했다고 표시한다(도구 호출 표시 또는 도구 이름).
- 모의(paper) 환경, 종목코드 005930, 조회 시각, 조회 결과(현재가)가 함께 나온다.

웹 검색 결과나 AI가 기억으로 추정한 숫자는 성공으로 보지 않습니다. 도구 호출 없이 숫자만 나왔다면 5단계의 연결과 토큰을 다시 확인합니다. 실전 키를 자리표시자로 둔 상태에서 실전 조회를 시키면 `EGW00304` 같은 키 오류가 나는데, 이는 정상이며 모의 조회 성공만으로 설치 검증은 끝입니다.

## 7. 주문 기능 모의 실습 (선택)

조회 실습만으로 설치 확인은 끝납니다. 주문 기능은 별도의 모의 실습이며, 책의 실습 범위에서도 모의투자 계좌에서만 진행합니다.

1. 사용 중인 계좌가 모의계좌인지 먼저 확인합니다.
2. AI 도구에 "모의계좌에서 삼성전자 1주를 현재가보다 20% 낮은 가격으로 지정가 매수 주문을 준비해 줘. 가격은 호가단위에 맞추고, 주문을 보내기 전에 종목·수량·가격·주문 유형을 보여 주고 내 승인을 기다려"라고 입력합니다.
3. 표시된 종목·수량·가격·주문 유형을 검토한 뒤 승인합니다. **낮은 지정가라도 장중 급락 시 체결될 수 있습니다.** 모의계좌이므로 실제 돈이 오가지는 않지만, 체결되지 않는다고 단정하지 않습니다.
4. 주문번호가 나오면 "방금 주문의 체결 여부를 조회해 줘"로 접수·체결 상태를 확인합니다.
5. 미체결 수량이 남아 있으면 "남은 미체결 수량만 취소해 줘"라고 한 뒤 다시 조회해 취소를 확인합니다. 이미 체결됐다면 체결 상태를 기록해 둡니다.

`CANO` 오류가 나면 2026-10-27 전에 받은 코드이니 1단계부터 새로 받아 다시 빌드합니다.

AI 도구의 정책이나 권한에 따라 주문 기능이 제한될 수 있습니다. 이 경우 증권사 모의투자 화면에서 직접 주문하고, AI 도구로는 조회 기능만 실습합니다.

주문 실습 중 문제가 생기거나 실습을 끝낼 때는 다음 순서로 정리합니다.
1. AI 도구에 정기 실행(스케줄, 루틴)을 설정했다면 먼저 비활성화합니다.
2. 주문체결 조회로 미체결 주문이 남아 있는지 확인하고 필요하면 취소합니다.
3. 그다음 서버를 종료합니다. **서버를 끄거나 컨테이너를 지워도 이미 접수된 주문은 취소되지 않습니다.**

## 8. 모의투자 계좌를 다시 받았을 때

모의투자 참가 기간이 끝나 다시 신청하면 계좌번호가 바뀔 수 있습니다(2026-10 화면 기준 3개월). 앱 키는 계좌번호마다 따로 발급되므로 KIS Developers [서비스 신청/조회]에서 [추가신청]을 눌러 새 계좌번호용 키를 받습니다. 재신청 뒤에는 계좌번호와 발급된 키를 확인하고, 바뀐 값이 있으면 다음 순서로 갱신합니다.

1. `kis.env`의 `KIS_PAPER_APP_KEY`를 새 값으로 바꿉니다.
2. `KIS_PAPER_APP_SECRET`을 새 값으로 바꿉니다.
3. `KIS_PAPER_STOCK`을 새 모의 계좌번호로 바꿉니다.
4. `docker rm -f kis-trade-mcp`를 실행한 뒤 3단계의 `docker run`으로 컨테이너를 다시 만듭니다.

`--env-file`은 컨테이너를 만들 때만 읽으므로 `docker restart`만 해서는 바뀌지 않습니다. 컨테이너를 새로 만들면 컨테이너 안에 있던 예전 키의 접속 토큰 저장 파일도 함께 지워집니다. 단, 볼륨을 마운트해서 쓰고 있다면 그 안의 토큰 파일은 남아 있을 수 있으니 직접 확인합니다.

## 문제가 생겼을 때

오류 메시지는 같아도 원인은 여러 가지일 수 있습니다. 아래 표의 원인은 대표적인 경우이며, 해결되지 않으면 키·환경(모의/실전)·서버 코드 날짜·`docker logs`를 차례로 확인합니다.

| 증상 | 대표 원인 | 해결 |
| --- | --- | --- |
| 컨테이너가 켜지자마자 꺼짐. 로그에 `MCP_ACCESS_TOKEN must be set when MCP_TYPE is 'sse'` | 접속 토큰을 넣지 않음 | `kis.env`에 `MCP_ACCESS_TOKEN`을 채우고 3단계를 다시 실행 |
| `curl`이 연결 거부 | Docker 엔진(Docker Desktop 등)이 꺼져 있거나 컨테이너가 죽음 | Docker 엔진 실행 후 `docker ps`로 확인, 없으면 3단계 재실행 |
| 서버는 켜졌는데 밖에서 접속 불가 | `MCP_HOST`가 `127.0.0.1` | `MCP_HOST=0.0.0.0`으로 고치고 컨테이너 재생성 |
| `/sse`는 200인데 AI 도구에서 `Unauthorized: invalid or missing MCP access token`(도구에 따라 `Invalid request parameters`) | 토큰이 다르거나 헤더 누락(`/sse`는 토큰과 무관하게 200) | `kis.env`와 AI 도구 설정의 토큰이 같은지, 헤더가 `Authorization: Bearer <토큰>`인지 확인 |
| 포트가 이미 사용 중 | 3000번을 다른 프로그램이 점유 | `-p 127.0.0.1:3001:3000`으로 바꾸고 모든 주소도 3001로 |
| Claude Desktop 커넥터에 안 보임 | 설정 파일 JSON 오류, 토큰 불일치, 앱을 완전히 종료하지 않음 | 파일 문법 확인(쉼표·따옴표), 토큰 대조, 파일 → 종료 후 재실행 |
| 실전 조회에서 `EGW00304` | 실전 App Secret이 자리표시자 | 정상. 모의 조회로 검증 |
| 주문·정정·취소에서 `order_cash() got an unexpected keyword argument 'CANO'` | 2026-10-27 전에 받은 공식 서버 코드 | 1단계대로 저장소를 새로 받아 이미지를 다시 빌드한 뒤 컨테이너 새로 만들기 |
| `기간이 만료된 token 입니다` (`EGW00123`) | 키를 바꿨는데 예전 토큰 저장 파일이 남았거나, 2026-10-27 전 코드로 같은 날 실전·모의를 섞어 부름 | 컨테이너 새로 만들기(2026-10-27 전 코드면 저장소를 새로 받아 다시 빌드) |
| `모의투자 처리계좌의 ID와 사용자정보가 상이` | 기간이 끝난 모의 계좌의 키 | 8절에 따라 새 계좌와 키로 바꾸기 |
| `INVALID_CHECK_ACNO` (`OPSQ2000`) | 예전 계좌로 받은 키에 새 계좌번호를 사용 | 8절에 따라 새 계좌번호용 키 받기 |
| 정정·취소 가능 주문 조회(`inquire_psbl_rvsecncl`)에서 `OPSQ0002 없는 서비스 코드` | 모의투자에서 지원하지 않는 조회 | 주문체결 조회(`inquire_daily_ccld`)로 미체결 확인(2026-10 확인) |
| AI 에이전트에게 맡겼는데 첫 명령에서 멈춤 | 에이전트(Cursor·Codex·Claude Code) 로그인이 안 됐거나 `kis.env`가 작업 폴더에 없음 | 사람이 먼저 대화형 로그인을 하고 `kis.env`를 만들어 둔 뒤 다시 시작 ([AGENTS.md](AGENTS.md) 상단 참고) |

### 고급 환경: SSH·무인 세션의 Windows, WSL2

일반적인 데스크톱 환경이라면 이 절은 건너뜁니다.

- SSH나 무인 세션의 Windows에서 `docker` 명령이 Docker Desktop에 붙지 못하는 경우: Docker Desktop은 GUI와 named pipe에 의존합니다. WSL2 배포판 안에 Docker 엔진을 설치하고 그 안에서 빌드·실행합니다. 배포판의 패키지 저장소가 제공하는 `docker.io`와 Docker 공식 저장소의 Docker CE는 서로 다른 배포 패키지이며, 둘 중 하나만 설치합니다.
- WSL2는 네트워크 설정(NAT 모드, 미러 모드 등)에 따라 포트 공유 방식이 다릅니다. 기본 설정에서는 배포판의 파일은 분리되어도 `localhost`는 Windows 호스트와 공유되므로, 배포판을 여러 개 띄우면 3000번 포트가 겹칠 수 있습니다. 그때는 배포판마다 다른 호스트 포트(`-p 127.0.0.1:3001:3000` 등)로 공개합니다.

## 보안

- Claude Desktop, Cursor, Codex 등 AI 도구 설정 파일에 넣은 `MCP_ACCESS_TOKEN`은 디스크에 평문으로 남습니다. 공용 PC를 쓰거나 화면·백업을 공유할 때는 설정에서 해당 항목을 지우거나 토큰을 새로 정하세요.
- `kis.env`는 본인만 읽을 수 있게 하고, 클라우드 동기화 폴더와 화면 공유를 피하세요.
- 키 또는 토큰이 노출된 것 같으면 해당 값을 폐기·재발급합니다. KIS 키는 KIS Developers에서 재발급하고, MCP 접속 토큰은 새 값을 정합니다. 새 값을 `kis.env`와 AI 도구 설정 **양쪽**에 반영한 뒤 컨테이너를 새로 만들고 6단계로 인증을 다시 확인합니다.
- 컴퓨터를 수리 맡기거나 넘기기 전에 컨테이너(`docker rm -f kis-trade-mcp`)와 `kis.env`를 지우고, AI 도구 설정 파일에서는 `kis-trade-mcp` 항목만 지웁니다. 다른 MCP 서버 설정은 보존합니다.

## 참고

- 공식 저장소: https://github.com/koreainvestment/open-trading-api (MCP/Kis Trading MCP)
- 한투 공식 연결 안내: 같은 저장소의 "MCP AI 도구 연결 방법.md" (Claude Desktop, Cursor)
- Windows의 `curl`과 `curl.exe` 차이: https://learn.microsoft.com/windows/curl/
