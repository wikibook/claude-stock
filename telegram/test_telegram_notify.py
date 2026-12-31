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
        os.environ.pop("TELEGRAM_BOT_USERNAME", None)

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

    def test_missing_chat_id_bot_stops_send(self):
        """정오표 088: chat_id_bot이 없는 기존 설정은 경고 후 중단하고 --set-chat-id 재실행을 안내한다."""
        self.write_cfg(chat_id="111")  # 이전 버전 또는 직접 입력한 설정: chat_id_bot 없음
        api = fake_api([PRIVATE])
        with mock.patch.object(tn, "_call", api):
            with self.assertRaises(RuntimeError) as cm:
                tn.send("hello")
        self.assertIn("chat_id_bot", str(cm.exception))
        self.assertIn("--set-chat-id 111", str(cm.exception))
        self.assertEqual(api.sent, [])
        # --set-chat-id로 다시 저장하면 전송된다
        with mock.patch.object(tn, "_call", api), mock.patch("sys.stdout"):
            self.assertEqual(tn.main(["x", "--set-chat-id", "111"]), 0)
        self.assertEqual(self.read_cfg()["chat_id_bot"], "123456789")
        with mock.patch.object(tn, "_call", api):
            self.assertTrue(tn.send("hello"))
        self.assertEqual(api.sent[0]["chat_id"], "111")

    def test_env_pair_skips_chat_id_bot_check(self):
        """정오표 088: 환경 변수 쌍은 관리자가 직접 설정한 값으로 보고 chat_id_bot 검사 없이 허용한다."""
        self.write_cfg(chat_id="111")  # 파일에는 chat_id_bot이 없지만 환경 변수가 우선한다
        os.environ["TELEGRAM_BOT_TOKEN"] = "555:OTHER"
        os.environ["TELEGRAM_CHAT_ID"] = "777"
        api = fake_api([PRIVATE])
        with mock.patch.object(tn, "_call", api):
            self.assertTrue(tn.send("hello"))
        self.assertEqual(api.sent[0]["chat_id"], "777")


class SetChatIdTokenSource(ConfigDir):
    """정오표 089: --set-chat-id는 파일의 토큰만 사용하고, --resolve는 환경 변수 토큰을 허용한다."""

    def test_set_chat_id_refused_with_matching_env_token(self):
        self.write_cfg()
        os.environ["TELEGRAM_BOT_TOKEN"] = TOKEN  # 파일과 같은 토큰이라도 거부
        api = fake_api([PRIVATE])
        with mock.patch.object(tn, "_call", api), mock.patch("sys.stderr") as err:
            code = tn.main(["x", "--set-chat-id", "111"])
        printed = "".join(c.args[0] for c in err.write.call_args_list)
        self.assertEqual(code, 1)
        self.assertIn("TELEGRAM_BOT_TOKEN", printed)
        self.assertIn("--set-chat-id", printed)
        self.assertNotIn(TOKEN, printed)
        self.assertEqual(self.read_cfg()["chat_id"], "")
        self.assertNotIn("chat_id_bot", self.read_cfg())

    def test_set_chat_id_refused_with_different_env_token(self):
        self.write_cfg()
        os.environ["TELEGRAM_BOT_TOKEN"] = "555:OTHER"  # 다른 봇의 토큰: 파일에 잘못 기록되면 안 됨
        api = fake_api([PRIVATE])
        with mock.patch.object(tn, "_call", api), mock.patch("sys.stderr"):
            code = tn.main(["x", "--set-chat-id", "111"])
        self.assertEqual(code, 1)
        cfg = self.read_cfg()
        self.assertEqual(cfg["chat_id"], "")
        self.assertNotIn("chat_id_bot", cfg)

    def test_set_chat_id_refused_with_env_token_and_no_file(self):
        os.environ["TELEGRAM_BOT_TOKEN"] = "555:OTHER"
        api = fake_api([PRIVATE])
        with mock.patch.object(tn, "_call", api), mock.patch("sys.stderr") as err:
            code = tn.main(["x", "--set-chat-id", "111"])
        printed = "".join(c.args[0] for c in err.write.call_args_list)
        self.assertEqual(code, 1)
        self.assertIn("TELEGRAM_CHAT_ID", printed)
        self.assertFalse(os.path.exists(self.cfg_path))

    def test_set_chat_id_uses_file_token_without_env(self):
        self.write_cfg()
        api = fake_api([PRIVATE])
        with mock.patch.object(tn, "_call", api), mock.patch("sys.stdout"):
            code = tn.main(["x", "--set-chat-id", "111"])
        self.assertEqual(code, 0)
        self.assertEqual(self.read_cfg()["chat_id_bot"], tn._bot_id(TOKEN))

    def test_resolve_accepts_env_token_without_file(self):
        os.environ["TELEGRAM_BOT_TOKEN"] = "555:OTHER"
        api = fake_api([PRIVATE])
        with mock.patch.object(tn, "_call", api), mock.patch("sys.stdout") as out:
            code = tn.main(["x", "--resolve"])
        printed = "".join(c.args[0] for c in out.write.call_args_list)
        self.assertEqual(code, 0)
        self.assertIn("111", printed)
        self.assertFalse(os.path.exists(self.cfg_path))


class ResolveHints(ConfigDir):
    """정오표 090: --allow-groups로 조회하면 안내 명령에도 --allow-groups가 붙고 수신자 확인을 요청한다."""

    def _resolve_output(self, *extra):
        api = fake_api([PRIVATE, GROUP])
        with mock.patch.object(tn, "_call", api), mock.patch("sys.stdout") as out:
            code = tn.main(["x", "--resolve"] + list(extra))
        self.assertEqual(code, 0)
        return "".join(c.args[0] for c in out.write.call_args_list)

    def test_allow_groups_hint_includes_flag_and_confirmation(self):
        self.write_cfg()
        printed = self._resolve_output("--allow-groups")
        self.assertIn("-222", printed)
        self.assertIn("--set-chat-id <id> --allow-groups", printed)
        self.assertIn("intend", printed)

    def test_default_hint_has_no_flag(self):
        self.write_cfg()
        printed = self._resolve_output()
        self.assertIn("--set-chat-id <id>", printed)
        self.assertNotIn("--set-chat-id <id> --allow-groups", printed)
        self.assertIn("add --allow-groups", printed)


class ResolveEnvMode(ConfigDir):
    """정오표 R09: 환경 변수 토큰으로 --resolve하면 파일을 읽지 않고, 저장 불가인 --set-chat-id 대신
    TELEGRAM_CHAT_ID 설정을 안내한다."""

    def _resolve_output(self, *extra):
        api = fake_api([PRIVATE, GROUP])
        with mock.patch.object(tn, "_call", api), mock.patch("sys.stdout") as out:
            code = tn.main(["x", "--resolve"] + list(extra))
        return code, "".join(c.args[0] for c in out.write.call_args_list)

    def test_env_token_ignores_file_with_other_bot_username(self):
        # 파일에는 다른 봇의 사용자 이름이 있어도 환경 토큰 모드에서는 파일을 열지 않는다
        self.write_cfg(bot_username="old_bot")
        os.environ["TELEGRAM_BOT_TOKEN"] = "555:OTHER"
        with mock.patch.object(tn, "_read_config", side_effect=AssertionError("file read")):
            code, printed = self._resolve_output()
        self.assertEqual(code, 0)
        self.assertIn("111", printed)
        self.assertIn("TELEGRAM_CHAT_ID", printed)
        self.assertNotIn("--set-chat-id", printed)
        self.assertEqual(self.read_cfg()["chat_id"], "")  # 파일은 그대로

    def test_env_token_with_allow_groups_keeps_env_hint(self):
        os.environ["TELEGRAM_BOT_TOKEN"] = "555:OTHER"
        code, printed = self._resolve_output("--allow-groups")
        self.assertEqual(code, 0)
        self.assertIn("-222", printed)
        self.assertIn("TELEGRAM_CHAT_ID", printed)
        self.assertIn("intend", printed)
        self.assertNotIn("--set-chat-id", printed)

    def test_env_bot_username_is_checked(self):
        os.environ["TELEGRAM_BOT_TOKEN"] = "555:OTHER"
        os.environ["TELEGRAM_BOT_USERNAME"] = "my_assistant_bot"
        code, printed = self._resolve_output()
        self.assertEqual(code, 0)
        self.assertIn("@my_assistant_bot", printed)

        os.environ["TELEGRAM_BOT_USERNAME"] = "someone_elses_bot"
        api = fake_api([PRIVATE])
        with mock.patch.object(tn, "_call", api), mock.patch("sys.stderr") as err:
            code = tn.main(["x", "--resolve"])
        printed = "".join(c.args[0] for c in err.write.call_args_list)
        self.assertEqual(code, 1)
        self.assertIn("someone_elses_bot", printed)
        self.assertNotIn("555:OTHER", printed)

    def test_file_mode_still_prints_set_chat_id(self):
        self.write_cfg()
        code, printed = self._resolve_output()
        self.assertEqual(code, 0)
        self.assertIn("--set-chat-id <id>", printed)
        self.assertNotIn("TELEGRAM_CHAT_ID", printed)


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
