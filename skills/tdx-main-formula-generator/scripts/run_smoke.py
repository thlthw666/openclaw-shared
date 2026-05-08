#!/usr/bin/env python3
import json
from tdx_mvp_core import generate

CASES = [
    {
        "name": "price_inertia_main_prompt",
        "mode": "prompt",
        "text": "把价格惯性策略改成通达信主图，N1=16,N2=189,N3=20,SDX=-0.7，带B/S信号",
        "expected_formula_type": "main_chart",
        "expected_pattern": "price_inertia",
        "contains": ["DRAWICON(B1", "短SMVWAP"],
    },
    {
        "name": "ma_cross_sub_prompt",
        "mode": "prompt",
        "text": "生成一个5/20均线金叉副图，带买卖信号",
        "expected_formula_type": "sub_chart",
        "expected_pattern": "ma_trend",
        "contains": ["差离值", "DRAWICON(B1,DIFF,1)"],
    },
    {
        "name": "breakout_screener_prompt",
        "mode": "prompt",
        "text": "做一个20日突破选股公式",
        "expected_formula_type": "screener",
        "expected_pattern": "breakout",
        "contains": ["XG:B1;"],
    },
    {
        "name": "breakout_alert_prompt",
        "mode": "prompt",
        "text": "做一个20日突破预警公式",
        "expected_formula_type": "alert",
        "expected_pattern": "breakout",
        "contains": ["ALERT:B1 OR S1;"],
    },
    {
        "name": "pine_ma_cross",
        "mode": "pine",
        "text": "//@version=5\nindicator('MA Cross')\nfast = ta.ema(close, 5)\nslow = ta.ema(close, 20)\nbuy = ta.crossover(fast, slow)\nsell = ta.crossunder(fast, slow)",
        "expected_formula_type": "main_chart",
        "expected_pattern": "ma_trend",
        "contains": ["FAST:=EMA(C,N1);", "B1:=READY AND CROSS(FAST,SLOW);"],
    },
    {
        "name": "python_enhanced_df_ewm",
        "mode": "python",
        "text": "fast = df['close'].ewm(span=12, adjust=False).mean()\nslow = df['close'].ewm(span=26, adjust=False).mean()\nbuy = np.where(cross(fast, slow), 1, 0)",
        "expected_formula_type": "main_chart",
        "expected_pattern": "ma_trend",
        "contains": ["N1:=12;", "N2:=26;", "FAST:=EMA(C,N1);"],
    },
]

all_ok = True
for case in CASES:
    result = generate(case["text"], mode=case["mode"])
    checks = {
        "formula_type": result["formula_type"] == case["expected_formula_type"],
        "pattern": result["pattern"] == case["expected_pattern"],
        "validation_ok": result["validation"]["ok"],
        "sample_guard": result["validation"]["has_sample_guard"],
        "contains": all(token in result["formula"] for token in case["contains"]),
    }
    ok = all(checks.values())
    all_ok = all_ok and ok
    print(json.dumps({
        "case": case["name"],
        "ok": ok,
        "checks": checks,
        "formula_type": result["formula_type"],
        "pattern": result["pattern"],
        "future_functions": result["validation"]["future_functions"],
        "unsupported": result["unsupported"],
    }, ensure_ascii=False))

if not all_ok:
    raise SystemExit(1)
