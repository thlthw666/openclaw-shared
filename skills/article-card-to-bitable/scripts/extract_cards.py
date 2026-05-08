#!/usr/bin/env python3
import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

TZ_SHANGHAI = dt.timezone(dt.timedelta(hours=8))
CARD_TYPES = {
    "术语卡",
    "反常识卡",
    "金句卡",
    "人名卡",
    "逻辑卡",
    "行动卡",
    "技巧卡",
    "实例卡",
    "投资机会卡",
    "任意卡",
}

TITLE_KEYS = [
    "标题",
    "卡片标题",
    "核心标题",
    "术语名称",
    "人物姓名",
    "实例标题",
    "技巧名称",
    "目标行动",
    "标的",
    "核心主题",
    "主题",
]

INVARIANT_KEY_MAP = {
    "核心判断": [
        "核心判断",
        "核心定义",
        "核心内容",
        "反常识点",
        "印证的观点",
        "核心思想/成就",
        "目标行动",
        "机会",
        "核心诠释",
        "核心身份",
        "普遍常识",
        "辩证洞察",
    ],
    "关键证据": [
        "关键证据",
        "核心论据",
        "关键数据/行动/政策",
        "关键数据",
        "关键行动",
        "关键行动/政策贡献",
        "政策/理论依据",
        "数据维度",
    ],
    "逻辑链": [
        "逻辑链",
        "逻辑展开",
        "原生矛盾",
        "具体复归",
        "后续演变",
        "原生逻辑",
    ],
    "案例锚点": [
        "案例锚点",
        "例子挖掘",
        "实例标题",
        "案例",
        "案例说明",
        "现实影响",
    ],
    "行动启示": [
        "行动启示",
        "可执行动作",
        "行动建议",
        "执行步骤",
        "操作方法",
        "关键资源/评价",
        "我的应用",
    ],
    "边界条件": [
        "边界条件",
        "边界识别",
        "边界洞察",
        "边界探索",
        "边界创新",
        "失效边界",
    ],
}

SECTION_TO_LAYER = {
    "关键证据": "evidence",
    "核心论据": "evidence",
    "关键数据/行动/政策": "evidence",
    "关键数据": "evidence",
    "案例锚点": "cases",
    "例子挖掘": "cases",
    "实例标题": "cases",
    "案例": "cases",
    "逻辑链": "logic",
    "逻辑展开": "logic",
    "原生矛盾": "logic",
    "具体复归": "logic",
    "行动启示": "actions",
    "可执行动作": "actions",
    "行动建议": "actions",
    "执行步骤": "actions",
    "边界条件": "boundaries",
    "边界识别": "boundaries",
    "边界洞察": "boundaries",
    "失效边界": "boundaries",
}

IGNORE_KEYS = {"出处", "来源", "作者/出处", "原文链接", "知识网链接", "三级标签", "标签"}
HEADER_RE = re.compile(r"^\s*\*\*(.+?)\*\*\s*[：:]\s*(.*)$")
CARD_TYPE_RE = re.compile(r"^\s*【([^】]+)】\s*(.*)$")


def read_text(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def write_json(path: str, payload: dict) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def strip_code_fences(text: str) -> str:
    text = text.strip()
    if text.startswith("```") and text.endswith("```"):
        lines = text.splitlines()
        if len(lines) >= 2:
            return "\n".join(lines[1:-1]).strip()
    return text


def normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def ensure_chat_endpoint(base_url: str) -> str:
    base = base_url.rstrip("/")
    if base.endswith("/chat/completions"):
        return base
    return f"{base}/chat/completions"


def render_prompt(template: str, input_text: str) -> str:
    return template.replace("{{USER_INPUT_TEXT}}", input_text)


def extract_content_from_message(message_content: Any) -> str:
    if isinstance(message_content, str):
        return message_content
    if isinstance(message_content, list):
        parts = []
        for item in message_content:
            if isinstance(item, dict) and item.get("type") == "text":
                parts.append(item.get("text", ""))
        return "\n".join(parts)
    return str(message_content)


def has_openclaw_cli() -> bool:
    return shutil.which("openclaw") is not None


def _coerce_positive_int(value: Any, default: int) -> int:
    try:
        parsed = int(str(value).strip())
        return parsed if parsed > 0 else default
    except (TypeError, ValueError):
        return default


def resolve_model_caller(args) -> Dict[str, Any]:
    backend = getattr(args, "backend", None) or "auto"

    api_key = getattr(args, "api_key", None) or os.getenv("OPENAI_API_KEY")
    base_url = getattr(args, "base_url", None) or os.getenv("OPENAI_BASE_URL") or "https://api.openai.com/v1"
    model = getattr(args, "model", None) or os.getenv("OPENAI_MODEL")

    openclaw_agent = getattr(args, "openclaw_agent", None) or os.getenv("OPENCLAW_AGENT_ID") or "writer-agent"
    openclaw_timeout = _coerce_positive_int(
        getattr(args, "openclaw_timeout", None) or os.getenv("OPENCLAW_AGENT_TIMEOUT"),
        180,
    )
    openclaw_thinking = getattr(args, "openclaw_thinking", None) or os.getenv("OPENCLAW_AGENT_THINKING") or "medium"

    if backend == "auto":
        if api_key and model:
            backend = "openai-compat"
        elif has_openclaw_cli():
            backend = "openclaw-agent"
        elif not api_key:
            raise SystemExit("缺少模型调用配置：既没有 OPENAI_API_KEY，也没有可用的 openclaw CLI")
        else:
            raise SystemExit("缺少模型调用配置：既没有 OPENAI_MODEL，也没有可用的 openclaw CLI")

    if backend == "openai-compat":
        if not api_key:
            raise SystemExit("缺少 API key：请传 --api-key 或设置 OPENAI_API_KEY")
        if not model:
            raise SystemExit("缺少 model：请传 --model 或设置 OPENAI_MODEL")
        return {
            "mode": "openai-compat",
            "api_key": api_key,
            "base_url": base_url,
            "model": model,
        }

    if backend == "openclaw-agent":
        if not has_openclaw_cli():
            raise SystemExit("未找到 openclaw CLI：无法使用 --backend openclaw-agent")
        return {
            "mode": "openclaw-agent",
            "agent_id": openclaw_agent,
            "timeout": openclaw_timeout,
            "thinking": openclaw_thinking,
        }

    raise SystemExit(f"不支持的 backend：{backend}")


def _extract_json_blob(text: str) -> dict:
    decoder = json.JSONDecoder()
    for idx, ch in enumerate(text):
        if ch not in "[{":
            continue
        try:
            payload, _ = decoder.raw_decode(text[idx:])
            if isinstance(payload, dict):
                return payload
        except json.JSONDecodeError:
            continue
    raise RuntimeError(f"无法解析 openclaw agent 返回的 JSON：{text[:500]}")


def call_openclaw_agent(prompt: str, agent_id: str, timeout: int = 180, thinking: str = "medium") -> Dict[str, Any]:
    session_id = f"article-card-extract-{uuid.uuid4()}"
    wrapped_prompt = (
        "你正在为一个结构化抽卡脚本提供结果。"
        "必须只输出一个 JSON 对象，不要代码块，不要解释，不要前后缀。\n\n"
        f"{prompt}"
    )
    command = [
        "openclaw",
        "agent",
        "--agent",
        agent_id,
        "--message",
        wrapped_prompt,
        "--json",
        "--timeout",
        str(timeout),
        "--session-id",
        session_id,
    ]
    if thinking:
        command.extend(["--thinking", thinking])

    completed = subprocess.run(command, capture_output=True, text=True, check=False)
    if completed.returncode != 0:
        raise RuntimeError(
            "openclaw agent 调用失败"
            f" (exit={completed.returncode})\nstdout:\n{completed.stdout[-2000:]}\nstderr:\n{completed.stderr[-2000:]}"
        )

    payload = _extract_json_blob(completed.stdout)
    if payload.get("status") == "ok":
        result = payload.get("result") or {}
    elif payload.get("payloads"):
        result = payload
    else:
        raise RuntimeError(f"openclaw agent 返回异常状态：{json.dumps(payload, ensure_ascii=False)}")
    texts = [item.get("text", "") for item in (result.get("payloads") or []) if item.get("text")]
    content = "\n\n".join(texts).strip()
    if not content:
        raise RuntimeError("openclaw agent 未返回文本 payload")

    agent_meta = (result.get("meta") or {}).get("agentMeta") or {}
    return {
        "text": content,
        "raw_response": payload,
        "meta": {
            "agent_id": agent_id,
            "session_id": agent_meta.get("sessionId") or session_id,
            "provider": agent_meta.get("provider"),
            "model": agent_meta.get("model"),
        },
    }


def call_openai_compat(prompt: str, model: str, api_key: str, base_url: str, temperature: float = 0.2) -> dict:
    endpoint = ensure_chat_endpoint(base_url)
    payload = {
        "model": model,
        "temperature": temperature,
        "messages": [{"role": "user", "content": prompt}],
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="ignore")
        raise RuntimeError(f"HTTP {exc.code}: {body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Request failed: {exc}") from exc


def parse_published_time(raw: str) -> Optional[int]:
    if not raw:
        return None
    s = raw.strip()
    iso_candidate = s.replace("Z", "+00:00")
    try:
        ts = dt.datetime.fromisoformat(iso_candidate)
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=TZ_SHANGHAI)
        return int(ts.timestamp() * 1000)
    except ValueError:
        pass

    nums = re.findall(r"\d+", s)
    if len(nums) >= 3:
        year, month, day = map(int, nums[:3])
        hour = int(nums[3]) if len(nums) >= 4 else 0
        minute = int(nums[4]) if len(nums) >= 5 else 0
        second = int(nums[5]) if len(nums) >= 6 else 0
        try:
            ts = dt.datetime(year, month, day, hour, minute, second, tzinfo=TZ_SHANGHAI)
            return int(ts.timestamp() * 1000)
        except ValueError:
            return None
    return None


def default_today_midnight_ms() -> int:
    now = dt.datetime.now(TZ_SHANGHAI)
    start = dt.datetime(now.year, now.month, now.day, tzinfo=TZ_SHANGHAI)
    return int(start.timestamp() * 1000)


def split_card_type(text: str) -> Tuple[str, str]:
    text = normalize_text(strip_code_fences(text))
    first_line, _, rest = text.partition("\n")
    match = CARD_TYPE_RE.match(first_line)
    if match:
        card_type = match.group(1).strip()
        remainder = (match.group(2).strip() + "\n" + rest).strip()
        return canonical_card_type(card_type), remainder.strip()
    return "", text


def collapse_lines(text: str) -> str:
    parts = [part.strip() for part in text.splitlines() if part.strip()]
    return " | ".join(parts)


def clean_item(text: str) -> str:
    text = re.sub(r"^[\-•*\d.\)\s]+", "", text.strip())
    return text.strip()


def normalize_list(value: Any) -> List[str]:
    if value is None:
        return []
    if isinstance(value, list):
        items: List[str] = []
        for item in value:
            items.extend(normalize_list(item))
        return [x for x in items if x]
    if isinstance(value, dict):
        if "content" in value or "text" in value:
            merged = " | ".join(
                str(value.get(k, "")).strip()
                for k in ["title", "content", "text", "takeaway", "relation", "metric", "failure_trigger", "quote"]
                if str(value.get(k, "")).strip()
            )
            return [merged] if merged else []
        merged = " | ".join(f"{k}：{v}" for k, v in value.items() if str(v).strip())
        return [merged] if merged else []
    if isinstance(value, str):
        text = normalize_text(value)
        if not text:
            return []
        parts = []
        for line in text.splitlines():
            line = clean_item(line)
            if line:
                parts.append(line)
        return parts or [text]
    return [str(value).strip()]


def first_nonempty(*values: Any) -> str:
    for value in values:
        if value is None:
            continue
        if isinstance(value, str) and value.strip():
            return value.strip()
        if isinstance(value, list):
            items = normalize_list(value)
            if items:
                return items[0]
    return ""


def join_items(items: List[str]) -> str:
    return "\n".join([item for item in items if item]).strip()


def canonical_card_type(raw: str) -> str:
    raw = (raw or "").strip()
    if raw in CARD_TYPES:
        return raw
    aliases = {
        "定义卡": "术语卡",
        "概念卡": "术语卡",
        "认知卡": "反常识卡",
        "人物卡": "人名卡",
        "案例卡": "实例卡",
        "方法卡": "技巧卡",
        "策略卡": "行动卡",
    }
    return aliases.get(raw, raw if raw else "任意卡")


def infer_card_type_from_info(info_type: str) -> str:
    mapping = {
        "数据": "实例卡",
        "逻辑": "逻辑卡",
        "案例": "实例卡",
        "方法": "技巧卡",
        "边界": "任意卡",
        "观点": "反常识卡",
        "人物": "人名卡",
        "行动": "行动卡",
        "投资": "投资机会卡",
        "概念": "术语卡",
        "混合": "任意卡",
    }
    return mapping.get((info_type or "").strip(), "任意卡")


def infer_info_type(card_type: str, text_blob: str) -> str:
    card_mapping = {
        "术语卡": "概念",
        "反常识卡": "观点",
        "金句卡": "观点",
        "人名卡": "人物",
        "逻辑卡": "逻辑",
        "行动卡": "行动",
        "技巧卡": "方法",
        "实例卡": "案例",
        "投资机会卡": "投资",
        "任意卡": "混合",
    }
    if card_type in card_mapping:
        return card_mapping[card_type]

    text_blob = text_blob or ""
    keyword_map = [
        ("投资", ["估值", "营收", "利润", "股价", "催化", "PE", "PB", "资金流向"]),
        ("逻辑", ["因为", "因此", "导致", "矛盾", "展开", "复归", "逻辑", "因果"]),
        ("方法", ["步骤", "方法", "技巧", "操作", "流程", "清单"]),
        ("案例", ["案例", "实例", "某公司", "研究显示", "实验", "项目"]),
        ("边界", ["边界", "适用", "不适用", "失效", "前提条件"]),
        ("观点", ["观点", "认知", "误区", "反常识", "判断"]),
    ]
    for info_type, keywords in keyword_map:
        if any(word in text_blob for word in keywords):
            return info_type
    return "混合"


def normalize_tag_path(raw: Any, title: str, text_blob: str) -> str:
    if isinstance(raw, list):
        items = [str(x).strip() for x in raw if str(x).strip()]
        if items:
            return "/".join(items[:3])
    if isinstance(raw, dict):
        items = [
            first_nonempty(raw.get("level1"), raw.get("一级")),
            first_nonempty(raw.get("level2"), raw.get("二级")),
            first_nonempty(raw.get("level3"), raw.get("三级")),
        ]
        items = [x for x in items if x]
        if items:
            return "/".join(items[:3])
    if isinstance(raw, str) and raw.strip():
        text = raw.strip().replace(">", "/").replace("｜", "/").replace("|", "/")
        parts = [part.strip() for part in re.split(r"[/\\]+", text) if part.strip()]
        if parts:
            return "/".join(parts[:3])

    blob = f"{title}\n{text_blob}"
    top_rules = [
        ("技术", ["模型", "AI", "算法", "系统", "工程", "代码", "代理", "prompt", "知识库"]),
        ("认知", ["认知", "思维", "判断", "学习", "洞察", "决策"]),
        ("方法论", ["方法", "流程", "框架", "步骤", "策略", "实践"]),
        ("商业", ["商业", "增长", "市场", "营收", "竞争", "投资"]),
        ("产品", ["产品", "功能", "体验", "需求", "用户", "交互"]),
        ("内容", ["文章", "写作", "表达", "传播", "内容", "叙事"]),
        ("运营", ["运营", "转化", "渠道", "留存", "社群"]),
    ]
    second_rules = [
        ("AI Agent", ["agent", "代理", "智能体"]),
        ("知识工程", ["知识", "卡片", "萃取", "知识库", "bitable"]),
        ("认知升级", ["认知", "判断", "思维"]),
        ("工作流", ["workflow", "流程", "步骤"]),
        ("投资研究", ["投资", "估值", "股价"]),
        ("产品设计", ["产品", "需求", "交互"]),
        ("内容策略", ["写作", "传播", "表达", "内容"]),
    ]

    level1 = "待验证"
    for name, keywords in top_rules:
        if any(word.lower() in blob.lower() for word in keywords):
            level1 = name
            break

    level2 = "通用"
    for name, keywords in second_rules:
        if any(word.lower() in blob.lower() for word in keywords):
            level2 = name
            break

    level3 = re.sub(r"[【】\[\]（）()]+", "", title).strip() or "未命名主题"
    level3 = re.sub(r"\s+", " ", level3)[:24]
    return f"{level1}/{level2}/{level3}"


def knowledge_links_to_text(raw: Any) -> Tuple[Dict[str, str], str]:
    result = {"求道": "", "求适": "", "求计": "", "求通": ""}
    if isinstance(raw, dict):
        for key in result:
            result[key] = first_nonempty(raw.get(key), raw.get(key.lower()))
    elif isinstance(raw, str):
        text = normalize_text(raw)
        for key in result:
            match = re.search(rf"{key}[：:]\s*(.+)", text)
            if match:
                result[key] = match.group(1).strip()
    elif isinstance(raw, list):
        merged = "\n".join(normalize_list(raw))
        return knowledge_links_to_text(merged)

    text = "\n".join([f"{k}：{v}" for k, v in result.items() if v]).strip()
    return result, text


def start_new_section(sections: List[Dict[str, str]], key: str, value: str) -> None:
    sections.append({"key": key.strip(), "value": value.strip()})


def parse_sections(body: str) -> List[Dict[str, str]]:
    sections: List[Dict[str, str]] = []
    current = None
    for raw_line in body.splitlines():
        line = raw_line.strip()
        if not line:
            if current and current["value"]:
                current["value"] += "\n"
            continue

        header = HEADER_RE.match(line)
        if header:
            key = header.group(1).strip()
            value = header.group(2).strip()
            start_new_section(sections, key, value)
            current = sections[-1]
            continue

        special = None
        for prefix in ["知识网链接", "出处", "来源", "作者/出处", "三级标签"]:
            if line.startswith(prefix + "：") or line.startswith(prefix + ":"):
                _, _, value = line.partition("：")
                if not value and ":" in line:
                    _, _, value = line.partition(":")
                start_new_section(sections, prefix, value.strip())
                current = sections[-1]
                special = True
                break
        if special:
            continue

        if current is None:
            start_new_section(sections, "正文", line)
            current = sections[-1]
        else:
            current["value"] = (current["value"] + "\n" + line).strip()
    return sections


def pick_title_from_sections(sections: List[Dict[str, str]], article_title: str, fallback_text: str) -> str:
    for wanted in TITLE_KEYS:
        for sec in sections:
            if sec["key"] == wanted and sec["value"].strip():
                return sec["value"].strip()[:200]
    if article_title:
        return article_title.strip()[:200]
    snippet = collapse_lines(fallback_text)
    return snippet[:80] if snippet else "未命名卡片"


def pick_first_matching_section(sections: List[Dict[str, str]], aliases: List[str]) -> List[str]:
    matched: List[str] = []
    for alias in aliases:
        for sec in sections:
            if sec["key"] == alias and sec["value"].strip():
                matched.extend(normalize_list(sec["value"]))
        if matched:
            break
    return matched


def sections_to_invariants(sections: List[Dict[str, str]]) -> Dict[str, List[str]]:
    invariants: Dict[str, List[str]] = {key: [] for key in INVARIANT_KEY_MAP}
    for invariant_name, aliases in INVARIANT_KEY_MAP.items():
        invariants[invariant_name] = pick_first_matching_section(sections, aliases)
    return invariants


def build_layers_from_sections(sections: List[Dict[str, str]], invariants: Dict[str, List[str]]) -> Dict[str, List[Dict[str, Any]]]:
    layers: Dict[str, List[Dict[str, Any]]] = {
        "evidence": [],
        "cases": [],
        "logic": [],
        "actions": [],
        "boundaries": [],
    }
    counters = {key: 1 for key in layers}
    for sec in sections:
        layer = SECTION_TO_LAYER.get(sec["key"])
        if not layer:
            continue
        for item in normalize_list(sec["value"]):
            entry = {"index": counters[layer], "content": item, "source_key": sec["key"]}
            if layer == "logic":
                parts = re.split(r"→|->|=>", item)
                if len(parts) >= 2:
                    entry["relation"] = f"{parts[0].strip()} → {parts[-1].strip()}"
            layers[layer].append(entry)
            counters[layer] += 1

    if not layers["evidence"]:
        for idx, item in enumerate(invariants["关键证据"], start=1):
            layers["evidence"].append({"index": idx, "content": item, "source_key": "关键证据"})
    if not layers["cases"]:
        for idx, item in enumerate(invariants["案例锚点"], start=1):
            layers["cases"].append({"index": idx, "title": f"案例{idx}", "content": item, "takeaway": item})
    if not layers["logic"]:
        for idx, item in enumerate(invariants["逻辑链"], start=1):
            parts = re.split(r"→|->|=>", item)
            entry = {"index": idx, "content": item}
            if len(parts) >= 2:
                entry["relation"] = f"{parts[0].strip()} → {parts[-1].strip()}"
            layers["logic"].append(entry)
    if not layers["actions"]:
        for idx, item in enumerate(invariants["行动启示"], start=1):
            layers["actions"].append({"index": idx, "content": item})
    if not layers["boundaries"]:
        for idx, item in enumerate(invariants["边界条件"], start=1):
            layers["boundaries"].append({"index": idx, "content": item})
    return layers


def try_load_json_object(text: str) -> Optional[Any]:
    cleaned = normalize_text(strip_code_fences(text))
    if not cleaned:
        return None
    if not (cleaned.startswith("{") or cleaned.startswith("[")):
        return None
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return None


def normalize_layer_items(raw: Any, kind: str) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    if raw is None:
        return items
    if isinstance(raw, list):
        for idx, item in enumerate(raw, start=1):
            if isinstance(item, dict):
                payload = dict(item)
                payload.setdefault("index", idx)
                if not any(payload.get(k) for k in ["content", "text", "title", "takeaway", "relation"]):
                    payload["content"] = json.dumps(item, ensure_ascii=False)
                items.append(payload)
            else:
                items.append({"index": idx, "content": str(item).strip()})
        return items
    if isinstance(raw, dict):
        return normalize_layer_items([raw], kind)
    return normalize_layer_items(normalize_list(raw), kind)


def normalize_invariants_from_json(payload: Dict[str, Any]) -> Dict[str, List[str]]:
    raw = payload.get("invariants") or payload.get("六个不变量") or {}
    invariants: Dict[str, List[str]] = {key: [] for key in INVARIANT_KEY_MAP}
    for key in invariants:
        invariants[key] = normalize_list(raw.get(key) if isinstance(raw, dict) else None)
        if not invariants[key]:
            invariants[key] = normalize_list(payload.get(key))
    return invariants


def build_summary(core_judgment: str, logic_chain: List[str], evidence: List[str]) -> str:
    parts: List[str] = []
    if core_judgment:
        parts.append(f"核心判断：{core_judgment}")
    if logic_chain:
        parts.append(f"逻辑链：{logic_chain[0]}")
    if evidence:
        parts.append(f"关键证据：{evidence[0]}")
    return "\n".join(parts[:3]).strip()


def build_highlights(invariants: Dict[str, List[str]]) -> str:
    order = ["关键证据", "逻辑链", "案例锚点", "行动启示", "边界条件"]
    lines: List[str] = []
    for key in order:
        values = invariants.get(key) or []
        if not values:
            continue
        label = key
        lines.append(f"{label}：{" | ".join(values[:3])}")
    return "\n".join(lines).strip()


def derive_main_table_tags(tag_path: str) -> List[str]:
    first = (tag_path.split("/")[0] if tag_path else "").strip()
    mapping = {
        "方法论": "方法论",
        "产品": "产品",
        "运营": "运营",
        "技术": "技术",
        "商业": "商业",
        "认知": "认知",
        "内容": "内容",
        "待验证": "待验证",
    }
    if first in mapping:
        return [mapping[first]]
    return ["待验证"]


def build_extension_records(title: str, article_url: str, layers: Dict[str, List[Dict[str, Any]]]) -> Dict[str, List[Dict[str, Any]]]:
    def make_parent_fields() -> Dict[str, Any]:
        return {"父标题": title, "父链接": article_url}

    evidence_records = []
    for idx, item in enumerate(layers["evidence"], start=1):
        evidence_records.append({
            "fields": {
                **make_parent_fields(),
                "证据序号": idx,
                "证据类型": first_nonempty(item.get("type"), item.get("source_key"), "证据"),
                "证据内容": first_nonempty(item.get("content"), item.get("text")),
            }
        })

    case_records = []
    for idx, item in enumerate(layers["cases"], start=1):
        case_records.append({
            "fields": {
                **make_parent_fields(),
                "案例序号": idx,
                "案例标题": first_nonempty(item.get("title"), f"案例{idx}"),
                "案例内容": first_nonempty(item.get("content"), item.get("text")),
                "案例启示": first_nonempty(item.get("takeaway"), item.get("content"), item.get("text")),
            }
        })

    logic_records = []
    for idx, item in enumerate(layers["logic"], start=1):
        logic_records.append({
            "fields": {
                **make_parent_fields(),
                "逻辑序号": idx,
                "逻辑节点": first_nonempty(item.get("content"), item.get("text")),
                "前后关系": first_nonempty(item.get("relation")),
            }
        })

    action_records = []
    for idx, item in enumerate(layers["actions"], start=1):
        action_records.append({
            "fields": {
                **make_parent_fields(),
                "动作序号": idx,
                "行动内容": first_nonempty(item.get("content"), item.get("text")),
                "指标/结果": first_nonempty(item.get("metric"), item.get("result")),
            }
        })

    boundary_records = []
    for idx, item in enumerate(layers["boundaries"], start=1):
        boundary_records.append({
            "fields": {
                **make_parent_fields(),
                "边界序号": idx,
                "边界内容": first_nonempty(item.get("content"), item.get("text")),
                "失效触发": first_nonempty(item.get("failure_trigger"), item.get("trigger")),
            }
        })

    return {
        "evidence": evidence_records,
        "cases": case_records,
        "logic": logic_records,
        "actions": action_records,
        "boundaries": boundary_records,
    }


def parse_json_card_text(card_text: str, article_title: str = "", article_url: str = "", published_time: str = "") -> Optional[dict]:
    raw = try_load_json_object(card_text)
    if raw is None:
        return None
    if isinstance(raw, list):
        if not raw:
            return None
        payload = raw[0] if isinstance(raw[0], dict) else {"content": raw[0]}
    elif isinstance(raw, dict):
        payload = raw
    else:
        return None

    source = payload.get("source") if isinstance(payload.get("source"), dict) else {}
    article_title = first_nonempty(article_title, payload.get("article_title"), source.get("title"), payload.get("title"))
    article_url = first_nonempty(article_url, payload.get("article_url"), source.get("url"), payload.get("source_url"))
    published_time = first_nonempty(published_time, payload.get("published_time"), source.get("published_time"), payload.get("date"))

    info_type = first_nonempty(payload.get("info_type"), payload.get("信息分型"), payload.get("information_type")) or "混合"
    card_type = canonical_card_type(first_nonempty(payload.get("card_type"), payload.get("卡片类型")))
    if card_type not in CARD_TYPES:
        card_type = infer_card_type_from_info(info_type)

    title = first_nonempty(payload.get("title"), payload.get("核心标题"), payload.get("卡片标题"), article_title) or "未命名卡片"
    invariants = normalize_invariants_from_json(payload)

    layers_raw = payload.get("fold_layers") or payload.get("扩展层") or {}
    layers = {
        "evidence": normalize_layer_items((layers_raw or {}).get("evidence") if isinstance(layers_raw, dict) else None, "evidence"),
        "cases": normalize_layer_items((layers_raw or {}).get("cases") if isinstance(layers_raw, dict) else None, "cases"),
        "logic": normalize_layer_items((layers_raw or {}).get("logic") if isinstance(layers_raw, dict) else None, "logic"),
        "actions": normalize_layer_items((layers_raw or {}).get("actions") if isinstance(layers_raw, dict) else None, "actions"),
        "boundaries": normalize_layer_items((layers_raw or {}).get("boundaries") if isinstance(layers_raw, dict) else None, "boundaries"),
    }
    if not any(layers.values()):
        layers = build_layers_from_sections([], invariants)

    raw_tag_path = payload.get("three_level_tags") or payload.get("三级标签") or payload.get("tag_path") or payload.get("tags")
    tag_path = normalize_tag_path(raw_tag_path, title, json.dumps(payload, ensure_ascii=False))

    knowledge_links_map, knowledge_links_text = knowledge_links_to_text(
        payload.get("knowledge_links") or payload.get("知识网链接") or payload.get("knowledge_network")
    )

    core_judgment = first_nonempty(payload.get("summary"), payload.get("core_summary"), payload.get("核心内容摘要"))
    if not core_judgment:
        core_judgment = first_nonempty(invariants.get("核心判断"))
    evidence_items = invariants.get("关键证据") or normalize_list(payload.get("关键信息点"))
    logic_items = invariants.get("逻辑链")
    summary = build_summary(core_judgment, logic_items, evidence_items)
    highlights = build_highlights(invariants)
    published_ms = parse_published_time(published_time) or default_today_midnight_ms()

    extension_records = build_extension_records(title, article_url, layers)
    payload_out = {
        "schema_version": first_nonempty(payload.get("schema_version"), "card-constitution-v1"),
        "parse_mode": "json",
        "info_type": info_type,
        "card_type": card_type,
        "title": title,
        "tag_path": tag_path,
        "summary": summary,
        "highlights": highlights,
        "knowledge_links": knowledge_links_text,
        "knowledge_links_map": knowledge_links_map,
        "article_url": article_url,
        "article_title": article_title,
        "published_time": published_time,
        "published_time_ms": published_ms,
        "invariants": invariants,
        "layers": layers,
        "raw_card": normalize_text(strip_code_fences(card_text)),
        "bitable_main_fields": {
            "标题": title,
            "来源类型": "文章",
            "来源链接": article_url,
            "作者/出处": first_nonempty(source.get("author"), payload.get("author"), payload.get("作者/出处")),
            "获取日期": published_ms,
            "核心结论": first_nonempty(invariants.get("核心判断")),
            "关键信息点": join_items(evidence_items[:5] if evidence_items else normalize_list(payload.get("关键信息点"))[:5]),
            "可执行动作": join_items(invariants.get("行动启示", [])[:5]),
            "标签": derive_main_table_tags(tag_path),
            "状态": "已提炼",
            "相关项目": first_nonempty(payload.get("related_project"), payload.get("相关项目")),
            "已沉淀": False,
            "复盘结论": "",
        },
        "bitable_card_fields": {
            "卡片类型": card_type,
            "核心标题": title,
            "三级标签": tag_path,
            "核心内容摘要": summary,
            "数据/案例/观点精华": highlights,
            "知识网链接 (求道/求适/求计/求通)": knowledge_links_text,
            "原文链接": article_url,
            "状态/优先级": "待处理",
        },
        "bitable_legacy_fields": {
            "文本": title,
            "单选": "已提炼",
            "日期": published_ms,
            "卡片类型": card_type,
            "核心内容摘要": summary,
            "数据/案例/观点精华": highlights,
            "知识网链接 (求道/求适/求计/求通)": knowledge_links_text,
            "原文链接": article_url,
        },
        "bitable_extension_records": extension_records,
    }
    return payload_out


def parse_markdown_card_text(card_text: str, article_title: str = "", article_url: str = "", published_time: str = "") -> dict:
    clean = normalize_text(strip_code_fences(card_text))
    card_type, body = split_card_type(clean)
    sections = parse_sections(body)
    title = pick_title_from_sections(sections, article_title, body)
    invariants = sections_to_invariants(sections)
    tag_path = normalize_tag_path(
        first_nonempty(*[sec["value"] for sec in sections if sec["key"] in {"三级标签", "标签"}]),
        title,
        body,
    )
    knowledge_links_map, knowledge_links_text = knowledge_links_to_text(
        first_nonempty(*[sec["value"] for sec in sections if "知识网链接" in sec["key"]])
    )
    if not card_type:
        card_type = infer_card_type_from_info(infer_info_type("", body))
    if card_type not in CARD_TYPES:
        card_type = canonical_card_type(card_type)
        if card_type not in CARD_TYPES:
            card_type = "任意卡"
    info_type = infer_info_type(card_type, body)

    core_judgment = first_nonempty(invariants.get("核心判断"))
    evidence_items = invariants.get("关键证据")
    logic_items = invariants.get("逻辑链")
    summary = build_summary(core_judgment, logic_items, evidence_items)
    highlights = build_highlights(invariants)
    published_ms = parse_published_time(published_time) or default_today_midnight_ms()
    layers = build_layers_from_sections(sections, invariants)
    extension_records = build_extension_records(title, article_url, layers)

    return {
        "schema_version": "card-constitution-v1",
        "parse_mode": "markdown",
        "info_type": info_type,
        "card_type": card_type,
        "title": title,
        "tag_path": tag_path,
        "summary": summary,
        "highlights": highlights,
        "knowledge_links": knowledge_links_text,
        "knowledge_links_map": knowledge_links_map,
        "article_url": article_url,
        "article_title": article_title,
        "published_time": published_time,
        "published_time_ms": published_ms,
        "sections": sections,
        "invariants": invariants,
        "layers": layers,
        "raw_card": clean,
        "bitable_main_fields": {
            "标题": title,
            "来源类型": "文章",
            "来源链接": article_url,
            "作者/出处": first_nonempty(*[sec["value"] for sec in sections if sec["key"] in {"作者/出处", "来源", "出处"}]),
            "获取日期": published_ms,
            "核心结论": core_judgment,
            "关键信息点": join_items(evidence_items[:5]),
            "可执行动作": join_items(invariants.get("行动启示", [])[:5]),
            "标签": derive_main_table_tags(tag_path),
            "状态": "已提炼",
            "相关项目": "",
            "已沉淀": False,
            "复盘结论": "",
        },
        "bitable_card_fields": {
            "卡片类型": card_type,
            "核心标题": title,
            "三级标签": tag_path,
            "核心内容摘要": summary,
            "数据/案例/观点精华": highlights,
            "知识网链接 (求道/求适/求计/求通)": knowledge_links_text,
            "原文链接": article_url,
            "状态/优先级": "待处理",
        },
        "bitable_legacy_fields": {
            "文本": title,
            "单选": "已提炼",
            "日期": published_ms,
            "卡片类型": card_type,
            "核心内容摘要": summary,
            "数据/案例/观点精华": highlights,
            "知识网链接 (求道/求适/求计/求通)": knowledge_links_text,
            "原文链接": article_url,
        },
        "bitable_extension_records": extension_records,
    }


def parse_card_text(card_text: str, article_title: str = "", article_url: str = "", published_time: str = "") -> dict:
    parsed_json = parse_json_card_text(card_text, article_title=article_title, article_url=article_url, published_time=published_time)
    if parsed_json is not None:
        return parsed_json
    return parse_markdown_card_text(card_text, article_title=article_title, article_url=article_url, published_time=published_time)


def command_render_prompt(args) -> int:
    template = read_text(args.prompt_file)
    input_text = read_text(args.input)
    prompt = render_prompt(template, input_text)
    if args.output:
        Path(args.output).write_text(prompt, encoding="utf-8")
    else:
        sys.stdout.write(prompt)
    return 0


def command_extract(args) -> int:
    template = read_text(args.prompt_file)
    input_text = read_text(args.input)
    prompt = render_prompt(template, input_text)

    if args.dry_run:
        result = {
            "mode": "dry-run",
            "prompt": prompt,
            "article_title": args.article_title,
            "article_url": args.article_url,
            "published_time": args.published_time,
        }
        if args.output:
            write_json(args.output, result)
        else:
            sys.stdout.write(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    backend = resolve_model_caller(args)

    if backend["mode"] == "openai-compat":
        raw_response = call_openai_compat(
            prompt,
            backend["model"],
            backend["api_key"],
            backend["base_url"],
            temperature=args.temperature,
        )
        choices = raw_response.get("choices") or []
        if not choices:
            raise SystemExit("模型响应缺少 choices")
        message = choices[0].get("message", {})
        card_text = extract_content_from_message(message.get("content", ""))
        model_name = backend["model"]
        base_url = backend["base_url"]
    else:
        openclaw_result = call_openclaw_agent(
            prompt,
            backend["agent_id"],
            timeout=backend["timeout"],
            thinking=backend["thinking"],
        )
        raw_response = openclaw_result.get("raw_response") or {"backend": "openclaw-agent"}
        card_text = openclaw_result["text"]
        meta = openclaw_result.get("meta") or {}
        model_name = meta.get("model") or backend["agent_id"]
        base_url = "openclaw://agent"
        backend["session_id"] = meta.get("session_id")
        backend["provider"] = meta.get("provider")

    parsed = parse_card_text(
        card_text,
        article_title=args.article_title,
        article_url=args.article_url,
        published_time=args.published_time,
    )
    result = {
        "prompt": prompt,
        "model": model_name,
        "base_url": base_url,
        "backend": backend,
        "article_title": args.article_title,
        "article_url": args.article_url,
        "published_time": args.published_time,
        "card_text": parsed["raw_card"],
        "parsed": parsed,
        "raw_response": raw_response,
    }
    if args.output:
        write_json(args.output, result)
    else:
        sys.stdout.write(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def command_parse_card(args) -> int:
    card_text = read_text(args.card_file)
    parsed = parse_card_text(
        card_text,
        article_title=args.article_title,
        article_url=args.article_url,
        published_time=args.published_time,
    )
    if args.output:
        write_json(args.output, parsed)
    else:
        sys.stdout.write(json.dumps(parsed, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Extract one article into a structured knowledge-folded payload for Feishu Bitable.")
    sub = parser.add_subparsers(dest="command", required=True)

    render_prompt_cmd = sub.add_parser("render-prompt", help="Render prompt template with article text.")
    render_prompt_cmd.add_argument("--input", required=True, help="Path to article markdown/text.")
    render_prompt_cmd.add_argument("--prompt-file", required=True, help="Prompt template path.")
    render_prompt_cmd.add_argument("--output", help="Optional output file.")
    render_prompt_cmd.set_defaults(func=command_render_prompt)

    extract_cmd = sub.add_parser("extract", help="Call a model backend and parse the returned structured card.")
    extract_cmd.add_argument("--input", required=True, help="Path to article markdown/text.")
    extract_cmd.add_argument("--prompt-file", required=True, help="Prompt template path.")
    extract_cmd.add_argument("--article-title", default="", help="Article title.")
    extract_cmd.add_argument("--article-url", default="", help="Article URL.")
    extract_cmd.add_argument("--published-time", default="", help="Article publish time.")
    extract_cmd.add_argument("--backend", choices=["auto", "openai-compat", "openclaw-agent"], default="auto", help="Model backend. auto 优先完整 OpenAI 环境，否则回退到 openclaw agent。")
    extract_cmd.add_argument("--api-key", help="OpenAI-compatible API key.")
    extract_cmd.add_argument("--base-url", help="OpenAI-compatible base url, default env OPENAI_BASE_URL or https://api.openai.com/v1")
    extract_cmd.add_argument("--model", help="OpenAI-compatible model name.")
    extract_cmd.add_argument("--openclaw-agent", default="writer-agent", help="When backend=openclaw-agent/auto fallback, which OpenClaw agent to call. Default: writer-agent")
    extract_cmd.add_argument("--openclaw-timeout", type=int, default=180, help="Timeout seconds for openclaw agent backend.")
    extract_cmd.add_argument("--openclaw-thinking", default="medium", help="Thinking level for openclaw agent backend.")
    extract_cmd.add_argument("--temperature", type=float, default=0.2)
    extract_cmd.add_argument("--dry_run", "--dry-run", dest="dry_run", action="store_true", help="Only render prompt; do not call the model.")
    extract_cmd.add_argument("--output", help="Output JSON path.")
    extract_cmd.set_defaults(func=command_extract)

    parse_cmd = sub.add_parser("parse-card", help="Parse a structured JSON card or legacy markdown card into Bitable-ready payloads.")
    parse_cmd.add_argument("--card-file", required=True, help="Path to final card text/markdown/json.")
    parse_cmd.add_argument("--article-title", default="", help="Article title.")
    parse_cmd.add_argument("--article-url", default="", help="Article URL.")
    parse_cmd.add_argument("--published-time", default="", help="Article publish time.")
    parse_cmd.add_argument("--output", help="Output JSON path.")
    parse_cmd.set_defaults(func=command_parse_card)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
