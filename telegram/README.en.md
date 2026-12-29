# Telegram notifications (telegram_notify)

Send a text message to your own Telegram chat from a Python script. One file, standard library only. This script only sends messages; it does not place orders. 한국어 안내: [README.md](README.md).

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

You fill in two values about the bot. The recipient chat is chosen by you, after reviewing the candidates. The script never guesses where to send.

### 1. Create a bot

In Telegram, message [@BotFather](https://t.me/BotFather) and send `/newbot`. Give it a display name and a username ending in `bot`.

BotFather replies with a token like `123456789:AAHfiqksKZ8...`. Copy the whole string.

### 2. Fill in the config

Copy the example and fill in your values. The real file is git-ignored, so it stays on your machine.

Windows (PowerShell):
```powershell
Copy-Item telegram_config.example.txt telegram_config.txt
```

macOS:
```bash
cp telegram_config.example.txt telegram_config.txt
```

Edit `telegram_config.txt`. It is JSON, so keep the quotes. Leave `chat_id` empty:

```json
{
  "bot_token": "123456789:AAHfiqksKZ8...",
  "bot_username": "my_assistant_bot",
  "chat_id": ""
}
```

Never commit the real `telegram_config.txt`. If the token ever leaks, send `/revoke` to BotFather and paste the new one.

### 3. Say hello to your bot

Open your new bot in Telegram and send it `/start`.

> This step is not optional. A bot cannot start a conversation; Telegram only lets it write to someone who messaged it first. That first message is how the script learns the candidate recipients.

### 4. Review and set the recipient

List the chats that have messaged the bot. This command saves and sends nothing.

```bash
python telegram_notify.py --resolve
```

```
bot:     @my_assistant_bot
chats that have messaged this bot:
  123456789        Your Name (@yourhandle) [private]

pick YOUR chat and save it with:
  python telegram_notify.py --set-chat-id <id>
```

Only private chats are listed by default. Add `--allow-groups` only if you really want to send to a group or channel. If several candidates appear, pick yours by name and handle.

Then save your chat id. The script asks Telegram whether that chat exists before saving, and refuses groups and channels unless `--allow-groups` is given.

```bash
python telegram_notify.py --set-chat-id 123456789
```

### 5. Send a test message

Sends one fixed, harmless sentence.

```bash
python telegram_notify.py --test
```

It prints `sent`. Confirm that the test message arrived in **your** chat before sending anything else.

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

`send()` returns `True` on success. An empty message or one longer than 4,096 characters raises `ValueError`; config-file, network and Telegram API problems raise `RuntimeError`. Error messages are masked so they never contain the token. Text is sent as-is, with no Markdown or HTML parsing, so `<`, `&` and `*` are safe.

## Config

| Key | You set it? | Meaning |
|---|---|---|
| `bot_token` | yes | From BotFather |
| `bot_username` | yes (recommended) | Checked against the token, to catch a pasted wrong token |
| `chat_id` | via `--set-chat-id` | Who the bot sends to |
| `chat_id_bot` | no (automatic) | The bot id the chat_id was saved for; a changed token is detected before sending |

Environment variables can replace the file: set **both** `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`. Setting only one is refused, so a token from one place and a stale chat_id from another cannot be mixed. `--resolve` and `--set-chat-id` need the local config file to save; with environment variables only, run `--resolve` to see the candidates and put the id in `TELEGRAM_CHAT_ID` yourself.

## Troubleshooting

| Message | Typical cause |
|---|---|
| `set bot_token in ...` | Config still has the placeholder values |
| `config file not found` | `telegram_config.txt` is missing or renamed |
| `config file is not valid JSON` | A quote or comma is missing |
| `no private chat has messaged this bot yet` | Step 3 was skipped, or another bot client or a webhook already consumed the updates. Send a fresh message and retry |
| `chat_id is empty` | Step 4 `--set-chat-id` not done yet |
| `bot_token has changed since chat_id was saved` | You changed the token. Run `--resolve` and `--set-chat-id` again |
| `... is a group, not a private chat` | You gave a group or channel id. Use `--allow-groups` if that is intended |
| `bot_token belongs to @x, but bot_username says @y` | Token and bot name disagree |
| `telegram api error 401` | Token is wrong or was revoked |
| `telegram api error 404` | Token is malformed |
| `telegram connection timed out` / `connection failed` | No network, or a proxy is blocking api.telegram.org |

## Security

`telegram_config.txt` holds a live credential. Anyone with the token can post as your bot, so do not commit it to a public repository. The file name is git-ignored in every folder of this repository, but `.gitignore` does not remove a file that was already committed. In that case revoke the token with `/revoke` at BotFather and purge the file from the Git history. Keep the file readable by your user only where possible (the script does this automatically on POSIX when it saves).
