# -*- coding: utf-8 -*-
"""Send a text message to Telegram. Standard library only.

Settings come from telegram_config.txt (JSON) next to this file:

    bot_token     required -- from @BotFather
    bot_username  the bot you created, e.g. "my_assistant_bot" (checked against the token)
    chat_id       who the bot sends to. Set it explicitly with --set-chat-id after
                  reviewing the candidates that --resolve lists. Never guessed.
    chat_id_bot   written automatically: the bot id the chat_id was saved for, so a
                  changed token is detected before anything is sent. A file that has
                  chat_id but no chat_id_bot (older config, or chat_id typed by hand)
                  is refused until --set-chat-id has saved it again.

Environment variables TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID can replace the file.
Set both or neither: a token from one place and a chat_id from another is refused.
The pair is taken as set deliberately by an administrator and used as is, without
the chat_id_bot check. With TELEGRAM_BOT_TOKEN set, --resolve does not read the
file; TELEGRAM_BOT_USERNAME (optional) takes the place of bot_username.

Usage:
    python telegram_notify.py --resolve              # list chats that have messaged the bot
                                                     # (TELEGRAM_BOT_TOKEN is accepted here; the
                                                     # file is then not read -- set TELEGRAM_CHAT_ID)
    python telegram_notify.py --set-chat-id 123456   # verify and save the recipient; uses the
                                                     # bot_token in the file only, refused while
                                                     # TELEGRAM_BOT_TOKEN is set
    python telegram_notify.py --test                 # send a harmless test message
    python telegram_notify.py "your message"
    echo "your message" | python telegram_notify.py

From other code:
    from telegram_notify import send
    send("paper-trading check finished: order query OK")

send() raises ValueError for a bad message (empty, too long) and RuntimeError for
configuration, network and Telegram API problems. Error messages never contain the token.
"""

import json
import os
import socket
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "telegram_config.txt")
API_URL = "https://api.telegram.org/bot{token}/{method}"
TIMEOUT = 10
MAX_TEXT = 4096  # Telegram Bot API limit for sendMessage text
TEST_TEXT = "telegram_notify test message: setup is working"

PLACEHOLDERS = ("", "your_token", "your_bot_username", "your_chat_id",
                "token", "bot_username", "chat_id")


def _is_placeholder(value):
    """True if the value is still the template's filler rather than a real one."""
    return str(value).strip().strip("<>").strip(".").strip().lower() in PLACEHOLDERS


def _bot_id(token):
    """The numeric part before the colon in a bot token. Not secret by itself."""
    return token.split(":", 1)[0] if ":" in token else ""


def _mask(text, token):
    """Remove the token from any text that might be shown to the user."""
    return str(text).replace(token, "<token>") if token else str(text)


def _call(token, method, params=None):
    """Call a Bot API method. Returns the `result` field. Never echoes the token."""
    data = urllib.parse.urlencode(params).encode("utf-8") if params else None
    request = urllib.request.Request(API_URL.format(token=token, method=method), data=data)
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        try:
            body = json.loads(exc.read().decode("utf-8", "replace"))
            description = body.get("description", "")
        except ValueError:
            description = ""
        if exc.code == 404:
            raise RuntimeError("telegram api error 404: bot_token looks wrong -- check your config")
        if exc.code == 401:
            raise RuntimeError("telegram api error 401: bot_token is wrong or was revoked")
        raise RuntimeError("telegram api error %s: %s" % (exc.code, _mask(description, token)))
    except socket.timeout:
        raise RuntimeError("telegram connection timed out after %ss" % TIMEOUT)
    except urllib.error.URLError as exc:
        if isinstance(exc.reason, socket.timeout):
            raise RuntimeError("telegram connection timed out after %ss" % TIMEOUT)
        raise RuntimeError("telegram connection failed: %s" % _mask(exc.reason, token))
    except ValueError:
        raise RuntimeError("telegram returned a response that is not JSON")

    if not payload.get("ok"):
        raise RuntimeError("telegram rejected the request: %s %s" % (
            payload.get("error_code", ""), _mask(payload.get("description", ""), token)))
    return payload.get("result")


def _read_config(required=True):
    try:
        with open(CONFIG_PATH, encoding="utf-8") as f:
            cfg = json.load(f)
    except FileNotFoundError:
        if not required:
            return {}
        raise RuntimeError("config file not found: %s" % CONFIG_PATH)
    except OSError as exc:
        raise RuntimeError("config file could not be read: %s (%s)" % (CONFIG_PATH, exc.strerror))
    except ValueError as exc:
        raise RuntimeError("config file is not valid JSON: %s (%s)" % (CONFIG_PATH, exc))
    if not isinstance(cfg, dict):
        raise RuntimeError("config file must contain a JSON object: %s" % CONFIG_PATH)
    return cfg


def _write_config(cfg):
    """Replace the config atomically: write a temp file, then rename over the original.

    If anything fails the old file is left untouched. On POSIX the file is
    readable by the owner only.
    """
    fd, tmp = tempfile.mkstemp(prefix=".telegram_config.", suffix=".tmp", dir=BASE_DIR)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
            f.write("\n")
        try:
            os.chmod(tmp, 0o600)
        except OSError:
            pass  # not supported on this platform
        os.replace(tmp, CONFIG_PATH)
    except OSError as exc:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise RuntimeError("could not save config: %s (%s)" % (CONFIG_PATH, exc.strerror))


def _describe(chat):
    name = chat.get("title") or " ".join(
        filter(None, [chat.get("first_name"), chat.get("last_name")])
    ) or "(no name)"
    handle = chat.get("username")
    kind = chat.get("type", "?")
    return "%s%s [%s]" % (name, " (@%s)" % handle if handle else "", kind)


def check_bot(token, bot_username=""):
    """Confirm the token works, and that it belongs to the expected bot."""
    bot = _call(token, "getMe")
    actual = str(bot.get("username", ""))
    wanted = str(bot_username).strip().lstrip("@")
    if wanted and not _is_placeholder(wanted) and wanted.lower() != actual.lower():
        raise RuntimeError(
            "bot_token belongs to @%s, but bot_username says @%s -- check your config"
            % (actual, wanted)
        )
    return bot


def list_chats(token, allow_groups=False):
    """Chats that have messaged this bot, from getUpdates. Returns {chat_id: chat}.

    A bot cannot start a conversation; Telegram only lets it reply to someone
    who wrote first. By default only private chats are listed, so a group or
    channel the bot happens to be in cannot be picked by mistake.
    """
    chats = {}
    for update in _call(token, "getUpdates") or []:
        message = (
            update.get("message")
            or update.get("edited_message")
            or update.get("channel_post")
            or {}
        )
        chat = message.get("chat") or {}
        if not chat.get("id"):
            continue
        if not allow_groups and chat.get("type") != "private":
            continue
        chats[str(chat["id"])] = chat
    return chats


def load_config():
    """Return (bot_token, chat_id). Never resolves or saves anything by itself."""
    env_token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    env_chat = os.getenv("TELEGRAM_CHAT_ID", "").strip()

    if env_token or env_chat:
        if not (env_token and env_chat):
            raise RuntimeError(
                "set both TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID, or neither -- "
                "a token from one place and a chat_id from another is not accepted"
            )
        return env_token, env_chat

    cfg = _read_config()
    token = str(cfg.get("bot_token", "")).strip()
    chat_id = str(cfg.get("chat_id", "")).strip()
    saved_for = str(cfg.get("chat_id_bot", "")).strip()

    if _is_placeholder(token):
        raise RuntimeError("set bot_token in %s -- see README.md" % CONFIG_PATH)
    if _is_placeholder(chat_id):
        raise RuntimeError(
            "chat_id is empty in %s -- run: python telegram_notify.py --resolve, "
            "then --set-chat-id <id>" % CONFIG_PATH
        )
    if not saved_for:
        raise RuntimeError(
            "chat_id was saved without chat_id_bot in %s (older config, or chat_id typed "
            "by hand) -- run: python telegram_notify.py --set-chat-id %s to confirm the "
            "recipient and save it again; nothing was sent" % (CONFIG_PATH, chat_id)
        )
    if saved_for != _bot_id(token):
        raise RuntimeError(
            "bot_token has changed since chat_id was saved -- run --resolve and "
            "--set-chat-id again so the message goes to the right chat"
        )
    return token, chat_id


def send(text, silent=False):
    """Send text as-is. Returns True on success.

    Raises ValueError for an empty or too-long message, RuntimeError for
    configuration, network and Telegram API problems.
    """
    text = str(text)
    if not text.strip():
        raise ValueError("message is empty")
    if len(text) > MAX_TEXT:
        raise ValueError("message is %d characters; Telegram allows at most %d" % (len(text), MAX_TEXT))

    token, chat_id = load_config()
    _call(
        token,
        "sendMessage",
        {
            "chat_id": chat_id,
            "text": text,
            "disable_notification": "true" if silent else "false",
        },
    )
    return True


def _token_for_setup(allow_env=True):
    """Return (token, bot_username, cfg, from_env) for the setup commands.

    --resolve only reads, so TELEGRAM_BOT_TOKEN may stand in for the file. In
    that case the file is not opened at all: its bot_username belongs to the
    file's token, not necessarily to the one in the environment. The name check
    then uses TELEGRAM_BOT_USERNAME if set, otherwise getMe is taken as is.
    --set-chat-id writes chat_id_bot next to the token it belongs to, so it uses
    the bot_token in the file only; with TELEGRAM_BOT_TOKEN set it is refused
    rather than risk recording a chat_id for a different bot.
    """
    env_token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if env_token and not allow_env:
        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN is set, but --set-chat-id uses only the bot_token in %s -- "
            "unset TELEGRAM_BOT_TOKEN to save the chat_id in the file, or keep the "
            "environment variables and set TELEGRAM_CHAT_ID yourself" % CONFIG_PATH
        )
    if env_token:
        return env_token, os.getenv("TELEGRAM_BOT_USERNAME", "").strip(), {}, True
    cfg = _read_config()
    token = str(cfg.get("bot_token", "")).strip()
    if _is_placeholder(token):
        raise RuntimeError("set bot_token in %s -- see README.md" % CONFIG_PATH)
    return token, cfg.get("bot_username", ""), cfg, False


def _cmd_resolve(allow_groups):
    """List candidate chats. Does not save anything."""
    token, bot_username, _cfg, from_env = _token_for_setup(allow_env=True)
    bot = check_bot(token, bot_username)
    print("bot:     @%s" % bot.get("username"))

    chats = list_chats(token, allow_groups)
    if not chats:
        print("no %schat has messaged this bot yet." % ("" if allow_groups else "private "))
        print("open the bot in Telegram, send /start, then run --resolve again.")
        print("if the bot was once used with a webhook or another client, those updates may")
        print("already have been consumed; send a fresh message and retry.")
        return 1

    print("chats that have messaged this bot:")
    for chat_id, chat in chats.items():
        print("  %-16s %s" % (chat_id, _describe(chat)))
    print("")
    if from_env:
        print("TELEGRAM_BOT_TOKEN is set, so the config file was not read.")
        print("select your chat ID and set it as TELEGRAM_CHAT_ID next to TELEGRAM_BOT_TOKEN.")
        if allow_groups:
            print("groups and channels are included above; make sure the chat you pick is the")
            print("one you intend to receive these messages.")
        else:
            print("(groups and channels are hidden; add --allow-groups to list them)")
        return 0
    print("select your chat ID and save it with:")
    if allow_groups:
        print("  python telegram_notify.py --set-chat-id <id> --allow-groups")
        print("groups and channels are included above; make sure the chat you pick is the")
        print("one you intend to receive these messages.")
    else:
        print("  python telegram_notify.py --set-chat-id <id>")
        print("(groups and channels are hidden; add --allow-groups to list them)")
    return 0


def _cmd_set_chat_id(chat_id, allow_groups):
    """Verify a chat id with Telegram, then save it next to the bot id it belongs to."""
    chat_id = str(chat_id).strip()
    if not chat_id.lstrip("-").isdigit():
        raise RuntimeError("chat_id must be a number, got %r" % chat_id)
    token, bot_username, cfg, _from_env = _token_for_setup(allow_env=False)

    check_bot(token, bot_username)
    chat = _call(token, "getChat", {"chat_id": chat_id})
    if chat.get("type") != "private" and not allow_groups:
        raise RuntimeError(
            "%s is a %s, not a private chat -- add --allow-groups if that is really intended"
            % (chat_id, chat.get("type"))
        )

    cfg["chat_id"] = chat_id
    cfg["chat_id_bot"] = _bot_id(token)
    _write_config(cfg)
    print("chat_id: %s  (%s)" % (chat_id, _describe(chat)))
    print("saved to %s" % CONFIG_PATH)
    print("send a test message: python telegram_notify.py --test")
    return 0


def main(argv):
    args = argv[1:]
    allow_groups = "--allow-groups" in args
    args = [a for a in args if a != "--allow-groups"]
    try:
        if args and args[0] == "--resolve":
            return _cmd_resolve(allow_groups)
        if args and args[0] == "--set-chat-id":
            if len(args) < 2:
                raise RuntimeError("usage: python telegram_notify.py --set-chat-id <id>")
            return _cmd_set_chat_id(args[1], allow_groups)
        if args and args[0] == "--test":
            send(TEST_TEXT)
            print("sent -- verify that the test message reached your intended chat before sending other messages")
            return 0
        send(" ".join(args) if args else sys.stdin.read())
    except ValueError as exc:
        sys.stderr.write("bad message: %s\n" % exc)
        return 2
    except RuntimeError as exc:
        sys.stderr.write("%s\n" % exc)
        return 1
    print("sent")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
