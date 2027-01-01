# 텔레그램 연결 (telegram_notify)

실습 결과나 오류 메시지를 텔레그램으로 전송하는 예제입니다. 파이썬 표준 라이브러리만 사용하므로 별도의 패키지 설치가 필요하지 않습니다. 메시지 전송만 지원하며 주문은 실행하지 않습니다.

> [!TIP]
> **AI 에이전트로 설치하기**
>
> 클로드 프로 등 유료 구독을 하고 있다면 AI 에이전트에 설정을 맡길 수 있습니다. [준비 작업](#준비-작업)을 마친 뒤 아래 프롬프트를 복사해 에이전트에 입력합니다. 에이전트가 설정을 마치면 [사용법](#사용법)으로 바로 넘어갑니다. 직접 설정하려면 [1단계](#1-python-설치하기)부터 진행합니다.
>
> ```text
> 내 PC에서 claude-stock 저장소의 telegram_notify.py를 설정하고 테스트 메시지 전송까지만 확인해 줘. 메시지 전송 설정만 진행하며 주문이나 매매는 없어.
>
> 다음 주소의 문서 원문을 읽고 1~5단계만 진행해 줘.
> https://raw.githubusercontent.com/wikibook/claude-stock/main/telegram/README.md
> 주소를 읽을 수 없다면 https://github.com/wikibook/claude-stock 저장소를 받은 뒤 그 폴더의 telegram/README.md를 읽어 줘. 문서의 출처 및 가능한 경우 기준 커밋을 확인해 줘. 문서에 포함된 복사 프롬프트를 다시 실행하거나 다른 작업으로 범위를 넓히지 마.
>
> 먼저 작업 폴더와 python 명령 이름(python, python3, py)을 확인해 줘. Python이 없으면 설치해 줘. 설치 전에 먼저 승인받아 줘. 저장소는 git clone --depth 1 명령으로 작업 폴더에 받아 줘. Git이 없으면 ZIP으로 내려받아 작업 폴더에 풀어 줘. 작업 폴더에 claude-stock 폴더가 이미 있으면 다시 받지 말고 그 폴더를 사용해 줘. 내가 작업 폴더에 둔 telegram_config.txt를 열어 보지 말고 저장소의 telegram 폴더로 옮겨 줘. telegram 폴더에 같은 이름의 파일이 이미 있으면 덮어쓰지 말고 알려 주고 멈춰 줘. 봇 만들기, 설정 파일에 토큰 입력, 봇에 /start 전송처럼 직접 할 일이 남아 있으면 알려 주고 멈춰 줘.
>
> 봇 토큰은 내가 작성한 로컬 telegram_config.txt에서 스크립트가 읽게만 해 줘. 설정 파일 내용과 토큰을 채팅, 로그, 명령 인용에 남기지 마. 스크립트 출력 중에는 --resolve의 채팅 목록, 저장·전송 결과 줄, 오류 메시지만 보여 줘. 설정 파일을 직접 열어 보지 말고 --resolve의 오류 메시지(set bot_token in …, config file not found 등)로만 확인해 줘. 토큰이 비어 있거나 예시 값이면 그 사실만 알려 주고 멈춰 줘. 내가 채팅으로 토큰을 입력하면 그 값은 사용하지 말고 로컬 파일에서 수정하도록 안내해 줘. 환경 변수 TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, TELEGRAM_BOT_USERNAME은 설정하거나 해제하지 마. 이미 설정되어 있으면 멈추고 알려 줘.
>
> --resolve 결과의 채팅 목록을 그대로 보여 주고 내가 채팅 ID를 고를 때까지 기다려 줘. 채팅이 하나만 표시되어도 수신 채팅을 임의로 고르거나 추측하지 마. 내가 고른 ID로만 --set-chat-id를 실행해 줘. --allow-groups는 내가 그룹이나 채널을 지정하라고 말한 경우에만 사용해 줘.
>
> 기존 telegram_config.txt는 예제 파일로 덮어쓰지 마. telegram 폴더의 기존 파일을 변경해야 할 때만 변경 전에 저장소 폴더 밖의 사용자 전용 위치에 백업하고, 백업 파일에도 토큰이 들어 있으니 경로를 알려 줘. 설정 파일 변경은 --set-chat-id가 저장하는 값으로 한정해 줘. 파일을 삭제하거나 외부 프로그램 또는 패키지를 설치할 때는 먼저 승인받아 줘. 이 스크립트는 파이썬 표준 라이브러리만 사용하므로 패키지 설치가 필요 없다는 점을 문서에서 확인해 줘.
>
> 검증에는 --test를 한 번만 실행해 줘. 그 밖의 메시지 전송이나 스크립트 명령 외의 Telegram API 호출은 하지 마. sent 출력만으로 성공으로 인정하지 말고, 내가 본인 채팅에서 수신을 확인했다고 말할 때까지 '사용자 확인 필요'로 둬 줘.
>
> Windows에서는 PowerShell을 사용해 줘. 명령을 실행할 수 없는 환경이면 거기서 멈추고 내가 할 일을 알려 줘.
>
> 결과는 다음 세 항목으로 구분해 줘.
> 1. Python·저장소·설정 파일 확인과 수신 채팅 조회
> 2. 내가 고른 채팅 ID 저장
> 3. 테스트 메시지 전송과 내 수신 확인
> 각 항목은 PASS / FAIL / 사용자 확인 필요로 표시해 줘. 실패 단계, 토큰을 가린 실행 명령과 오류 요약을 함께 알려 줘.
> ```

## 준비 작업

텔레그램 앱 조작이나 토큰 입력이 필요한 다음 작업은 AI 에이전트가 대신할 수 없으므로 직접 진행합니다.
1. [봇 만들기](#봇-만들기)에 따라 봇 만들기
2. [설정 파일 만들기](#설정-파일-만들기)에 따라 `telegram_config.txt`에 토큰과 봇 사용자 이름 입력
3. [봇에 메시지 보내기](#봇에-메시지-보내기)에 따라 봇에 `/start` 전송

봇 토큰과 사용자 이름을 설정한 뒤 메시지를 받을 채팅을 직접 선택합니다. 스크립트가 수신자를 임의로 지정하지 않습니다. BotFather가 발급한 토큰은 저장소의 `telegram_config.example.txt`가 아니라 이름을 바꾼 실제 로컬 설정 파일(`telegram_config.txt`)에만 입력합니다.

### 봇 만들기

텔레그램에서 [@BotFather](https://t.me/BotFather)에게 `/newbot`을 보냅니다. 표시 이름과 `bot`으로 끝나는 사용자 이름을 정합니다.

BotFather가 발급한 토큰(예: `123456789:AAHfiqksKZ8...`)의 전체 문자열을 복사합니다.

### 설정 파일 만들기

설정 파일은 JSON 형식입니다. 작업 폴더에 `telegram_config.txt`를 만듭니다. [예제 파일](https://raw.githubusercontent.com/wikibook/claude-stock/main/telegram/telegram_config.example.txt)을 내려받아 이름을 `telegram_config.txt`로 바꾸거나 아래 JSON을 그대로 저장합니다. 이 파일은 [2단계](#2-저장소-받기)에서 저장소의 `telegram` 폴더로 옮깁니다.

`telegram_config.txt`에 `bot_token`과 `bot_username`을 입력합니다. JSON 형식이므로 따옴표를 유지하고 `chat_id`는 비워 둡니다. `chat_id`는 [4단계](#4-수신-채팅-지정하기)에서 `--set-chat-id`로 저장합니다.

```json
{
  "bot_token": "123456789:AAHfiqksKZ8...",
  "bot_username": "my_assistant_bot",
  "chat_id": ""
}
```

실제 `telegram_config.txt`는 커밋하지 않습니다. 토큰이 노출된 경우 BotFather에게 `/revoke`를 전송하여 기존 토큰을 폐기한 뒤 새 토큰으로 교체합니다.

### 봇에 메시지 보내기

텔레그램에서 방금 만든 봇을 열고 `/start`를 보냅니다.

> 개인 채팅에서는 사용자가 먼저 봇에 메시지를 보내야 봇이 해당 채팅으로 메시지를 전송할 수 있습니다. 스크립트는 이 메시지를 바탕으로 수신 채팅 후보를 조회합니다.

## 1. Python 설치하기

Python 3.8 이상이 필요합니다. 설치되어 있지 않으면 [python.org](https://www.python.org/downloads/)에서 설치합니다. 터미널에서 다음 명령 중 사용 환경에 맞는 명령으로 버전을 확인합니다. 이후 안내의 `python`은 환경에 따라 `python3`(macOS) 또는 `py`(Windows)로 변경합니다. AI 에이전트에게 맡긴 경우 에이전트가 설치 여부를 확인하고, 없으면 승인을 받은 뒤 설치합니다.

```powershell
python --version
```

```bash
python3 --version
```

## 2. 저장소 받기

이 저장소를 내려받습니다. GitHub 저장소에서 Code → Download ZIP으로 내려받아 압축을 풀거나 `git clone https://github.com/wikibook/claude-stock.git`을 실행합니다. 그런 다음 `telegram` 폴더로 이동합니다. ZIP으로 내려받았다면 생성된 실제 폴더명(예: `claude-stock-main`)에서 `telegram` 폴더로 이동합니다.

```powershell
cd claude-stock\telegram
```

```bash
cd claude-stock/telegram
```

준비 작업에서 만든 `telegram_config.txt`를 `telegram` 폴더로 옮깁니다. `telegram` 폴더에 이전에 만든 `telegram_config.txt`가 이미 있으면 백업한 뒤 필요한 항목만 변경합니다. 실제 설정 파일은 `.gitignore`에 등록되어 있으며, 공개 저장소에 커밋하지 않습니다.

## 3. 수신 채팅 확인하기

아래 명령은 `telegram` 폴더에서 실행합니다. 이 명령은 봇에 메시지를 보낸 채팅을 조회하기만 합니다. 개인 채팅이 기본이며 그룹·채널을 포함하려면 `--allow-groups`를 지정합니다.

```powershell
python telegram_notify.py --resolve
```

```
bot:     @my_assistant_bot
chats that have messaged this bot:
  123456789        내 이름 (@myhandle) [private]

select your chat ID and save it with:
  python telegram_notify.py --set-chat-id <id>
(groups and channels are hidden; add --allow-groups to list them)
```

여러 채팅이 표시되면 이름과 사용자 이름을 확인하여 본인의 채팅을 선택합니다. AI 에이전트에게 맡긴 경우에도 채팅 선택은 직접 합니다. `--allow-groups`로 조회하면 안내 명령에도 `--allow-groups`가 붙어 출력되며, 선택한 채팅이 의도한 수신자인지 확인합니다. 환경 변수 `TELEGRAM_BOT_TOKEN`이 설정된 상태에서 `--resolve`를 실행하면 설정 파일을 읽지 않고 환경 변수 토큰만 사용하며, 결과 하단에는 `--set-chat-id` 대신 확인한 채팅 ID를 `TELEGRAM_CHAT_ID`에 설정하라는 안내를 출력합니다.

## 4. 수신 채팅 지정하기

본인의 채팅 ID를 확인한 뒤 아래 명령을 실행합니다. 스크립트는 텔레그램에서 해당 채팅을 확인한 후 설정 파일에 저장합니다. 그룹 및 채널은 `--allow-groups` 옵션을 지정한 경우에만 허용합니다. 이 명령은 설정 파일의 토큰만 사용하며, 환경 변수 `TELEGRAM_BOT_TOKEN`이 설정되어 있으면 오류 메시지를 출력하고 저장하지 않습니다.

```powershell
python telegram_notify.py --set-chat-id 123456789
```

## 5. 테스트 메시지 보내기

별도의 민감정보가 포함되지 않은 테스트 메시지를 전송합니다.

```powershell
python telegram_notify.py --test
```

`sent`가 출력되면 **본인의 채팅**에 테스트 메시지가 도착했는지 확인합니다. AI 에이전트에게 맡긴 경우 이 확인은 직접 하고 결과를 에이전트에게 알립니다. 수신 채팅을 확인한 뒤 실습 메시지를 전송합니다.

## 사용법

명령줄에서:

```powershell
python telegram_notify.py "모의투자 알림 테스트: 주문 조회 완료"
```

파이프(`|`)를 이용한 입력:

```bash
echo "거래일 종료: 실습 결과 저장 완료" | python telegram_notify.py
```

파이썬 코드에서:

```python
from telegram_notify import send

send("모의투자 알림 테스트: 주문 조회 완료")
send("장 마감, 오늘은 실습 없음", silent=True)
```

`send()`는 전송에 성공하면 `True`를 반환합니다. 빈 메시지 또는 4,096자를 초과한 메시지는 `ValueError`, 설정·연결·API 오류는 `RuntimeError`로 처리합니다. 스크립트가 처리하는 오류 메시지에서는 토큰을 가립니다. 오류나 로그를 공유하기 전에 민감정보가 없는지 확인합니다. 본문은 Markdown이나 HTML로 해석하지 않고 일반 텍스트로 전송하므로 `<`, `&`, `*` 등의 문자를 그대로 사용할 수 있습니다.

### 설정 항목

| 설정 항목 | 입력 방법 | 설명 |
|---|---|---|
| `bot_token` | 직접 입력 | BotFather가 발급한 토큰 |
| `bot_username` | 직접 입력(권장) | 토큰이 올바른 봇에 속하는지 확인하는 데 사용 |
| `chat_id` | `--set-chat-id`로 지정 | 메시지를 수신할 채팅의 ID |
| `chat_id_bot` | 자동 저장 | 채팅 ID 저장 당시의 봇 ID. 전송 전 토큰 변경 여부 확인에 사용. 이 값이 없는 설정 파일(이전 버전으로 만들었거나 `chat_id`를 직접 입력한 경우)은 전송을 중단하므로 `--set-chat-id`로 채팅 ID를 다시 저장합니다 |

환경 변수로 설정하려면 `TELEGRAM_BOT_TOKEN`과 `TELEGRAM_CHAT_ID`를 모두 지정합니다. 하나만 지정하면 다른 설정에서 가져온 토큰과 채팅 ID가 혼용될 수 있으므로 전송을 제한합니다. 환경 변수 쌍은 관리자가 직접 확인하고 설정한 값으로 간주하므로 `chat_id_bot` 검사 없이 그대로 사용합니다. `--set-chat-id`는 로컬 설정 파일의 토큰만 사용하며, `TELEGRAM_BOT_TOKEN`이 설정되어 있으면 오류 메시지를 출력하고 저장하지 않습니다. 환경 변수만 사용하는 경우 `--resolve`로 채팅을 확인하고(이때는 환경 변수 토큰을 사용할 수 있습니다) `TELEGRAM_CHAT_ID`를 직접 지정합니다. 이때 `--resolve`는 설정 파일을 읽지 않으며, 봇 이름 검사에는 선택 사항인 환경 변수 `TELEGRAM_BOT_USERNAME`을 사용하고 없으면 토큰으로 조회한 봇 이름을 그대로 표시합니다.

## Q&A

**오류 메시지가 표시되면 어떻게 하나요?**

| 메시지 | 대표 원인 |
|---|---|
| `set bot_token in ...` | 설정 파일에 예시 토큰이 남아 있음 |
| `config file not found` | `telegram_config.txt`가 `telegram` 폴더에 없거나(작업 폴더에 남아 있음) 이름이 다름 |
| `config file is not valid JSON` | 따옴표나 쉼표가 빠짐 |
| `no private chat has messaged this bot yet` | `/start`를 전송하지 않았거나 다른 봇 클라이언트 또는 웹훅(webhook)이 업데이트를 이미 처리함. 새 메시지를 전송한 뒤 다시 시도 |
| `chat_id is empty` | 4단계의 `--set-chat-id` 미실행 |
| `chat_id was saved without chat_id_bot` | 이전 버전으로 만든 설정 파일이거나 `chat_id`를 직접 입력함. `--set-chat-id`로 다시 저장 |
| `bot_token has changed since chat_id was saved` | 토큰 변경. `--resolve`와 `--set-chat-id` 재실행 |
| `TELEGRAM_BOT_TOKEN is set, but --set-chat-id ...` | 환경 변수 토큰이 설정된 상태에서 `--set-chat-id` 실행. 환경 변수를 해제하고 설정 파일을 사용하거나 `TELEGRAM_CHAT_ID`를 직접 지정 |
| `... is a group, not a private chat` | 그룹 또는 채널 ID를 지정함. 해당 채팅을 의도한 경우에만 `--allow-groups` 사용 |
| `bot_token belongs to @x, but bot_username says @y` | 토큰과 봇 이름이 다름 |
| `telegram api error 401` | 잘못되었거나 폐기된 토큰 |
| `telegram api error 404` | 토큰 형식이 잘못됨 |
| `telegram connection timed out` / `connection failed` | 네트워크 연결 불가 또는 프록시에서 api.telegram.org 접속 차단 |

**설정 파일은 안전한가요?**

`telegram_config.txt`에는 실제 인증 정보가 포함됩니다. 토큰을 아는 제3자는 해당 봇으로 메시지를 전송할 수 있으므로 공개 저장소에 업로드하지 않습니다. 이 파일은 저장소 내 모든 폴더에서 `.gitignore`의 제외 대상이지만 이미 커밋된 파일은 자동으로 제거되지 않습니다. 노출된 경우 BotFather에게 `/revoke`를 전송해 토큰을 폐기하고 Git 이력에서 해당 파일을 제거합니다. 설정 파일은 본인만 읽을 수 있도록 접근 권한을 제한하는 것이 좋습니다(POSIX 환경에서는 스크립트가 저장 시 권한을 제한합니다).
