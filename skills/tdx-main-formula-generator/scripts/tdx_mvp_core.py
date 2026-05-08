#!/usr/bin/env python3
import argparse
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

SUPPORTED_FUNCTIONS = {
    "IF", "MA", "EMA", "SMA", "SUM", "SUMBARS", "REF", "HHV", "LLV", "COUNT",
    "BARSLAST", "BARSCOUNT", "MAX", "MIN", "ABS", "STD", "CROSS",
    "DRAWNULL", "DRAWICON", "DRAWTEXT", "STICKLINE", "POLYLINE", "NOT",
}

FUTURE_FUNCTIONS = {
    "BACKSET", "ZIG", "DRAWLINE", "PEAK", "PEAKBARS", "TROUGH", "TROUGHBARS",
}

RESERVED_VARIABLE_NAMES = {
    "TR", "MA", "EMA", "SMA", "SUM", "REF", "HHV", "LLV", "COUNT", "MAX", "MIN", "ABS", "STD", "CROSS", "NOT",
}

FORMULA_TYPES = {"main_chart", "sub_chart", "screener", "alert"}

FIELD_ALIASES = {
    "open": "O",
    "high": "H",
    "low": "L",
    "close": "C",
    "volume": "VOL",
    "vol": "VOL",
    "turnover": "VOL",
}

UNSUPPORTED_PATTERNS = [
    (re.compile(r"\bfor\b|\bwhile\b"), "不支持循环结构"),
    (re.compile(r"\bclass\b|\bdef\b|lambda\s"), "不支持类/函数定义"),
    (re.compile(r"request\.security|security\(|strategy\.|alertcondition\(|plotcandle\(|plotbar\("), "不支持多周期/Pine 策略执行语义"),
    (re.compile(r"np\.merge|pd\.merge|groupby\(|resample\(|pivot_table\("), "不支持复杂 pandas/numpy 管道"),
    (re.compile(r"\[[^\]]*:[^\]]*\]"), "不支持切片语义"),
    (re.compile(r"array\.|np\.array|list\(|tuple\(|dict\("), "不支持数组/容器结构"),
    (re.compile(r"varip\b|matrix\.|map\.|line\.new|label\.new|box\.new|table\.new"), "不支持 Pine 高阶对象语义"),
]


def dedup(items: List[str]) -> List[str]:
    seen = set()
    out: List[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            out.append(item)
    return out



def extract_param(text: str, aliases: List[str], default: Any) -> Any:
    for alias in aliases:
        m = re.search(rf"(?i){re.escape(alias)}\s*[:=：]\s*(-?\d+(?:\.\d+)?)", text)
        if m:
            raw = m.group(1)
            return float(raw) if "." in raw else int(raw)
    return default



def detect_unsupported(text: str) -> List[str]:
    hits = []
    for pattern, reason in UNSUPPORTED_PATTERNS:
        if pattern.search(text):
            hits.append(reason)
    return dedup(hits)



def choose_formula_type(text: str, explicit: Optional[str] = None) -> str:
    if explicit:
        if explicit not in FORMULA_TYPES:
            raise ValueError(f"unsupported formula type: {explicit}")
        return explicit

    lower = text.lower()
    if any(k in text for k in ["条件选股", "选股公式", "选股器", "选股"]) or any(k in lower for k in ["screener", "screen", "scanner", "xg"]):
        return "screener"
    if any(k in text for k in ["预警", "告警", "提醒", "报警"]) or "alert" in lower:
        return "alert"
    if any(k in text for k in ["副图", "副指标", "子图", "震荡图"]) or any(k in lower for k in ["sub chart", "subchart", "oscillator", "histogram"]):
        return "sub_chart"
    return "main_chart"



def resolve_mode(text: str, mode: str) -> str:
    if mode != "auto":
        return mode
    lower = text.lower()
    if "//@version" in text or "ta." in lower or "indicator(" in lower or "plot(" in lower:
        return "pine"
    if any(token in lower for token in ["rolling(", ".shift(", "pd.", "np.", "ewm(", "fillna(", "astype("]):
        return "python"
    return "prompt"



def strip_comments(text: str, mode: str) -> str:
    if mode == "pine":
        return re.sub(r"//.*", "", text)
    return text



def replace_field_aliases(text: str) -> str:
    s = text

    data_patterns = [
        (r"\b(?:df|data|series)\[['\"]open['\"]\]", "O"),
        (r"\b(?:df|data|series)\[['\"]high['\"]\]", "H"),
        (r"\b(?:df|data|series)\[['\"]low['\"]\]", "L"),
        (r"\b(?:df|data|series)\[['\"]close['\"]\]", "C"),
        (r"\b(?:df|data|series)\[['\"]volume['\"]\]", "VOL"),
        (r"\b(?:df|data|series)\[['\"]vol['\"]\]", "VOL"),
        (r"\b(?:df|data|series)\.open\b", "O"),
        (r"\b(?:df|data|series)\.high\b", "H"),
        (r"\b(?:df|data|series)\.low\b", "L"),
        (r"\b(?:df|data|series)\.close\b", "C"),
        (r"\b(?:df|data|series)\.volume\b", "VOL"),
        (r"\b(?:df|data|series)\.vol\b", "VOL"),
    ]
    for pattern, repl in data_patterns:
        s = re.sub(pattern, repl, s, flags=re.I)

    for src, dst in FIELD_ALIASES.items():
        s = re.sub(rf"\b{src}\b", dst, s, flags=re.I)

    return s



def convert_history_refs(text: str) -> str:
    def _repl(match: re.Match[str]) -> str:
        name = match.group(1)
        step = match.group(2)
        return f"REF({name},{step})"

    return re.sub(r"\b([A-Za-z_][A-Za-z0-9_]*)\[(\d+)\]", _repl, text)



def normalize_python(text: str) -> str:
    s = strip_comments(text.replace("\r\n", "\n").replace("\r", "\n"), mode="python")
    s = replace_field_aliases(s)
    s = convert_history_refs(s)

    replacements = [
        (r"([A-Za-z_][A-Za-z0-9_]*)\.rolling\(window\s*=\s*([^\),]+)[^\)]*\)\.mean\(\)", r"MA(\1,\2)"),
        (r"([A-Za-z_][A-Za-z0-9_]*)\.rolling\(window\s*=\s*([^\),]+)[^\)]*\)\.sum\(\)", r"SUM(\1,\2)"),
        (r"([A-Za-z_][A-Za-z0-9_]*)\.rolling\(window\s*=\s*([^\),]+)[^\)]*\)\.max\(\)", r"HHV(\1,\2)"),
        (r"([A-Za-z_][A-Za-z0-9_]*)\.rolling\(window\s*=\s*([^\),]+)[^\)]*\)\.min\(\)", r"LLV(\1,\2)"),
        (r"([A-Za-z_][A-Za-z0-9_]*)\.rolling\(window\s*=\s*([^\),]+)[^\)]*\)\.std\(\)", r"STD(\1,\2)"),
        (r"([A-Za-z_][A-Za-z0-9_]*)\.rolling\(([^\)]+)\)\.mean\(\)", r"MA(\1,\2)"),
        (r"([A-Za-z_][A-Za-z0-9_]*)\.rolling\(([^\)]+)\)\.sum\(\)", r"SUM(\1,\2)"),
        (r"([A-Za-z_][A-Za-z0-9_]*)\.rolling\(([^\)]+)\)\.max\(\)", r"HHV(\1,\2)"),
        (r"([A-Za-z_][A-Za-z0-9_]*)\.rolling\(([^\)]+)\)\.min\(\)", r"LLV(\1,\2)"),
        (r"([A-Za-z_][A-Za-z0-9_]*)\.rolling\(([^\)]+)\)\.std\(\)", r"STD(\1,\2)"),
        (r"([A-Za-z_][A-Za-z0-9_]*)\.ewm\(span\s*=\s*([^\),]+)[^\)]*\)\.mean\(\)", r"EMA(\1,\2)"),
        (r"([A-Za-z_][A-Za-z0-9_]*)\.ewm\(([^\)]*)alpha\s*=\s*([^,\)]+)[^\)]*\)\.mean\(\)", r"EMA(\1,\3)"),
        (r"([A-Za-z_][A-Za-z0-9_]*)\.shift\(([^\)]+)\)", r"REF(\1,\2)"),
        (r"([A-Za-z_][A-Za-z0-9_]*)\.diff\(\)", r"(\1-REF(\1,1))"),
        (r"\bma\(", "MA("),
        (r"\bema\(", "EMA("),
        (r"\bref\(", "REF("),
        (r"\bhhv\(", "HHV("),
        (r"\bllv\(", "LLV("),
        (r"\bstd\(", "STD("),
        (r"\bcross\(", "CROSS("),
        (r"\bcrossover\(", "CROSS("),
        (r"\bcrossunder\(", "CROSS("),
    ]
    for pattern, repl in replacements:
        s = re.sub(pattern, repl, s, flags=re.I)

    s = re.sub(r"np\.where\(([^,]+),([^,]+),([^\)]+)\)", r"IF(\1,\2,\3)", s, flags=re.I)
    s = re.sub(r"([A-Za-z_][A-Za-z0-9_]*)\.fillna\(([^\)]+)\)", r"\1", s)
    s = re.sub(r"([A-Za-z_][A-Za-z0-9_]*)\.astype\(([^\)]+)\)", r"\1", s)
    s = re.sub(r"\.replace\((-?\d+(?:\.\d+)?),\s*(-?\d+(?:\.\d+)?)\)", "", s)
    s = s.replace("&", " AND ").replace("|", " OR ")
    s = re.sub(r"\band\b", "AND", s, flags=re.I)
    s = re.sub(r"\bor\b", "OR", s, flags=re.I)
    s = re.sub(r"\bnot\b", "NOT", s, flags=re.I)
    s = re.sub(r"\s+", " ", s)
    return s.strip()



def normalize_pine(text: str) -> str:
    s = strip_comments(text.replace("\r\n", "\n").replace("\r", "\n"), mode="pine")
    s = replace_field_aliases(s)
    s = s.replace(":=", "=")
    s = re.sub(r"\bvar\b", "", s)
    s = re.sub(r"([A-Za-z_][A-Za-z0-9_]*)\s*=\s*input\.(?:int|float|bool)\(([^,\)]+).*?\)", r"\1 = \2", s, flags=re.I)
    s = convert_history_refs(s)

    pine_replacements = [
        (r"ta\.sma\(", "MA("),
        (r"ta\.ema\(", "EMA("),
        (r"ta\.sum\(", "SUM("),
        (r"ta\.highest\(", "HHV("),
        (r"ta\.lowest\(", "LLV("),
        (r"ta\.stdev\(", "STD("),
        (r"ta\.cross\(", "CROSS("),
        (r"ta\.crossover\(([^,]+),([^\)]+)\)", r"CROSS(\1,\2)"),
        (r"ta\.crossunder\(([^,]+),([^\)]+)\)", r"CROSS(\2,\1)"),
        (r"ta\.barssince\(", "BARSLAST("),
        (r"math\.abs\(", "ABS("),
        (r"nz\(([^,\)]+)(?:,[^\)]*)?\)", r"\1"),
    ]
    for pattern, repl in pine_replacements:
        s = re.sub(pattern, repl, s, flags=re.I)

    s = re.sub(r"\bplotshape\([^\n]*\)", "", s, flags=re.I)
    s = re.sub(r"\bplot\([^\n]*\)", "", s, flags=re.I)
    s = re.sub(r"\bhline\([^\n]*\)", "", s, flags=re.I)
    s = re.sub(r"\bindicator\([^\n]*\)", "", s, flags=re.I)
    s = re.sub(r"\bstrategy\([^\n]*\)", "", s, flags=re.I)
    s = re.sub(r"\band\b", "AND", s, flags=re.I)
    s = re.sub(r"\bor\b", "OR", s, flags=re.I)
    s = re.sub(r"\bnot\b", "NOT", s, flags=re.I)
    s = re.sub(r"\s+", " ", s)
    return s.strip()



def choose_pattern(text: str) -> str:
    lower = text.lower()
    if any(k in lower for k in ["vwap", "smvwap", "价格惯性", "惯性", "偏移", "标准差", "zscore", "z-score", "longv", "shortv"]):
        return "price_inertia"
    if any(k in lower for k in ["突破", "breakout", "hhv", "llv", "唐奇安", "通道", "highest", "lowest"]):
        return "breakout"
    return "ma_trend"



def detect_ma_periods(text: str) -> List[int]:
    periods = [int(x) for x in re.findall(r"(?:MA|EMA)\([^,]+,\s*(\d{1,3})\)", text, flags=re.I)]
    return periods or [int(x) for x in re.findall(r"\b\d{1,3}\b", text)]



def main_outputs_for_price_inertia() -> List[tuple]:
    return [
        ("line", "短SMVWAP", "SHORTV", "READY", ["COLORWHITE", "LINETHICK2"]),
        ("line", "长SMVWAP", "LONGV", "READY", ["COLORYELLOW", "LINETHICK2"]),
        ("line", "阈值线", "THR", "READY", ["COLORCYAN"]),
        ("line", "持有状态线", "C", "CONDH", ["COLORRED", "LINETHICK3"]),
        ("icon", "B1", "L*0.98", 1),
        ("icon", "S1", "H*1.02", 2),
        ("text", "B1", "L*0.96", "B"),
        ("text", "S1", "H*1.04", "S"),
    ]



def sub_outputs_for_price_inertia() -> List[tuple]:
    return [
        ("line", "动量线", "ZSCORE", "READY", ["COLORWHITE", "LINETHICK2"]),
        ("line", "趋势差", "MOM", "READY", ["COLORYELLOW"]),
        ("line", "持有轴", "STATE", "READY", ["COLORRED", "LINETHICK2"]),
        ("line", "零轴", "0", "READY", ["COLORCYAN"]),
        ("icon", "B1", "ZSCORE", 1),
        ("icon", "S1", "ZSCORE", 2),
    ]



def spec_price_inertia(text: str, formula_type: str) -> Dict[str, Any]:
    n1 = extract_param(text, ["N1", "短周期", "short"], 16)
    n2 = extract_param(text, ["N2", "长周期", "long"], 189)
    n3 = extract_param(text, ["N3", "标准差", "std"], 20)
    sdx = extract_param(text, ["SDX", "偏移系数", "threshold_bias"], -0.7)
    return {
        "pattern": "price_inertia",
        "formula_type": formula_type,
        "params": {"N1": n1, "N2": n2, "N3": n3, "SDX": sdx},
        "definitions": [
            ("TPR", "(H+L+C)/3"),
            ("READY", "BARSCOUNT(C)>=MAX(N2,N3)"),
            ("SHORTV", "SUM(TPR*VOL,N1)/MAX(SUM(VOL,N1),1)"),
            ("LONGV", "SUM(TPR*VOL,N2)/MAX(SUM(VOL,N2),1)"),
            ("DEV", "STD(C-LONGV,N3)"),
            ("SAFEDEV", "MAX(DEV,0.01)"),
            ("THR", "LONGV+SDX*DEV"),
            ("UPT", "LONGV>REF(LONGV,1)"),
            ("CONDH", "READY AND UPT AND C>SHORTV AND C>THR"),
            ("B1", "CONDH AND REF(CONDH,1)=0"),
            ("S1", "REF(CONDH,1)=1 AND CONDH=0"),
            ("MOM", "SHORTV-LONGV"),
            ("ZSCORE", "(C-LONGV)/SAFEDEV"),
            ("STATE", "IF(CONDH,1,0)"),
        ],
        "visual_outputs": {
            "main_chart": main_outputs_for_price_inertia(),
            "sub_chart": sub_outputs_for_price_inertia(),
        },
        "selection_expr": "B1",
        "alert_expr": "B1 OR S1",
        "assumptions": [
            "主图/副图/选股/预警共用同一套状态机定义，不复刻完整回测收益。",
            "实时 VWAP 在日线公式中不可精确恢复，这里采用区间 VWAP 近似。",
        ],
        "approximations": ["SMVWAP 用区间 VWAP + 标准差阈值近似实现。"],
    }



def main_outputs_for_ma() -> List[tuple]:
    return [
        ("line", "快线", "FAST", "READY", ["COLORWHITE", "LINETHICK2"]),
        ("line", "慢线", "SLOW", "READY", ["COLORYELLOW", "LINETHICK2"]),
        ("line", "持有状态线", "C", "CONDH", ["COLORRED", "LINETHICK3"]),
        ("icon", "B1", "L*0.98", 1),
        ("icon", "S1", "H*1.02", 2),
        ("text", "B1", "L*0.96", "B"),
        ("text", "S1", "H*1.04", "S"),
    ]



def sub_outputs_for_ma() -> List[tuple]:
    return [
        ("line", "差离值", "DIFF", "READY", ["COLORWHITE", "LINETHICK2"]),
        ("line", "信号线", "SIGNAL", "READY", ["COLORYELLOW", "LINETHICK2"]),
        ("line", "持有轴", "STATE", "READY", ["COLORRED"]),
        ("line", "零轴", "0", "READY", ["COLORCYAN"]),
        ("icon", "B1", "DIFF", 1),
        ("icon", "S1", "DIFF", 2),
    ]



def spec_ma_trend(text: str, formula_type: str) -> Dict[str, Any]:
    nums = detect_ma_periods(text)
    n1 = nums[0] if nums else 5
    n2 = nums[1] if len(nums) > 1 else 20
    n3 = max(2, min(10, max(2, n1 // 2)))
    fn = "EMA" if "EMA(" in text.upper() else "MA"
    use_cross = "CROSS(" in text.upper() or any(k in text.lower() for k in ["金叉", "死叉", "crossover", "crossunder", "上穿", "下穿"])
    defs = [
        ("READY", "BARSCOUNT(C)>=MAX(N1,N2)"),
        ("FAST", f"{fn}(C,N1)"),
        ("SLOW", f"{fn}(C,N2)"),
    ]
    if use_cross:
        defs += [
            ("B1", "READY AND CROSS(FAST,SLOW)"),
            ("S1", "READY AND CROSS(SLOW,FAST)"),
            ("CONDH", "BARSLAST(B1)<BARSLAST(S1) OR S1=0"),
        ]
    else:
        defs += [
            ("CONDH", "READY AND C>FAST AND FAST>SLOW AND SLOW>REF(SLOW,1)"),
            ("B1", "CONDH AND REF(CONDH,1)=0"),
            ("S1", "REF(CONDH,1)=1 AND CONDH=0"),
        ]
    defs += [
        ("DIFF", "FAST-SLOW"),
        ("SIGNAL", "MA(DIFF,N3)"),
        ("STATE", "IF(CONDH,1,0)"),
    ]
    return {
        "pattern": "ma_trend",
        "formula_type": formula_type,
        "params": {"N1": n1, "N2": n2, "N3": n3},
        "definitions": defs,
        "visual_outputs": {
            "main_chart": main_outputs_for_ma(),
            "sub_chart": sub_outputs_for_ma(),
        },
        "selection_expr": "B1",
        "alert_expr": "B1 OR S1",
        "assumptions": [
            "快慢线交叉用于统一驱动主图/副图/选股/预警输出。",
            "当输入只描述趋势而非交叉时，选股/预警默认使用状态由假转真的边沿信号。",
        ],
        "approximations": [],
    }



def main_outputs_for_breakout() -> List[tuple]:
    return [
        ("line", "上轨", "UPPER", "READY", ["COLORYELLOW", "LINETHICK2"]),
        ("line", "中轨", "MID", "READY", ["COLORWHITE"]),
        ("line", "下轨", "LOWER", "READY", ["COLORCYAN", "LINETHICK2"]),
        ("line", "持有状态线", "C", "CONDH", ["COLORRED", "LINETHICK3"]),
        ("icon", "B1", "L*0.98", 1),
        ("icon", "S1", "H*1.02", 2),
        ("text", "B1", "L*0.96", "B"),
        ("text", "S1", "H*1.04", "S"),
    ]



def sub_outputs_for_breakout() -> List[tuple]:
    return [
        ("line", "区间位置", "BIAS", "READY", ["COLORWHITE", "LINETHICK2"]),
        ("line", "持有轴", "STATE", "READY", ["COLORRED"]),
        ("line", "零轴", "0", "READY", ["COLORCYAN"]),
        ("icon", "B1", "BIAS", 1),
        ("icon", "S1", "BIAS", 2),
    ]



def spec_breakout(text: str, formula_type: str) -> Dict[str, Any]:
    nums = [int(x) for x in re.findall(r"\b\d{1,3}\b", text)]
    n1 = nums[0] if nums else 20
    return {
        "pattern": "breakout",
        "formula_type": formula_type,
        "params": {"N1": n1},
        "definitions": [
            ("READY", "BARSCOUNT(C)>=N1"),
            ("UPPER", "HHV(H,N1)"),
            ("LOWER", "LLV(L,N1)"),
            ("MID", "(UPPER+LOWER)/2"),
            ("SPAN", "MAX(UPPER-LOWER,0.01)"),
            ("B1", "READY AND CROSS(C,REF(UPPER,1))"),
            ("S1", "READY AND CROSS(REF(LOWER,1),C)"),
            ("CONDH", "BARSLAST(B1)<BARSLAST(S1) OR S1=0"),
            ("BIAS", "((C-LOWER)/SPAN-0.5)*2"),
            ("STATE", "IF(CONDH,1,0)"),
        ],
        "visual_outputs": {
            "main_chart": main_outputs_for_breakout(),
            "sub_chart": sub_outputs_for_breakout(),
        },
        "selection_expr": "B1",
        "alert_expr": "B1 OR S1",
        "assumptions": ["突破类需求统一按区间突破状态机处理，不包含止损止盈回测。"],
        "approximations": [],
    }



def build_spec(text: str, mode: str = "auto", formula_type: Optional[str] = None) -> Dict[str, Any]:
    resolved_mode = resolve_mode(text, mode)
    normalized_text = text
    if resolved_mode == "python":
        normalized_text = normalize_python(text)
    elif resolved_mode == "pine":
        normalized_text = normalize_pine(text)

    actual_formula_type = choose_formula_type(text + "\n" + normalized_text, explicit=formula_type)
    unsupported = detect_unsupported(text + "\n" + normalized_text)
    pattern = choose_pattern(normalized_text)

    if pattern == "price_inertia":
        spec = spec_price_inertia(normalized_text, actual_formula_type)
    elif pattern == "breakout":
        spec = spec_breakout(normalized_text, actual_formula_type)
    else:
        spec = spec_ma_trend(normalized_text, actual_formula_type)

    spec["unsupported"] = unsupported
    spec["mode"] = resolved_mode
    spec["normalized_source"] = normalized_text
    return spec



def render_visual_output(output: tuple) -> str:
    kind = output[0]
    if kind == "line":
        _, name, expr, guard, styles = output
        style_suffix = "," + ",".join(styles) if styles else ""
        return f"{name}:IF({guard},{expr},DRAWNULL){style_suffix};"
    if kind == "icon":
        _, cond, price, icon_type = output
        return f"DRAWICON({cond},{price},{icon_type});"
    if kind == "text":
        _, cond, price, text = output
        return f"DRAWTEXT({cond},{price},'{text}');"
    raise ValueError(f"unknown output kind: {kind}")



def render_formula(spec: Dict[str, Any]) -> str:
    lines: List[str] = []
    for name, value in spec["params"].items():
        if isinstance(value, float):
            lines.append(f"{name}:={value};")
        else:
            lines.append(f"{name}:={int(value)};")
    for name, expr in spec["definitions"]:
        lines.append(f"{name}:={expr};")

    lines.append("")
    formula_type = spec["formula_type"]
    if formula_type in {"main_chart", "sub_chart"}:
        for output in spec["visual_outputs"][formula_type]:
            lines.append(render_visual_output(output))
    elif formula_type == "screener":
        lines.append(f"XG:{spec['selection_expr']};")
    elif formula_type == "alert":
        lines.append(f"ALERT:{spec['alert_expr']};")
    else:
        raise ValueError(f"unknown formula type: {formula_type}")

    return "\n".join(lines)



def validate_formula(formula: str, formula_type: str) -> Dict[str, Any]:
    funcs = re.findall(r"\b([A-Z][A-Z0-9_]*)\s*\(", formula)
    funcs = dedup(funcs)
    future = [f for f in funcs if f in FUTURE_FUNCTIONS]
    unknown = [f for f in funcs if f not in SUPPORTED_FUNCTIONS and f not in FUTURE_FUNCTIONS]
    has_barscount = "BARSCOUNT(" in formula
    has_visual_markers = any(token in formula for token in ["DRAWICON(B1", "DRAWICON(S1", "DRAWTEXT(B1", "DRAWTEXT(S1"])
    has_screener_terminal = re.search(r"\bXG\s*:", formula) is not None
    has_alert_terminal = re.search(r"\bALERT\s*:", formula) is not None
    type_violations: List[str] = []
    compatibility_warnings: List[str] = []

    if formula_type in {"screener", "alert"} and any(token in formula for token in ["DRAWICON(", "DRAWTEXT("]):
        type_violations.append("条件公式不应包含主图/副图标记绘制语句")
    if formula_type == "screener" and not has_screener_terminal:
        type_violations.append("选股公式缺少 XG 输出")
    if formula_type == "alert" and not has_alert_terminal:
        type_violations.append("预警公式缺少 ALERT 输出")
    if formula_type in {"main_chart", "sub_chart"} and not has_visual_markers:
        type_violations.append("图形公式缺少买卖信号标记")

    assigned_names = dedup(re.findall(r"(?m)^\s*([A-Z][A-Z0-9_]*)\s*:=", formula))
    reserved_variable_hits = [name for name in assigned_names if name in RESERVED_VARIABLE_NAMES]
    if reserved_variable_hits:
        compatibility_warnings.append(f"变量名可能与通达信内置函数/保留名冲突: {', '.join(reserved_variable_hits)}")

    bare_not_hits = dedup(re.findall(r"\bNOT\s+([A-Z][A-Z0-9_]*)\b", formula))
    if bare_not_hits:
        compatibility_warnings.append("部分通达信版本不接受裸 NOT 变量写法，建议改成 NOT(X) 或 X=0")

    return {
        "functions_seen": funcs,
        "future_functions": future,
        "unknown_functions": unknown,
        "has_sample_guard": has_barscount,
        "has_signal_markers": has_visual_markers,
        "has_screener_terminal": has_screener_terminal,
        "has_alert_terminal": has_alert_terminal,
        "reserved_variable_hits": reserved_variable_hits,
        "bare_not_hits": bare_not_hits,
        "compatibility_warnings": compatibility_warnings,
        "type_violations": type_violations,
        "ok": not future and not type_violations,
    }



def generate(text: str, mode: str = "auto", formula_type: Optional[str] = None) -> Dict[str, Any]:
    spec = build_spec(text, mode=mode, formula_type=formula_type)
    formula = render_formula(spec)
    validation = validate_formula(formula, spec["formula_type"])
    warnings = []
    if spec["unsupported"]:
        warnings.append("输入中含当前子集不支持结构，结果仅保留可映射部分。")
    if spec["approximations"]:
        warnings.append("当前结果包含近似实现，请确认是否接受。")
    if validation["type_violations"]:
        warnings.extend(validation["type_violations"])
    if validation["compatibility_warnings"]:
        warnings.extend(validation["compatibility_warnings"])

    status = "success"
    if spec["unsupported"]:
        status = "partial_success"
    if validation["future_functions"] or validation["type_violations"]:
        status = "unsupported"

    return {
        "ok": validation["ok"],
        "status": status,
        "mode": spec["mode"],
        "pattern": spec["pattern"],
        "formula_type": spec["formula_type"],
        "params": spec["params"],
        "formula": formula,
        "assumptions": spec["assumptions"],
        "approximations": spec["approximations"],
        "unsupported": spec["unsupported"],
        "warnings": dedup(warnings),
        "validation": validation,
        "normalized_source": spec["normalized_source"],
        "selection_expr": spec["selection_expr"],
        "alert_expr": spec["alert_expr"],
    }



def load_text(prompt: Optional[str] = None, source_file: Optional[str] = None) -> str:
    if prompt:
        return prompt
    if source_file:
        return Path(source_file).read_text(encoding="utf-8")
    raise SystemExit("need --prompt or --source-file")



def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Tongdaxin formulas for main/sub/screener/alert use cases")
    parser.add_argument("--prompt")
    parser.add_argument("--source-file")
    parser.add_argument("--mode", default="auto", choices=["auto", "prompt", "python", "pine", "strategy-description"])
    parser.add_argument("--formula-type", choices=sorted(FORMULA_TYPES))
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--out")
    args = parser.parse_args()

    text = load_text(args.prompt, args.source_file)
    result = generate(text, mode=args.mode, formula_type=args.formula_type)
    payload = json.dumps(result, ensure_ascii=False, indent=2) if args.json else result["formula"]

    if args.out:
        Path(args.out).write_text(payload + ("\n" if not payload.endswith("\n") else ""), encoding="utf-8")
    print(payload)


if __name__ == "__main__":
    main()
