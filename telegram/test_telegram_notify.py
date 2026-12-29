# -*- coding: utf-8 -*-
"""telegram_notify.py 회귀 테스트. 텔레그램 API 호출은 모두 가짜로 바꾸며 실제 전송은 하지 않는다.

실행 (저장소 루트에서):  python -m unittest telegram/test_telegram_notify.py
"""
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import telegram_notify as tn  # noqa: E402

TOKEN = "123456789:AAFAKE_TOKEN_FOR_TESTS_ONLY"
PRIVATE = {"id": 111, "type": "private", "first_name": "Me", "username": "me"}
GROUP = {"id": -222, "type": "group", "title": "Some group"}


def fake_api(updates, chats=None):
    """getMe / getUpdates / getChat / sendMessage 를 흉내 내는 _call 대체 함수."""
    sent = []

    def _call(token, method, params=None):
        if method == "getMe":
            return {"username": "my_assistant_bot"}
        if method == "getUpdates":
            return [{"message": {"chat": c}} for c in updates]
        if method == "getChat":
            for c in (chats or updates):
                if str(c["id"]) == str(params["chat_id"]):
                    return c
            raise RuntimeError("telegram rejected the request: 400 chat not found")
        if method == "sendMessage":
            sent.append(dict(params))
            return {"message_id": 1}
        raise AssertionError(method)

    _call.sent = sent
    return _call


class ConfigDir(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cfg_path = os.path.join(self.tmp.name, "telegram_config.txt")
        self._patches = [
            mock.patch.object(tn, "BASE_DIR", self.tmp.name),
            mock.patch.object(tn, "CONFIG_PATH", self.cfg_path),
            mock.patch.dict(os.environ, {}, clear=False),
        ]
        for p in self._patches:
            p.start()
        os.environ.pop("TELEGRAM_BOT_TOKEN", None)
        os.environ.pop("TELEGRAM_CHAT_ID", None)

    def tearDown(self):
        for p in reversed(self._patches):
            p.stop()
        self.tmp.cleanup()

    def write_cfg(self, **kw):
        cfg = {"bot_token": TOKEN, "bot_username": "my_assistant_bot", "chat_id": ""}
        cfg.update(kw)
        with open(self.cfg_path, "w", encoding="utf-8") as f:
            json.dump(cfg, f)

    def read_cfg(self):
        with open(self.cfg_path, encoding="utf-8") as f:
            return json.load(f)


class NoAutoSelect(ConfigDir):
    """T03: 단일 채팅이어도 자동으로 고르지 않고, 확인 전에는 보내지 않는다."""

    def test_send_refuses_without_chat_id(self):
        self.write_cfg()
        api = fake_api([PRIVATE])
        with mock.patch.object(tn, "_call", api):
            with self.assertRaises(RuntimeError) as cm:
                tn.send("hello")
        self.assertIn("--resolve", str(cm.exception))
        self.assertEqual(api.sent, [])
        self.assertEqual(self.read_cfg()["chat_id"], "")

    def test_resolve_lists_only_private_and_saves_nothing(self):
        self.write_cfg()
        api = fake_api([PRIVATE, GROUP])
        with mock.patch.object(tn, "_call", api), mock.patch("sys.stdout") as out:
            code = tn.main(["x", "--resolve"])
        printed = "".join(c.args[0] for c in out.write.call_args_list)
        self.assertEqual(code, 0)
        self.assertIn("111", printed)
        self.assertNotIn("-222", printed)
        self.assertEqual(self.read_cfg()["chat_id"], "")
        self.assertEqual(api.sent, [])

    def test_single_group_is_not_selected(self):
        self.write_cfg()
        api = fake_api([GROUP])
        with mock.patch.object(tn, "_call", api), mock.patch("sys.stdout"):
            code = tn.main(["x", "--resolve"])
        self.assertEqual(code, 1)
        with mock.patch.object(tn, "_call", api), mock.patch("sys.stderr"):
            code = tn.main(["x", "--set-chat-id", "-222"])
        self.assertEqual(code, 1)
        self.assertEqual(self.read_cfg()["chat_id"], "")

    def test_set_chat_id_verifies_and_saves_bot_id(self):
        self.write_cfg()
        api = fake_api([PRIVATE])
        with mock.patch.object(tn, "_call", api), mock.patch("sys.stdout"):
            code = tn.main(["x", "--set-chat-id", "111"])
        self.assertEqual(code, 0)
        cfg = self.read_cfg()
        self.assertEqual(cfg["chat_id"], "111")
        self.assertEqual(cfg["chat_id_bot"], "123456789")
        self.assertEqual(cfg["bot_username"], "my_assistant_bot")  # 다른 키는 유지

    def test_test_message_is_fixed_text(self):
        self.write_cfg(chat_id="111", chat_id_bot="123456789")
        api = fake_api([PRIVATE])
        with mock.patch.object(tn, "_call", api), mock.patch("sys.stdout"):
            code = tn.main(["x", "--test"])
        self.assertEqual(code, 0)
        self.assertEqual(api.sent[0]["text"], tn.TEST_TEXT)
        self.assertEqual(api.sent[0]["chat_id"], "111")


class TokenChatPairing(ConfigDir):
    """T04/T05: 토큰과 chat_id가 다른 곳에서 섞이지 않는다."""

    def test_changed_token_is_detected(self):
        self.write_cfg(chat_id="111", chat_id_bot="999999")
        with self.assertRaises(RuntimeError) as cm:
            tn.load_config()
        self.assertIn("changed", str(cm.exception))

    def test_env_requires_both(self):
        self.write_cfg(chat_id="111", chat_id_bot="123456789")
        os.environ["TELEGRAM_BOT_TOKEN"] = "555:OTHER"
        with self.assertRaises(RuntimeError) as cm:
            tn.load_config()
        self.assertIn("both", str(cm.exception))

    def test_env_pair_is_used(self):
        os.environ["TELEGRAM_BOT_TOKEN"] = "555:OTHER"
        os.environ["TELEGRAM_CHAT_ID"] = "777"
        self.assertEqual(tn.load_config(), ("555:OTHER", "777"))


class Errors(ConfigDir):
    """T07/T09: 오류 종류를 구분하고 토큰을 노출하지 않는다."""

    def test_empty_and_long_messages(self):
        self.write_cfg(chat_id="111", chat_id_bot="123456789")
        with self.assertRaises(ValueError):
            tn.send("   ")
        with self.assertRaises(ValueError):
            tn.send("x" * (tn.MAX_TEXT + 1))

    def test_main_exit_codes(self):
        self.write_cfg(chat_id="111", chat_id_bot="123456789")
        with mock.patch("sys.stderr"):
            self.assertEqual(tn.main(["x", ""]), 2)
        os.remove(self.cfg_path)
        with mock.patch("sys.stderr"):
            self.assertEqual(tn.main(["x", "hi"]), 1)

    def test_api_error_masks_token(self):
        payload = {"ok": False, "error_code": 400, "description": "Bad Request: token %s leaked" % TOKEN}

        class Resp:
            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

            def read(self):
                return json.dumps(payload).encode()

        with mock.patch.object(tn.urllib.request, "urlopen", return_value=Resp()):
            with self.assertRaises(RuntimeError) as cm:
                tn._call(TOKEN, "sendMessage", {"chat_id": "1", "text": "x"})
        self.assertNotIn(TOKEN, str(cm.exception))
        self.assertIn("400", str(cm.exception))

    def test_write_is_atomic_and_keeps_other_keys(self):
        self.write_cfg(extra="keep me")
        cfg = tn._read_config()
        cfg["chat_id"] = "111"
        tn._write_config(cfg)
        self.assertEqual(self.read_cfg()["extra"], "keep me")
        leftovers = [n for n in os.listdir(self.tmp.name) if n.endswith(".tmp")]
        self.assertEqual(leftovers, [])


if __name__ == "__main__":
    unittest.main()
