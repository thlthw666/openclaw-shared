import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

MODULE_PATH = Path(__file__).resolve().parents[3] / "scripts" / "automate_extraction.py"
spec = importlib.util.spec_from_file_location("automate_extraction", MODULE_PATH)
automate_extraction = importlib.util.module_from_spec(spec)
spec.loader.exec_module(automate_extraction)


class RunPipelineTests(unittest.TestCase):
    def test_run_pipeline_reuses_extract_parsed_payload_for_bitable(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            article_md = tmp / "article.md"
            article_md.write_text("# 示例文章\n\n正文", encoding="utf-8")

            parsed_payload = {
                "title": "测试标题",
                "bitable_main_fields": {
                    "标题": "测试标题",
                    "来源类型": "文章",
                    "来源链接": "https://example.com/article",
                    "作者/出处": "",
                    "获取日期": 1711900800000,
                    "核心结论": "核心判断1",
                    "关键信息点": "证据1",
                    "可执行动作": "行动1",
                    "标签": ["认知"],
                    "状态": "已提炼",
                    "相关项目": "",
                    "已沉淀": False,
                    "复盘结论": "",
                },
                "bitable_extension_records": {
                    "evidence": [
                        {
                            "fields": {
                                "父标题": "测试标题",
                                "父链接": "https://example.com/article",
                                "证据序号": 1,
                                "证据类型": "引文",
                                "证据内容": "证据1",
                            }
                        }
                    ],
                    "cases": [],
                    "logic": [],
                    "actions": [
                        {
                            "fields": {
                                "父标题": "测试标题",
                                "父链接": "https://example.com/article",
                                "动作序号": 1,
                                "行动内容": "行动1",
                                "指标/结果": "",
                            }
                        }
                    ],
                    "boundaries": [],
                },
            }

            def fake_run_command(cmd, cwd=None):
                if "extract" in cmd:
                    output_path = Path(cmd[cmd.index("--output") + 1])
                    output_path.write_text(
                        json.dumps(
                            {
                                "model": "gpt-5.4",
                                "parsed": parsed_payload,
                                "raw_response": {"status": "ok"},
                            },
                            ensure_ascii=False,
                            indent=2,
                        ),
                        encoding="utf-8",
                    )
                    return ""
                if "parse-card" in cmd:
                    output_path = Path(cmd[cmd.index("--output") + 1])
                    output_path.write_text(
                        json.dumps(
                            {
                                "bitable_main_fields": {
                                    "标题": "测试标题",
                                    "核心结论": "",
                                    "关键信息点": "",
                                    "可执行动作": "",
                                },
                                "bitable_extension_records": {
                                    "evidence": [],
                                    "cases": [],
                                    "logic": [],
                                    "actions": [],
                                    "boundaries": [],
                                },
                            },
                            ensure_ascii=False,
                            indent=2,
                        ),
                        encoding="utf-8",
                    )
                    return ""
                raise AssertionError(f"unexpected command: {cmd}")

            args = SimpleNamespace(
                message="",
                url="https://example.com/article",
                article_md_path=str(article_md),
                article_title="测试标题",
                published_time="2024-04-01",
                output_dir=str(tmp / "out"),
                backend="openclaw-agent",
                api_key=None,
                base_url=None,
                model=None,
                openclaw_agent="writer-agent",
                openclaw_timeout=180,
                openclaw_thinking="medium",
                temperature=0.2,
                dry_run=False,
            )

            with mock.patch.object(automate_extraction, "run_command", side_effect=fake_run_command):
                result = automate_extraction.run_pipeline(args)

            payload = json.loads(Path(result["payload_path"]).read_text(encoding="utf-8"))
            self.assertEqual(payload["bitable_main_fields"]["核心结论"], "核心判断1")
            self.assertEqual(payload["bitable_main_fields"]["关键信息点"], "证据1")
            self.assertEqual(payload["bitable_main_fields"]["可执行动作"], "行动1")
            self.assertEqual(
                payload["bitable_extension_records"]["evidence"][0]["fields"]["证据内容"],
                "证据1",
            )


if __name__ == "__main__":
    unittest.main()
