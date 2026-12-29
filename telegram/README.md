# 텔레그램 알림 (telegram_notify)

실습 결과나 오류 메시지를 텔레그램으로 받는 예제입니다. 파이썬 표준 라이브러리만 사용하며 별도 패키지는 필요하지 않습니다. 이 스크립트는 메시지를 보내기만 하며, 주문을 실행하는 코드가 아닙니다. English version: [README.en.md](README.en.md).

## 준비

- Python 3 (3.8 이상). 터미널에서 아래 중 하나로 버전이 나오면 됩니다. 이 문서의 `python`은 환경에 따라 `python3`(macOS) 또는 `py`(Windows)로 바꿔 읽습니다.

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

봇에 관한 값 두 개를 적고, 수신 채팅은 후보를 확인한 뒤 직접 지정합니다. 스크립트가 수신자를 추측해서 보내는 일은 없습니다.

### 1. 봇 만들기

텔레그램에서 [@BotFather](https://t.me/BotFather)에게 `/newbot`을 보냅니다. 표시 이름과 `bot`으로 끝나는 사용자 이름을 정합니다.

BotFather가 `123456789:AAHfiqksKZ8...` 같은 토큰을 알려 줍니다. 전체 문자열을 복사합니다.

### 2. 설정 파일 만들기

예제 파일을 복사해 값을 채웁니다. 실제 설정 파일은 `.gitignore`에 등록되어 있어 저장소에 올라가지 않습니다.

Windows (PowerShell):
```powershell
Copy-Item telegram_config.example.txt telegram_config.txt
```

macOS:
```bash
cp telegram_config.example.txt telegram_config.txt
```

`telegram_config.txt`를 열어 `bot_token`과 `bot_username`을 채웁니다. JSON 형식이므로 따옴표를 지우지 않습니다. `chat_id`는 비워 둡니다.

```json
{
  "bot_token": "123456789:AAHfiqksKZ8...",
  "bot_username": "my_assistant_bot",
  "chat_id": ""
}
```

실제 `telegram_config.txt`는 절대 커밋하지 않습니다. 토큰이 노출됐다면 BotFather에게 `/revoke`를 보내고 새 토큰으로 바꿉니다.

### 3. 봇에게 먼저 말 걸기

텔레그램에서 방금 만든 봇을 열고 `/start`를 보냅니다.

> 이 단계는 생략할 수 없습니다. 봇은 먼저 말을 걸 수 없고, 텔레그램은 봇에게 먼저 메시지를 보낸 사람에게만 답장을 허용합니다. 이 첫 메시지로 스크립트가 보낼 곳의 후보를 알아냅니다.

### 4. 수신 채팅 확인하고 지정하기

봇에게 메시지를 보낸 채팅 후보를 봅니다. 이 명령은 아무것도 저장하거나 전송하지 않습니다.

```powershell
python telegram_notify.py --resolve
```

```
bot:     @my_assistant_bot
chats that have messaged this bot:
  123456789        내 이름 (@myhandle) [private]

pick YOUR chat and save it with:
  python telegram_notify.py --set-chat-id <id>
```

기본적으로 개인 채팅만 후보로 보여 줍니다. 그룹이나 채널로 보내려는 경우에만 `--allow-groups`를 붙입니다. 후보가 여럿이면 본인 이름과 사용자 이름을 보고 고릅니다.

본인 채팅의 번호를 확인한 뒤 저장합니다. 스크립트가 텔레그램에 그 채팅이 실제로 있는지 확인한 뒤 저장하며, 그룹·채널은 `--allow-groups` 없이는 거부합니다.

```powershell
python telegram_notify.py --set-chat-id 123456789
```

### 5. 테스트 메시지 보내기

민감하지 않은 고정 문구를 한 번 보냅니다.

```powershell
python telegram_notify.py --test
```

`sent`가 출력되고 **본인 채팅**에 테스트 메시지가 도착했는지 확인합니다. 도착한 것을 확인한 뒤에 실제 메시지를 보냅니다.

## 사용법

명령줄에서:

```powershell
python telegram_notify.py "모의투자 알림 테스트: 주문 조회 완료"
```

파이프로:

```bash
echo "거래일 종료: 실습 결과 저장 완료" | python telegram_notify.py
```

파이썬 코드에서:

```python
from telegram_notify import send

send("모의투자 알림 테스트: 주문 조회 완료")
send("장 마감, 오늘은 실습 없음", silent=True)
```

`send()`는 성공하면 `True`를 돌려줍니다. 빈 메시지나 4,096자를 넘는 메시지는 `ValueError`, 설정 파일·네트워크·텔레그램 API 문제는 `RuntimeError`를 일으킵니다. 오류 메시지에 토큰이 포함되지 않도록 가려서 출력합니다. 본문은 그대로 전송되며 Markdown이나 HTML로 해석하지 않으므로 `<`, `&`, `*`를 넣어도 됩니다.

## 설정 항목

| 키 | 직접 적나요? | 뜻 |
|---|---|---|
| `bot_token` | 예 | BotFather가 준 토큰 |
| `bot_username` | 예(권장) | 토큰과 대조해 잘못 붙여 넣은 토큰을 잡아냅니다 |
| `chat_id` | `--set-chat-id`로 지정 | 봇이 보낼 채팅 |
| `chat_id_bot` | 아니요(자동) | `chat_id`를 저장할 때의 봇 번호. 토큰이 바뀌면 전송 전에 알아챕니다 |

환경 변수로 설정할 수도 있습니다. 이때는 `TELEGRAM_BOT_TOKEN`과 `TELEGRAM_CHAT_ID`를 **둘 다** 지정해야 하며, 하나만 있으면 거부합니다. 토큰과 예전 `chat_id`가 섞여 엉뚱한 곳에 보내는 일을 막기 위해서입니다. `--resolve`와 `--set-chat-id`는 로컬 설정 파일이 있어야 저장할 수 있습니다. 환경 변수만 쓸 때는 `--resolve`로 후보를 본 뒤 `TELEGRAM_CHAT_ID`에 직접 넣습니다.

## 문제가 생겼을 때

| 메시지 | 대표 원인 |
|---|---|
| `set bot_token in ...` | 설정 파일이 아직 예제 값 그대로임 |
| `config file not found` | `telegram_config.txt`가 없거나 이름이 다름 |
| `config file is not valid JSON` | 따옴표나 쉼표가 빠짐 |
| `no private chat has messaged this bot yet` | 3단계 `/start`를 보내지 않았거나, 다른 봇 클라이언트나 webhook이 업데이트를 이미 소비함. 메시지를 새로 보내고 다시 시도 |
| `chat_id is empty` | 4단계 `--set-chat-id`를 아직 하지 않음 |
| `bot_token has changed since chat_id was saved` | 토큰을 바꿨음. `--resolve`와 `--set-chat-id`를 다시 실행 |
| `... is a group, not a private chat` | 그룹·채널 번호를 지정함. 정말 그룹으로 보내려면 `--allow-groups` |
| `bot_token belongs to @x, but bot_username says @y` | 토큰과 봇 이름이 다름 |
| `telegram api error 401` | 토큰이 틀렸거나 폐기됨 |
| `telegram api error 404` | 토큰 형식이 잘못됨 |
| `telegram connection timed out` / `connection failed` | 네트워크가 없거나 프록시가 api.telegram.org를 막음 |

## 보안

`telegram_config.txt`에는 실제 인증 정보가 들어 있습니다. 토큰을 가진 사람은 봇 이름으로 메시지를 보낼 수 있으므로 공개 저장소에 올리지 않습니다. 파일명 `telegram_config.txt`는 저장소 어느 폴더에 있어도 `.gitignore`로 제외되지만, 이미 커밋한 적이 있다면 `.gitignore`로는 지워지지 않습니다. 그 경우 BotFather에게 `/revoke`를 보내 토큰을 폐기하고, Git 이력에서 해당 파일을 제거합니다. 설정 파일은 가능하면 본인만 읽을 수 있게 권한을 제한합니다(스크립트가 저장할 때 POSIX에서는 자동으로 제한합니다).
