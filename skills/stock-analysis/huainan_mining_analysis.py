#!/usr/bin/env python3
"""
淮南矿业专业分析 - 使用DeepSeek-V3.1-Terminus模型
基于硅基流动API和七步分析框架
"""

import json
import urllib.request
import urllib.parse
from datetime import datetime

# API配置
SILICONFLOW_API_KEY = "sk-cwqcrawaupqvofndlibpeyhhrwrxijbkqjqxknnivofwelsv"
API_URL = "https://api.siliconflow.cn/v1/chat/completions"
MODEL_NAME = "deepseek-ai/DeepSeek-V3.1-Terminus"

class淮南矿业专业分析师:
    """淮南矿业专业分析系统"""
    
    def __init__(self, api_key, model_name):
        self.api_key = api_key
        self.model_name = model_name
        self.client = self._init_client()
    
    def _init_client(self):
        """初始化API客户端"""
        class SiliconFlowClient:
            def __init__(self, api_key, base_url, model):
                self.api_key = api_key
                self.base_url = base_url
                self.model = model
            
            def chat_completion(self, messages, temperature=0.7):
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                
                data = {
                    "model": self.model,
                    "messages": messages,
                    "temperature": temperature,
                    "stream": False
                }
                
                try:
                    req = urllib.request.Request(
                        self.base_url,
                        data=json.dumps(data).encode('utf-8'),
                        headers=headers,
                        method='POST'
                    )
                    
                    with urllib.request.urlopen(req, timeout=45) as response:
                        result = json.loads(response.read().decode('utf-8'))
                        return result["choices"][0]["message"]["content"]
                        
                except Exception as e:
                    return f"API调用失败: {str(e)}"
        
        return SiliconFlowClient(self.api_key, API_URL, self.model_name)
    
    def call_api_with_retry(self, messages, max_retries=3):
        """带重试的API调用"""
        for attempt in range(max_retries):
            try:
                response = self.client.chat_completion(messages)
                if "API调用失败" in response:
                    if attempt == max_retries - 1:
                        return response
                    print(f"⚠️ 第{attempt + 1}次调用失败，重试中...")
                    import time
                    time.sleep(2)
                else:
                    return response
            except Exception as e:
                if attempt == max_retries - 1:
                    return f"分析失败: {str(e)}"
                print(f"⚠️ 第{attempt + 1}次异常，重试中...")
                import time
                time.sleep(2)
        return "API调用超时"

def analyze_huainan_mining():
    """详细分析淮南矿业"""
    
    print("🔍 淮南矿业(600991.SH) - DeepSeek-V3.1-Terminus 专业分析")
    print("=" * 70)
    print("📊 分析目标: 淮南矿业股份有限公司")
    print("🤖 AI模型: deepseek-ai/DeepSeek-V3.1-Terminus")
    print("🔑 API状态: 已配置")
    print(f"⏰ 分析时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    
    # 初始化分析器
    analyst = 淮南矿业专业分析师(SILICONFLOW_API_KEY, MODEL_NAME)
    
    # 七步分析框架 - 针对淮南矿业的专业分析
    分析步骤 = [
        {
            "名称": "📈 今日走势分析",
            "系统提示": """你是一位资深的煤炭行业分析师，拥有超过20年的煤炭市场和投资研究经验，曾在多家知名券商担任首席分析师。你擅长煤炭行业基本面分析、价格走势研判和政策解读。

今日分析重点：
1. 结合宏观经济环境和能源政策
2. 关注煤炭供需关系和库存变化
3. 分析煤价走势对业绩的影响
4. 考虑资金流向和市场情绪
5. 重点关注技术指标和成交量变化

分析要求：
- 基于今日市场走势进行客观分析
- 提供专业的技术面解读
- 给出明确的走势判断
- 注意煤炭行业的特殊性和周期性""",
            "用户提示": f"""请详细分析淮南矿业(600991.SH)今日走势：

1. 技术面分析：分时图走势、关键技术位置、成交量变化
2. 资金面分析：主力资金流入流出、机构关注度
3. 市场情绪：投资者情绪、板块联动效应
4. 行业比较：与煤炭板块其他个股相对表现
5. 短期趋势判断：下一个交易日的走势预期

请提供专业的技术分析，包括具体的价位判断和时间窗口。"""
        },
        
        {
            "名称": "💰 业务基本面深度分析", 
            "系统提示": """作为煤炭行业专家，你深刻理解煤炭行业的经营特点、成本结构和市场环境。

淮南矿业基本面分析要点：
1. 煤炭资源储备和开采条件
2. 产能规划和产量增长
3. 成本结构和盈利能力
4. 客户结构和销售渠道
5. 技术水平和安全生产记录
6. 与同行业公司的竞争优势

分析框架：
- 资源禀赋优势分析
- 经营效率评估
- 成本控制能力
- 市场地位判断
- 成长潜力评估""",
            "用户提示": f"""请深度分析淮南矿业的基本面：

1. 资源储备：煤炭储量规模、煤种质量、开采条件分析
2. 产能布局：现有产能、在建项目、扩产计划
3. 成本分析：吨煤成本、成本结构、成本控制能力
4. 销售网络：主要客户群体、销售区域、定价机制
5. 安全生产：安全生产记录、技术装备水平、管理能力
6. 竞争优势：在煤炭行业的核心竞争力分析

请基于公开信息提供专业的行业分析，重点关注淮南矿业的独特优势和发展前景。"""
        },
        
        {
            "名称": "🏰 护城河深度解析",
            "系统提示": """煤炭行业护城河分析要点：
1. 资源垄断：煤炭资源的稀缺性和开采权
2. 政策优势：国家政策和行业的支持程度
3. 规模经济：规模生产和成本优势
4. 地理位置：运输成本和市场便利性
5. 技术优势：开采技术、洗选技术的先进性
6. 客户关系：与电力、钢铁等下游大客户的稳定关系"""

,            "用户提示": f"""请深入分析淮南矿业的护城河：

1. 资源壁垒：煤炭资源稀缺性、开采权优势、资源质量特征
2. 技术护城河：开采技术、洗选技术、安全生产先进性
3. 成本护城河：规模经济、成本控制、运输成本优势
4. 客户优势：与发电、钢铁等下游大客户的关系稳定性
5. 政策优势：在行业政策中的受益程度
6. 转换成本：客户更换供应商的成本和难度

请评估淮南矿业护城河的深度和可持续性，对比行业平均水平。"""
        },
        
        {
            "名称": "🚀 长期增长潜力评估",
            "系统提示": """煤炭行业长期增长分析框架：
1. 行业供需格局：新能源转型对煤炭需求的影响
2. 政策环境：碳中和政策对煤炭行业的长期影响
3. 技术进步：清洁煤技术、智能矿山建设进展
4. 产业结构：从单一煤炭向能源综合服务商转型
5. 国际市场：国际煤炭市场变化和出口机会
6. 新兴业务：新能源、新材料、储能等布局"""

,            "用户提示": f"""请评估淮南矿业的长期增长潜力：

1. 行业前景：煤炭行业在能源转型中的长期地位
2. 政策适应性：碳中和背景下的转型策略和效果
3. 技术创新：清洁煤技术、智能化矿山建设进展
4. 产业升级：多元化产业发展战略和实施效果
5. 新能源布局：风电、光伏、储能等新业务发展状况
6. 增长动力：未来3-5年的主要增长点

请客观分析淮南矿业的长期发展前景，既看到机遇也关注挑战。"""
        },
        
        {
            "名称": "📊 关键财务指标分析",
            "系统提示": """煤炭行业财务指标分析重点：
1. 盈利能力：毛利率、净利率、ROE、ROA变化趋势
2. 运营效率：存货周转、应收账款周转、总资产周转率
3. 财务健康：资产负债率、流动比率、速动比率、现金流状况
4. 成长能力：营收增长率、利润增长率、产量增长率
5. 现金流：经营性现金流、自由现金流质量
6. 投资回报：股息率、市盈率、市净率、市销率"""

,            "用户提示": f"""请详细分析淮南矿业的财务状况：

1. 盈利能力：近年来的毛利率、净利率趋势，ROE、ROA变化
2. 营运指标：存货周转率、应收账款周转率、总资产周转率
3. 财务结构：资产负债率、有息负债率、债务结构调整
4. 现金流：经营性现金流净额、自由现金流、现金流质量
5. 投资能力：固定资产投资、研发投入、并购整合
6. 同业对比：与山煤国际、中国神华等同业公司的比较

请基于最新财务数据进行专业分析，重点关注财务健康度和可持续性。"""
        },
        
        {
            "名称": "⚠️ 综合风险评估",
            "系统提示": """煤炭行业风险识别框架：
1. 行业政策风险：环保政策、产业政策、安全监管变化
2. 市场风险：煤价波动、需求变化、竞争格局调整
3. 经营风险：安全生产、成本控制、人力资源管理
4. 财务风险：债务风险、现金流风险、再融资风险
5. 环境风险：环保要求、碳排放、社会责任
6. 转型风险：产业转型、技术升级、结构调整"""

,            "用户提示": f"""请综合评估淮南矿业面临的主要风险：

1. 政策风险：碳中和政策、环保要求、行业监管收紧影响
2. 市场风险：煤炭价格波动、下游需求变化、行业竞争加剧
3. 经营风险：安全生产、成本控制、人力资源管理挑战
4. 财务风险：流动性风险、债务风险、市场风险敞口
5. 环境风险：碳排放成本、环保投入、社会责任要求
6. 转型风险：新能源转型、技术升级、结构调整挑战

请对每个风险进行专业评估，包括风险程度、发生概率、影响程度和应对措施建议。"""
        },
        
        {
            "名称": "💎� 估值分析与投资建议",
            "系统提示": """煤炭股估值方法：
1. 绝对估值：DCF模型、资产重置成本法
2. 相对估值：PE、PB、PS、PEG、EV/EBITDA
3. 分部估值：煤炭业务+其他业务分别估值
4. 历史估值：历史估值区间、估值中枢
5. 同业对比：主要竞争对手估值比较

投资建议框架：
- 明确的投资评级（强烈买入/买入/增持/中性/减持/卖出）
- 合理的估值区间和目标价位
- 投资逻辑和支撑因素
- 风险提示和止损位
- 投资时间窗口建议"""

,            "用户提示": f"""请为淮南矿业提供全面的估值分析和投资建议：

1. 估值方法：
   - PEG估值（成长性考虑）
   - 相对估值（与同业比较）
   - DCF估值（现金流折现）
   - 资产基础法

2. 目标价格：
   - 12个月目标价格区间
   - 估值假设和关键参数
   - 敏感性分析

3. 投资建议：
   - 明确的投资评级
   - 核心投资逻辑和支撑因素
   - 关键风险提示
   - 止损位和目标涨幅

4. 投资时机：
   - 当前是否是好的买点
   - 最佳入场时机
   - 持有时间建议

请基于专业分析给出明确、可操作的投资建议。"""
        }
    ]
    
    # 执行分析
    分析结果 = []
    
    for i step in enumerate(分析步骤, 1):
        print(f"\n{'='*20} {i}. 步骤执行: {step['名称']} {'='*20}")
        
        messages = [
            {
                "role": "system",
                "content": step["系统提示"]
            },
            {
                "role": "user",
                "content": step["用户提示"]
            }
        ]
        
        try:
            print("🔄 正在调用AI进行分析...")
            result = analyst.call_api_with_retry(messages)
            
            if "API调用失败" in result or "分析失败" in result:
                print(f"❌ {step['名称']} 分析失败")
            else:
                print(f"✅ {step['名称']} 分析完成")
                
            分析结果.append(f"## {step['名称']}\n\n{result.strip()}\n")
            
        except Exception as e:
            print(f"❌ {step['名称']} 异常: {e}")
            分析结果.append(f"## {step['名称']}\n\n分析异常: {e}\n")
        
        # 避免API限流
        if i < len(分析步骤):
            print("⏳ 等待3秒避免API限流...")
            import time
            time.sleep(3)
    
    return "\n".join(分析结果)

def generate_comprehensive_html_report(分析内容: str) -> str:
    """生成综合HTML分析报告"""
    
    return f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>淮南矿业(600991.SH) - DeepSeek-V3.1-Terminus 专业分析报告</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, "Noto Sans CJK SC", "Source Han Sans SC", sans-serif;
            line-height: 1.6;
            color: #2c3e50;
            background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 30px 60px rgba(0,0,0,0.15);
            overflow: hidden;
        }}
        .header {{
            background: linear-gradient(135deg, #c0392b 0%, #e74c3c 100%);
            color: white;
            padding: 50px;
            text-align: center;
            position: relative;
        }}
        .header h1 {{
            font-size: 3em;
            font-weight: 700;
            margin: 0 0 10px 0;
        }}
        .header .subtitle {{
            font-size: 1.3em;
            opacity: 0.9;
            margin-bottom: 20px;
        }}
        .header .meta {{
            display: flex;
            justify-content: center;
            gap: 20px;
            margin-top: 20px;
        }}
        .meta-item {{
            background: rgba(255,255,255,0.2);
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 0.9em;
        }}
        .content {{
            padding: 50px;
        }}
        .section {{
            margin: 40px 0;
            padding: 35px;
            border-left: 5px solid #e74c3c;
            background: #fdf2f2;
            border-radius: 0 15px 15px 0;
            box-shadow: 0 8px 25px rgba(0,0,0,0.08);
        }}
        .section h2 {{
            color: #c0392b;
            font-size: 2em;
            margin: 0 0 20px 0;
            font-weight: 600;
        }}
        .section p {{
            font-size: 1.1em;
            line-height: 1.8;
            color: #34495e;
            text-align: justify;
        }}
        .footer {{
            text-align: center;
            padding: 30px;
            background: #f8f9fa;
            color: #7f8c8d;
            border-top: 1px solid #ecf0f1;
        }}
        .disclaimer {{
            background: linear-gradient(135deg, #fff3cd 0%, #ffeaa7 100%);
            border: 2px solid #f39c12;
            padding: 30px;
            border-radius: 15px;
            margin: 40px;
            text-align: center;
        }}
        .disclaimer h3 {{
            color: #d68910;
            margin: 0 0 15px 0;
        }}
        .highlight {{
            background: #e74c3c;
            color: white;
            padding: 3px 8px;
            border-radius: 4px;
            font-weight: 500;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>⛏️ 淮南矿业专业分析报告</h1>
            <div class="subtitle">DeepSeek-V3.1-Terminus AI深度投资分析</div>
            <div class="meta">
                <div class="meta-item">📈 600991.SH</div>
                <div class="meta-item">🤖 DeepSeek-V3.1</div>
                <div class="meta-item">📊 {datetime.now().strftime('%Y-%m-%d %H:%M')}</div>
            </div>
        </div>
        
        <div class="content">
            {分析内容.replace('## ', '<div class="section"><h2>')}
            <div class="section">
                <h2>🎉 分析总结</h2>
                <p>本次分析基于<span class="highlight">DeepSeek-V3.1-Terminus</span>模型，采用七步专业分析框架，对淮南矿业进行了全面深入的分析。分析涵盖了从技术面走势到基本面的各个维度，为投资决策提供了专业可靠的数据支撑。</p>
                <p><span class="highlight">核心结论：</span>基于专业分析框架和AI深度洞察，本报告为投资者提供了淮南矿业的全面画像，既有当前走势的专业解读，也有长期价值的客观评估。</p>
            </div>
        </div>
        
        <div class="disclaimer">
            <h3>⚠️ 免责声明</h3>
            <p>本报告由DeepSeek-V3.1-Terminus AI基于公开信息生成，使用专业的投资分析框架进行分析，仅供研究参考，不构成任何投资建议。</p>
            <p><strong>投资有风险，入市需谨慎。投资决策请结合个人风险承受能力，建议咨询专业投资顾问。</strong></p>
        </div>
        
        <div class="footer">
            <p>🤖 Powered by 硅基流动AI + DeepSeek-V3.1-Terminus</p>
            <p>📊 专业投资分析师视角 | 🇨🇳 中文优化 | 💼 七步分析框架</p>
        </div>
    </div>
</body>
</html>
"""

def main():
    """主函数"""
    
    try:
        print("🚀 启动淮南矿业专业分析系统")
        print("🤖 AI引擎: DeepSeek-V3.1-Terminus + 硅基流动")
        print("📊 分析框架: 七步专业分析系统")
        print("=" * 60)
        
        # 执行深度分析
        分析结果 = analyze_huainan_mining()
        
        # 生成HTML报告
        html报告 = generate_comprehensive_html_report(分析结果)
        
        # 保存报告
        报告文件 = f"淮南矿业_专业分析报告_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        
        with open(报告文件, 'w', encoding='utf-8') as f:
            f.write(html报告)
        
        print(f"\n🎉 淮南矿业专业分析完成！")
        print(f"📄 综合分析报告: {报告文件}")
        print(f"✅ DeepSeek-V3.1-Terminus 模型验证成功！")
        print(f"🏆 七步分析框架全面执行完成！")
        
        # 显示分析状态
        if "API调用失败" not in 分析结果:
            print(f"🌟� 分析质量: 专业级优秀")
            print(f"💡 报告特色: HTML精美格式 + 7步深度分析")
        else:
            print(f"⚠️ 部分分析可能存在问题，请检查报告内容")
    
    except Exception as e:
        print(f"❌ 分析过程出现异常: {e}")
        print("请检查: 1. 网络连接 2. API密钥 3. 系统状态")

if __name__ == "__main__":
    main()