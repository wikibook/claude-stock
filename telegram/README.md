# 텔레그램 알림 (telegram_notify)

실습 결과나 오류 메시지를 텔레그램으로 전송하는 예제입니다. 파이썬 표준 라이브러리만 사용하므로 별도의 패키지 설치가 필요하지 않습니다. 메시지 전송만 지원하며 주문은 실행하지 않습니다. English version: [README.en.md](README.en.md).

## 준비

- Python 3.8 이상. 터미널에서 다음 명령 중 사용 환경에 맞는 명령으로 버전을 확인합니다. 이후 안내의 `python`은 환경에 따라 `python3`(macOS) 또는 `py`(Windows)로 변경합니다.

```powershell
python --version
```

```bash
python3 --version
```

- 이 저장소를 내려받은 뒤 `telegram` 폴더로 이동합니다.

```powershell
cd claude-stock\telegram
```

```bash
cd claude-stock/telegram
```

## 설정

봇 토큰과 사용자 이름을 입력한 뒤 채팅 후보를 조회하여 수신자를 직접 지정합니다. 수신 채팅은 자동으로 선택되지 않습니다.

### 1. 봇 만들기

텔레그램에서 [@BotFather](https://t.me/BotFather)에게 `/newbot`을 보냅니다. 표시 이름과 `bot`으로 끝나는 사용자 이름을 정합니다.

BotFather가 발급한 토큰(예: `123456789:AAHfiqksKZ8...`)의 전체 문자열을 복사합니다.

### 2. 설정 파일 만들기

예제 파일을 복사한 뒤 설정값을 입력합니다. 실제 설정 파일은 `.gitignore`에 등록되어 있으며, 공개 저장소에 커밋하지 않습니다.

Windows (PowerShell):
```powershell
Copy-Item telegram_config.example.txt telegram_config.txt
```

macOS:
```bash
cp telegram_config.example.txt telegram_config.txt
```

`telegram_config.txt`에 `bot_token`과 `bot_username`을 입력합니다. JSON 형식이므로 따옴표를 유지하고 `chat_id`는 비워 둡니다.

```json
{
  "bot_token": "123456789:AAHfiqksKZ8...",
  "bot_username": "my_assistant_bot",
  "chat_id": ""
}
```

실제 `telegram_config.txt`는 커밋하지 않습니다. 토큰이 노출된 경우 BotFather에게 `/revoke`를 전송하여 기존 토큰을 폐기한 뒤 새 토큰으로 교체합니다.

### 3. 봇에 메시지 보내기

텔레그램에서 방금 만든 봇을 열고 `/start`를 보냅니다.

> 개인 채팅에서는 사용자가 먼저 봇에 메시지를 보내야 봇이 해당 채팅으로 메시지를 전송할 수 있습니다. 스크립트는 이 메시지를 바탕으로 수신 채팅 후보를 조회합니다.

### 4. 수신 채팅 확인 및 지정

다음 명령으로 봇에 메시지를 보낸 채팅 후보를 조회합니다. 설정 파일 저장이나 메시지 전송은 수행하지 않습니다.

```powershell
python telegram_notify.py --resolve
```

```
bot:     @my_assistant_bot
chats that have messaged this bot:
  123456789        내 이름 (@myhandle) [private]

select your chat ID and save it with:
  python telegram_notify.py --set-chat-id <id>
```

기본적으로 개인 채팅만 표시됩니다. 그룹이나 채널을 수신 대상으로 지정하려면 `--allow-groups` 옵션을 사용합니다. 후보가 여러 개라면 이름과 사용자 이름을 확인하여 본인의 채팅을 선택합니다.

본인 채팅의 ID를 확인한 뒤 아래 명령으로 저장합니다. 스크립트는 텔레그램에서 해당 채팅을 확인한 후 설정 파일에 저장합니다. 그룹 및 채널은 `--allow-groups` 옵션을 지정한 경우에만 허용합니다.

```powershell
python telegram_notify.py --set-chat-id 123456789
```

### 5. 테스트 메시지 보내기

별도의 민감정보가 포함되지 않은 테스트 메시지를 전송합니다.

```powershell
python telegram_notify.py --test
```

`sent`가 출력되면 **본인의 채팅**에 테스트 메시지가 도착했는지 확인합니다. 수신 채팅을 확인한 뒤 실습 메시지를 전송합니다.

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

`send()`는 전송 성공 시 `True`를 반환합니다. 메시지가 비어 있거나 4,096자를 초과하면 `ValueError`, 설정 파일·네트워크·텔레그램 API 관련 오류가 발생하면 `RuntimeError` 예외를 발생시킵니다. 오류 메시지는 토큰을 마스킹하여 출력합니다. 본문은 Markdown이나 HTML로 해석하지 않고 일반 텍스트로 전송하므로 `<`, `&`, `*` 등의 문자를 그대로 사용할 수 있습니다.

## 설정 항목

| 설정 항목 | 입력 방법 | 설명 |
|---|---|---|
| `bot_token` | 직접 입력 | BotFather가 발급한 토큰 |
| `bot_username` | 직접 입력(권장) | 토큰이 올바른 봇에 속하는지 확인하는 데 사용 |
| `chat_id` | `--set-chat-id`로 지정 | 메시지를 수신할 채팅의 ID |
| `chat_id_bot` | 자동 저장 | 채팅 ID 저장 당시의 봇 ID. 전송 전 토큰 변경 여부 확인에 사용 |

환경 변수로 설정하려면 `TELEGRAM_BOT_TOKEN`과 `TELEGRAM_CHAT_ID`를 모두 지정합니다. 하나만 지정하면 다른 설정에서 가져온 토큰과 채팅 ID가 혼용될 수 있으므로 전송을 제한합니다. 채팅 ID를 파일에 저장하는 `--set-chat-id`에는 로컬 설정 파일이 필요합니다. 환경 변수만 사용하는 경우 `--resolve`로 채팅 후보를 확인하고 `TELEGRAM_CHAT_ID`를 직접 지정합니다.

## 문제가 생겼을 때

| 메시지 | 대표 원인 |
|---|---|
| `set bot_token in ...` | 설정 파일에 예시 토큰이 남아 있음 |
| `config file not found` | `telegram_config.txt`가 없거나 이름이 다름 |
| `config file is not valid JSON` | 따옴표나 쉼표가 빠짐 |
| `no private chat has messaged this bot yet` | `/start`를 전송하지 않았거나 다른 봇 클라이언트 또는 웹훅(webhook)이 업데이트를 이미 처리함. 새 메시지를 전송한 뒤 다시 시도 |
| `chat_id is empty` | 4단계의 `--set-chat-id` 미실행 |
| `bot_token has changed since chat_id was saved` | 토큰 변경. `--resolve`와 `--set-chat-id` 재실행 |
| `... is a group, not a private chat` | 그룹 또는 채널 ID를 지정함. 해당 채팅을 의도한 경우에만 `--allow-groups` 사용 |
| `bot_token belongs to @x, but bot_username says @y` | 토큰과 봇 이름이 다름 |
| `telegram api error 401` | 잘못되었거나 폐기된 토큰 |
| `telegram api error 404` | 토큰 형식이 잘못됨 |
| `telegram connection timed out` / `connection failed` | 네트워크 연결 불가 또는 프록시에서 api.telegram.org 접속 차단 |

## 보안

`telegram_config.txt`에는 실제 인증 정보가 포함됩니다. 토큰을 아는 제3자는 해당 봇으로 메시지를 전송할 수 있으므로 공개 저장소에 업로드하지 않습니다. 이 파일은 저장소 내 모든 폴더에서 `.gitignore`의 제외 대상이지만 이미 커밋된 파일은 자동으로 제거되지 않습니다. 노출된 경우 BotFather에게 `/revoke`를 전송해 토큰을 폐기하고 Git 이력에서 해당 파일을 제거합니다. 설정 파일은 본인만 읽을 수 있도록 접근 권한을 제한하는 것이 좋습니다(POSIX 환경에서는 스크립트가 저장 시 권한을 제한합니다).
