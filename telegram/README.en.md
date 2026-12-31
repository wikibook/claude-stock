# Telegram notifications (telegram_notify)

This Python example sends exercise results and error messages to Telegram. It uses only the Python standard library and does not place orders. 한국어 안내: [README.md](README.md).

## Requirements

- Python 3 (3.8 or later). Depending on your system the command is `python`, `python3` (macOS) or `py` (Windows).

```powershell
python --version
```

- Download this repository. On the GitHub repository page choose Code → Download ZIP and extract it, or run `git clone https://github.com/wikibook/claude-stock.git`. Then change into the `telegram` folder. If you downloaded the ZIP, change into the `telegram` folder inside the actual folder it created (for example `claude-stock-main`).

```bash
cd claude-stock/telegram
```

## Setup

Enter the bot token and username, then review the available chats and select a recipient. The script never chooses the recipient automatically. Enter the token issued by BotFather only in your actual local configuration file (`telegram_config.txt`), never in the sample file.

### 1. Create a bot

In Telegram, message [@BotFather](https://t.me/BotFather) and send `/newbot`. Give it a display name and a username ending in `bot`.

BotFather replies with a token like `123456789:AAHfiqksKZ8...`. Copy the whole string.

### 2. Fill in the config

The configuration file is JSON. If you do not have a `telegram_config.txt` yet, copy the [sample file](telegram_config.example.txt). If it already exists, back it up and change only the keys you need. The commands below overwrite an existing file of the same name, so check before copying. The actual configuration file is excluded by `.gitignore`; do not commit it to the repository.

Windows (PowerShell):
```powershell
Copy-Item telegram_config.example.txt telegram_config.txt
```

macOS:
```bash
cp telegram_config.example.txt telegram_config.txt
```

Enter `bot_token` and `bot_username` in `telegram_config.txt`. Retain the quotation marks required by JSON and leave `chat_id` empty. `chat_id` is saved with `--set-chat-id` in [step 4](#4-review-and-set-the-recipient).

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

This command only lists the chats that have messaged the bot. Private chats are listed by default; add `--allow-groups` to include groups and channels.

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

If several chats are listed, check the name and username to pick your own chat. When you list with `--allow-groups`, the suggested command is printed with `--allow-groups` as well; make sure the chat you pick is the intended recipient. When `--resolve` runs with the environment variable `TELEGRAM_BOT_TOKEN` set, it does not read the configuration file and uses only the environment variable token, and instead of `--set-chat-id` the output ends with a note to set the confirmed chat ID as `TELEGRAM_CHAT_ID`.

After confirming your chat ID, run the command below. The script verifies the chat with Telegram before saving it to the configuration file and accepts groups or channels only when `--allow-groups` is specified. This command uses only the token in the configuration file; if the environment variable `TELEGRAM_BOT_TOKEN` is set, it prints an error and saves nothing.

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

`send()` returns `True` on success. Empty messages or messages exceeding 4,096 characters raise `ValueError`; configuration, connection, and API errors raise `RuntimeError`. The script masks the token in the error messages it handles. Check for sensitive information before sharing errors or logs. Messages are sent as plain text, without Markdown or HTML parsing, so characters such as `<`, `&`, and `*` are transmitted literally.

## Config

| Key | Input method | Description |
|---|---|---|
| `bot_token` | Manual | Token issued by BotFather |
| `bot_username` | Manual (recommended) | Used to check that the token belongs to the intended bot |
| `chat_id` | Set with `--set-chat-id` | ID of the recipient chat |
| `chat_id_bot` | Automatic | Bot ID associated with the saved chat ID; used to detect a bot change. A configuration file without this value (created by an older version, or with `chat_id` typed by hand) stops sending, so save the chat ID again with `--set-chat-id` |

To configure the script through environment variables, set both `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`. A partial configuration is rejected to prevent mixing token and recipient settings from different sources. The environment variable pair is treated as values an administrator has checked and set, so it is used as is without the `chat_id_bot` check. `--set-chat-id` uses only the token in the local configuration file; if `TELEGRAM_BOT_TOKEN` is set, it prints an error and saves nothing. With environment variables alone, use `--resolve` to review the chats (the environment variable token is accepted there) and supply `TELEGRAM_CHAT_ID` manually. In that case `--resolve` does not read the configuration file; the bot name check uses the optional environment variable `TELEGRAM_BOT_USERNAME`, and without it the bot name looked up with the token is shown as is.

## Troubleshooting

| Message | Typical cause |
|---|---|
| `set bot_token in ...` | Config still has the placeholder values |
| `config file not found` | `telegram_config.txt` is missing or renamed |
| `config file is not valid JSON` | A quote or comma is missing |
| `no private chat has messaged this bot yet` | Step 3 was skipped, or another bot client or a webhook already consumed the updates. Send a fresh message and retry |
| `chat_id is empty` | The chat ID has not been set using `--set-chat-id` |
| `chat_id was saved without chat_id_bot` | The config was created by an older version, or `chat_id` was typed by hand. Save it again with `--set-chat-id` |
| `bot_token has changed since chat_id was saved` | The token was changed. Run `--resolve` and `--set-chat-id` again |
| `TELEGRAM_BOT_TOKEN is set, but --set-chat-id ...` | `--set-chat-id` was run while the environment variable token is set. Unset it and use the config file, or supply `TELEGRAM_CHAT_ID` manually |
| `... is a group, not a private chat` | You gave a group or channel id. Use `--allow-groups` if that is intended |
| `bot_token belongs to @x, but bot_username says @y` | Token and bot name disagree |
| `telegram api error 401` | Token is wrong or was revoked |
| `telegram api error 404` | Token is malformed |
| `telegram connection timed out` / `connection failed` | Network unavailable or proxy blocking api.telegram.org |

## Security

`telegram_config.txt` contains credentials. Anyone with the token can send messages as the bot, so do not upload the file to a public repository. Although `.gitignore` excludes this filename throughout the repository, it does not remove previously committed files. If the token is exposed, revoke it through BotFather using `/revoke` and remove the file from Git history. Restrict access to your user account where possible; the script does so when saving on POSIX systems.
