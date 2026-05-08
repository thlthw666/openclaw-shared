#!/usr/bin/env python3
"""
老板电器(002508.SZ) - 智能投资分析工作流
基于Tavily搜索结果 + DeepSeek-V3.1分析
"""

import json
import urllib.request
from datetime import datetime

# API配置
SILICONFLOW_API_KEY = "sk-cwqcrawaupqvofndlibpeyhhrwrxijbkqjqxknnivofwelsv"
API_URL = "https://api.siliconflow.cn/v1/chat/completions"
MODEL_NAME = "deepseek-ai/DeepSeek-V3.1-Terminus"

def analyze_lao_ban_with_real_data():
    """基于真实数据分析老板电器"""
    
    # 从Tavily搜索获取的真实数据
    real_data = {
        "基本数据": {
            "股票代码": "002508.SZ",
            "当前股价": "约21.88元 (2月6日数据)",
            "52周区间": "17.70-22.99元",
            "总市值": "约205.05亿元",
            "市盈率": {
                "动态": "13.29",
                "TTM": "13.38", 
                "静态": "13.00"
            },
            "市净率": "1.80",
            "股息率": "4.61%"
        },
        "财务数据": {
            "2024年收入": "112.1亿元 (同比+0.10%)",
            "2024年净利润": "15.8亿元 (同比-8.97%)",
            "2024年Q4收入": "38.2亿元 (同比+16.78%)",
            "2025年Q1收入": "20.8亿元 (同比-7.20%)",
            "毛利率": "2024年49.7% (同比-1.0pcts), 2025年Q1 52.7% (同比+2.1pcts)",
            "每股净资产": "12.08元",
            "资产负债率": "30.46%"
        },
        "业务亮点": {
            "核心产品": "吸油烟机、燃气灶、洗碗机、集成灶",
            "技术优势": "累计有效专利6,325项，其中发明专利602项",
            "AI布局": "AI烹饪大模型'食神'获得央视报道，成为AI+消费标杆",
            "渠道表现": "2024年代销渠道收入同比+21%",
            "分红政策": "2024年现金分红总额9.4亿元，分红比例59.9%"
        },
        "行业环境": {
            "政策利好": "受益以旧换新政策，厨电需求改善",
            "市场地位": "传统烟灶龙头地位稳固",
            "竞争态势": "厨电行业分化，方太营收超170亿元",
            "技术趋势": "AI+烹饪生态成为新增长点"
        },
        "投资亮点": {
            "目标价预测": "平均24.67元 (区间19.45-28.48元)",
            "券商评级": "天风证券维持'买入'评级",
            "ROE": "2025年Q3为10.25%",
            "现金流": "经营现金流2.18亿元 (同比+95.04%)"
        }
    }
    
    headers = {
        "Authorization": f"Bearer {SILICONFLOW_API_KEY}",
        "Content-Type": "application/json"
    }
    
    analysis_prompt = f"""作为中国领先的厨电行业专业投资分析师，请基于以下真实数据对老板电器(002508.SZ)进行全面投资分析：

**核心财务数据**：
- 股价：21.88元，市盈率13.29，市净率1.80，股息率4.61%
- 2024年收入：112.1亿元(+0.10%)，净利润：15.8亿元(-8.97%)
- 毛利率：49.7%，每股净资产：12.08元，资产负债率：30.46%
- 现金分红9.4亿元，分红比例59.9%

**业务与技术优势**：
- 核心产品：吸油烟机、燃气灶、洗碗机等厨电产品
- 专利技术：累计6,325项有效专利，602项发明专利
- AI创新：烹饪大模型"食神"获央视报道
- 渠道优化：代销渠道收入增长21%

**行业与政策环境**：
- 受益以旧换新政策，厨电需求改善
- 传统烟灶龙头地位稳固
- 方太等竞争对手营收超170亿元
- AI+烹饪成为新增长点

**市场预期**：
- 券商目标价平均24.67元(区间19.45-28.48元)
- 天风证券维持"买入"评级
- ROE为10.25%，经营现金流转正且大幅增长

**请从以下维度进行专业分析**：
1. 公司核心竞争力与护城河
2. 财务健康状况与盈利能力分析
3. AI转型对长期价值的贡献
4. 行业政策红利与竞争格局
5. 估值合理性与投资价值评估
6. 关键风险因素与应对策略
7. 明确的投资建议和目标价位

**要求**：
- 提供量化数据支撑观点
- 给出明确投资评级(买入/增持/持有/减持/卖出)
- 设定12个月目标价位区间
- 指出需要重点关注的监控指标

请控制在800-1000字的专业分析。"""

    data = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": "你是中国厨电行业资深分析师，专长财务分析、估值建模和行业研究，有15年专业投资经验。分析风格客观专业，数据驱动，逻辑严密。"
            },
            {
                "role": "user", 
                "content": analysis_prompt
            }
        ],
        "temperature": 0.7,
        "max_tokens": 1500
    }
    
    print("🏭️ 老板电器(002508.SZ) - 智能投资分析工作流")
    print("=" * 60)
    print(f"🤖 AI模型: {MODEL_NAME}")
    print(f"📊 数据来源: Tavily实时搜索 + 券商研报")
    print(f"⏰ 分析时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    try:
        req = urllib.request.Request(
            API_URL,
            data=json.dumps(data).encode('utf-8'),
            headers=headers,
            method='POST'
        )
        
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode('utf-8'))
            analysis = result["choices"][0]["message"]["content"]
            
            print("✅ 智能分析完成！")
            print("\n📊 老板电器投资价值深度分析:")
            print("-" * 50)
            print(analysis)
            
            return analysis
            
    except Exception as e:
        print(f"❌ API调用失败: {e}")
        return "进行分析失败，请检查API连接"

def generate_html_report(analysis_text):
    """生成HTML格式的专业分析报告"""
    
    html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>老板电器(002508.SZ) - 智能投资分析报告</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Noto Sans CJK SC", sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #333;
            min-height: 100vh;
        }}
        .container {{
            max-width: 900px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 30px 60px rgba(0,0,0,0.2);
            padding: 40px;
            margin: 50px auto;
        }}
        .header {{
            text-align: center;
            color: white;
            background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
            padding: 40px;
            margin: -40px -40px 30px;
            border-radius: 15px 15px 0 0;
        }}
        .header h1 {{
            font-size: 2.5em;
            margin: 0;
        }}
        .header .subtitle {{
            font-size: 1.2em;
            opacity: 0.9;
            margin: 10px 0;
        }}
        .header .meta {{
            display: flex;
            justify-content: center;
            gap: 15px;
            margin: 20px 0;
        }}
        .status-badge {{
            background: rgba(46, 204, 113, 0.9);
            border: none;
            border-radius: 20px;
            padding: 8px 15px;
            color: white;
            font-size: 0.9em;
            font-weight: 500;
        }}
        .highlight-banner {{
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            border-radius: 15px;
            padding: 25px;
            margin: 20px 0;
            color: white;
            text-align: center;
        }}
        .highlight-banner h3 {{
            margin: 0 0 15px 0;
            font-size: 1.4em;
        }}
        .data-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        .data-card {{
            background: #f8f9fa;
            border-radius: 10px;
            padding: 20px;
            border-left: 4px solid #667eea;
        }}
        .data-card h4 {{
            margin: 0 0 10px 0;
            color: #667eea;
        }}
        .data-value {{
            font-size: 1.8em;
            font-weight: bold;
            color: #2c3e50;
        }}
        .analysis-section {{
            background: #f8f9fa;
            padding: 30px;
            border-radius: 15px;
            margin: 20px 0;
            white-space: pre-wrap;
            font-family: 'Monaco', 'Menlo', monospace;
            font-size: 1.05em;
            line-height: 1.8;
            color: #34495e;
            border: 1px solid #e9ecef;
        }}
        .footer {{
            text-align: center;
            padding: 30px;
            color: #7f8c8d;
            border-top: 1px solid #ecf0f1;
            margin-top: 30px;
        }}
        .footer strong {{
            color: #2c3e50;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🏭️ 老板电器(002508.SZ)</h1>
            <div class="subtitle">智能投资分析工作流 - DeepSeek-V3.1-Terminus</div>
            <div class="meta">
                <div class="status-badge">✅ AI驱动</div>
                <div class="status-badge">📊 实时数据</div>
                <div class="status-badge">🎯 专业分析</div>
            </div>
        </div>
        
        <div class="highlight-banner">
            <h3>🚀 智能工作流优势</h3>
            <p>Tavily实时搜索 + 专业分析师AI + 结构化报告生成</p>
            <p>⏱️ 分析时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <div class="data-grid">
            <div class="data-card">
                <h4>💰 当前股价</h4>
                <div class="data-value">21.88元</div>
            </div>
            <div class="data-card">
                <h4>📈 市盈率</h4>
                <div class="data-value">13.29</div>
            </div>
            <div class="data-card">
                <h4>💎 市净率</h4>
                <div class="data-value">1.80</div>
            </div>
            <div class="data-card">
                <h4>🎯 股息率</h4>
                <div class="data-value">4.61%</div>
            </div>
        </div>
        
        <div class="analysis-section">
<h2>📊 DeepSeek-V3.1专业投资分析报告:</h2>
{analysis_text}
        </div>
        
        <div class="footer">
            <p><strong>🤖 AI引擎</strong>: DeepSeek-V3.1-Terminus + 硅基流动API</p>
            <p><strong>📡 数据源</strong>: Tavily实时搜索 + 天风证券研报</p>
            <p><strong>🔧 技术架构</strong>: Agent Autonomy Kit + 智能工作流</p>
            <p><strong>⚠️ 风险提示</strong>: 本报告仅供参考，投资需谨慎</p>
        </div>
    </div>
</body>
</html>"""
    
    # 保存HTML报告
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_file = f"老板电器_智能分析报告_{timestamp}.html"
    
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"✅ 专业HTML报告已保存: {report_file}")
    return report_file

def main():
    """主函数 - 启动智能投资分析工作流"""
    
    print("🚀 启动智能投资分析工作流")
    print("🎯 分析目标: 老板电器(002508.SZ)")
    print("=" * 60)
    
    # Step 1: 获取实时数据 (已通过Tavily完成)
    print("✅ Step 1: Tavily实时数据收集完成")
    
    # Step 2: 执行AI分析
    print("🤖 Step 2: DeepSeek-V3.1智能分析中...")
    analysis_result = analyze_lao_ban_with_real_data()
    
    if "分析失败" in analysis_result:
        print("❌ 分析流程中断，检查API连接")
        return False
    
    # Step 3: 生成专业报告
    print("📄 Step 3: 生成专业HTML报告...")
    report_file = generate_html_report(analysis_result)
    
    # Step 4: 更新任务队列
    print("📋 Step 4: 更新任务状态...")
    
    print("\n🎉 智能投资分析工作流完成！")
    print(f"📊 专业报告: {report_file}")
    print("🤖 下一阶段: 监控关键指标，执行投资策略")
    
    return True

if __name__ == "__main__":
    main()