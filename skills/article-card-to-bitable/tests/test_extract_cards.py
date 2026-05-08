import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

MODULE_PATH = Path(__file__).resolve().parents[1] / "scripts" / "extract_cards.py"
spec = importlib.util.spec_from_file_location("extract_cards", MODULE_PATH)
extract_cards = importlib.util.module_from_spec(spec)
spec.loader.exec_module(extract_cards)


class ResolveModelCallerTests(unittest.TestCase):
    def test_prefers_openclaw_agent_when_openai_env_missing(self):
        args = SimpleNamespace(
            backend="auto",
            api_key=None,
            base_url=None,
            model=None,
            openclaw_agent="writer-agent",
            openclaw_timeout=180,
            openclaw_thinking="medium",
        )
        with mock.patch.dict(os.environ, {}, clear=True):
            with mock.patch.object(extract_cards, "has_openclaw_cli", return_value=True):
                resolved = extract_cards.resolve_model_caller(args)

        self.assertEqual(resolved["mode"], "openclaw-agent")
        self.assertEqual(resolved["agent_id"], "writer-agent")
        self.assertEqual(resolved["timeout"], 180)
        self.assertEqual(resolved["thinking"], "medium")

    def test_uses_openai_compat_when_credentials_are_present(self):
        args = SimpleNamespace(
            backend="auto",
            api_key="sk-test",
            base_url="https://example.com/v1",
            model="demo-model",
            openclaw_agent="writer-agent",
            openclaw_timeout=180,
            openclaw_thinking="medium",
        )
        resolved = extract_cards.resolve_model_caller(args)
        self.assertEqual(resolved["mode"], "openai-compat")
        self.assertEqual(resolved["model"], "demo-model")
        self.assertEqual(resolved["api_key"], "sk-test")


class CallOpenClawAgentShapeTests(unittest.TestCase):
    def test_accepts_top_level_payload_shape_without_status_envelope(self):
        completed = SimpleNamespace(
            returncode=0,
            stdout=json.dumps(
                {
                    "payloads": [{"text": json.dumps({"ok": True}, ensure_ascii=False)}],
                    "meta": {
                        "agentMeta": {
                            "sessionId": "session-top-level",
                            "provider": "xiaoro",
                            "model": "gpt-5.4",
                        }
                    },
                },
                ensure_ascii=False,
            ),
            stderr="",
        )

        with mock.patch.object(extract_cards.subprocess, "run", return_value=completed):
            result = extract_cards.call_openclaw_agent("测试提示词", "writer-agent", timeout=30, thinking="medium")

        self.assertEqual(json.loads(result["text"])["ok"], True)
        self.assertEqual(result["meta"]["session_id"], "session-top-level")
        self.assertEqual(result["meta"]["provider"], "xiaoro")
        self.assertEqual(result["meta"]["model"], "gpt-5.4")


class CommandExtractTests(unittest.TestCase):
    def test_command_extract_falls_back_to_openclaw_agent(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            input_path = tmp / "article.md"
            prompt_path = tmp / "prompt.md"
            output_path = tmp / "result.json"
            input_path.write_text("正文内容", encoding="utf-8")
            prompt_path.write_text("请处理：{{USER_INPUT_TEXT}}", encoding="utf-8")

            args = extract_cards.build_parser().parse_args(
                [
                    "extract",
                    "--input",
                    str(input_path),
                    "--prompt-file",
                    str(prompt_path),
                    "--article-title",
                    "测试标题",
                    "--article-url",
                    "https://example.com/article",
                    "--published-time",
                    "2026-03-14",
                    "--output",
                    str(output_path),
                ]
            )

            llm_payload = {
                "text": json.dumps(
                    {
                        "info_type": "观点",
                        "card_type": "策略卡",
                        "three_level_tags": ["商业/增长/策略"],
                        "invariants": {
                            "核心判断": ["判断1"],
                            "关键证据": ["证据1"],
                            "逻辑链": ["逻辑1"],
                            "案例锚点": ["案例1"],
                            "行动启示": ["行动1"],
                            "边界条件": ["边界1"],
                        },
                        "fold_layers": {
                            "一句话总结": "一句话",
                            "核心摘要": "核心摘要",
                            "可执行清单": ["行动1"],
                        },
                        "knowledge_links": [],
                    },
                    ensure_ascii=False,
                ),
                "meta": {
                    "agent_id": "writer-agent",
                    "model": "gemini-test",
                    "session_id": "session-1",
                },
            }

            with mock.patch.dict(os.environ, {}, clear=True):
                with mock.patch.object(extract_cards, "has_openclaw_cli", return_value=True):
                    with mock.patch.object(extract_cards, "call_openclaw_agent", return_value=llm_payload) as call_agent:
                        rc = extract_cards.command_extract(args)

            self.assertEqual(rc, 0)
            payload = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertEqual(payload["backend"]["mode"], "openclaw-agent")
            self.assertEqual(payload["backend"]["agent_id"], "writer-agent")
            self.assertEqual(payload["model"], "gemini-test")
            self.assertEqual(payload["card_text"], llm_payload["text"])
            self.assertEqual(payload["parsed"]["card_type"], "行动卡")
            call_agent.assert_called_once()


if __name__ == "__main__":
    unittest.main()
