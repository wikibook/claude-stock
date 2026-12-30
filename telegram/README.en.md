# Telegram notifications (telegram_notify)

This Python example sends exercise results and error messages to Telegram. It uses only the Python standard library and does not place orders. 한국어 안내: [README.md](README.md).

## Requirements

- Python 3 (3.8 or later). Depending on your system the command is `python`, `python3` (macOS) or `py` (Windows).

```powershell
python --version
```

- Clone this repository and change into the `telegram` folder.

```bash
cd claude-stock/telegram
```

## Setup

Enter the bot token and username, review the recipient chat candidates, and select the recipient explicitly. The script does not select a recipient automatically.

### 1. Create a bot

In Telegram, message [@BotFather](https://t.me/BotFather) and send `/newbot`. Give it a display name and a username ending in `bot`.

BotFather replies with a token like `123456789:AAHfiqksKZ8...`. Copy the whole string.

### 2. Fill in the config

Copy the sample file and enter your settings. The actual configuration file is excluded by `.gitignore`; do not commit it to the repository.

Windows (PowerShell):
```powershell
Copy-Item telegram_config.example.txt telegram_config.txt
```

macOS:
```bash
cp telegram_config.example.txt telegram_config.txt
```

Enter `bot_token` and `bot_username` in `telegram_config.txt`. Retain the quotation marks required by JSON and leave `chat_id` empty.

```json
{
  "bot_token": "123456789:AAHfiqksKZ8...",
  "bot_username": "my_assistant_bot",
  "chat_id": ""
}
```

Do not commit the actual `telegram_config.txt`. If a token is exposed, revoke it through BotFather using `/revoke` and replace it with the new token.

### 3. Send an initial message to the bot

Open your new bot in Telegram and send it `/start`.

> In a private chat, the bot can send messages only after the user has contacted it. The script uses this initial message to identify candidate recipients.

### 4. Review and set the recipient

List the chats that have contacted the bot. This command does not modify the configuration or send a message.

```bash
python telegram_notify.py --resolve
```

```
bot:     @my_assistant_bot
chats that have messaged this bot:
  123456789        Your Name (@yourhandle) [private]

select your chat ID and save it with:
  python telegram_notify.py --set-chat-id <id>
```

Only private chats are listed by default. Use `--allow-groups` if a group or channel is the intended recipient. If multiple candidates appear, verify the name and username of your chat.

Save the ID of your selected chat. The script verifies the chat with Telegram before saving it and rejects groups or channels unless `--allow-groups` is specified.

```bash
python telegram_notify.py --set-chat-id 123456789
```

### 5. Send a test message

The following command sends a predefined test message containing no sensitive information.

```bash
python telegram_notify.py --test
```

After `sent` is displayed, confirm that the test message arrived in your intended chat before sending exercise results.

## Usage

From the command line:

```bash
python telegram_notify.py "paper-trading check: order query finished"
```

From a pipe:

```bash
echo "end of trading day: results saved" | python telegram_notify.py
```

From Python:

```python
from telegram_notify import send

send("paper-trading check: order query finished")
send("market closed, nothing to do today", silent=True)
```

`send()` returns `True` on success. Empty messages or messages exceeding 4,096 characters raise `ValueError`; configuration, network, and Telegram API errors raise `RuntimeError`. The script masks tokens in error messages. Messages are sent as plain text, without Markdown or HTML parsing, so characters such as `<`, `&`, and `*` are transmitted literally.

## Config

| Key | Input method | Description |
|---|---|---|
| `bot_token` | Manual | Token issued by BotFather |
| `bot_username` | Manual (recommended) | Used to check that the token belongs to the intended bot |
| `chat_id` | Set with `--set-chat-id` | ID of the recipient chat |
| `chat_id_bot` | Automatic | Bot ID associated with the saved chat ID; used to detect a bot change |

To configure the script through environment variables, set both `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`. A partial configuration is rejected to prevent mixing token and recipient settings from different sources. Saving a chat ID with `--set-chat-id` requires a local configuration file. With environment variables alone, use `--resolve` to review chat candidates and supply `TELEGRAM_CHAT_ID` manually.

## Troubleshooting

| Message | Typical cause |
|---|---|
| `set bot_token in ...` | Config still has the placeholder values |
| `config file not found` | `telegram_config.txt` is missing or renamed |
| `config file is not valid JSON` | A quote or comma is missing |
| `no private chat has messaged this bot yet` | Step 3 was skipped, or another bot client or a webhook already consumed the updates. Send a fresh message and retry |
| `chat_id is empty` | The chat ID has not been set using `--set-chat-id` |
| `bot_token has changed since chat_id was saved` | The token was changed. Run `--resolve` and `--set-chat-id` again |
| `... is a group, not a private chat` | You gave a group or channel id. Use `--allow-groups` if that is intended |
| `bot_token belongs to @x, but bot_username says @y` | Token and bot name disagree |
| `telegram api error 401` | Token is wrong or was revoked |
| `telegram api error 404` | Token is malformed |
| `telegram connection timed out` / `connection failed` | Network unavailable or proxy blocking api.telegram.org |

## Security

`telegram_config.txt` contains credentials. Anyone with the token can send messages as the bot, so do not upload the file to a public repository. Although `.gitignore` excludes this filename throughout the repository, it does not remove previously committed files. If the token is exposed, revoke it through BotFather using `/revoke` and remove the file from Git history. Restrict access to your user account where possible; the script does so when saving on POSIX systems.
