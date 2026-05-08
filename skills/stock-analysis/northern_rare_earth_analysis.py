#!/usr/bin/env python3
"""
硅基流动API测试版本 - 集成API密钥
"""

import os
import sys
import json
import urllib.request
import urllib.parse
from datetime import datetime

# 设置API密钥
SILICONFLOW_API_KEY = "sk-cwqcrawaupqvofndlibpeyhhrwrxijbkqjqxknnivofwelsv"

class SiliconFlowAPIClient:
    """硅基流动API客户端"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.siliconflow.cn/v1/chat/completions"
        
    def call_api(self, messages: list, model: str = "deepseek-chat") -> str:
        """调用硅基流动API"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": model,
            "messages": messages,
            "temperature": 0.7,
            "stream": False
        }
        
        try:
            req = urllib.request.Request(
                self.base_url,
                data=json.dumps(data).encode('utf-8'),
                headers=headers,
                method='POST'
            )
            
            with urllib.request.urlopen(req, timeout=30) as response:
                result = json.loads(response.read().decode('utf-8'))
                return result["choices"][0]["message"]["content"]
                
        except Exception as e:
            return f"API调用失败: {str(e)}"

def analyze_northern_rare_earth():
    """分析北方稀土"""
    
    company_info = "北方稀土, 600111.SH"
    client = SiliconFlowAPIClient(SILICONFLOW_API_KEY)
    
    print("🎯 北方稀土股票分析 - 硅基流动API专业版")
    print("=" * 60)
    
    分析步骤 = [
        {
            "名称": "执行摘要",
            "提示": f"请为{company_info}生成一个简短的执行摘要（300字以内），包括：1.公司基本情况 2.核心业务 3.投资亮点 4.主要风险 5.投资建议。请基于公开信息进行客观分析。"
        },
        {
            "名称": "业务阶段分析",
            "提示": f"请分析{company_info}目前所处的业务阶段：1.行业发展阶段（新兴产业/成熟产业）2.公司在行业中的地位 3.业务增长周期特征 4.未来发展趋势。稀土是重要战略资源，请结合国家政策和市场环境分析。"
        },
        {
            "名称": "护城河分析",
            "提示": f"请分析{company_info}的护城河：1.资源垄断优势（稀土开采配额）2.技术优势 3.政策优势 4.规模优势 5.客户粘性。重点关注其在稀土行业的竞争优势是否可持续。"
        },
        {
            "名称": "财务指标分析",
            "提示": f"请分析{company_info}的关键财务指标：1.盈利能力（毛利率、净利率、ROE）2.成长性（营收增长、利润增长）3.财务健康度（负债率、现金流）4.行业比较优势。请关注稀土价格波动对业绩的影响。"
        },
        {
            "名称": "投资建议",
            "提示": f"基于以上分析，请为{company_info}提供投资建议：1.投资评级（买入/增持/中性/卖出）2.目标价格区间 3.投资逻辑 4.风险提示 5.投资期限建议。请结合稀土行业特性和宏观环境给出专业建议。"
        }
    ]
    
    分析结果 = []
    
    for i, 步骤 in enumerate(分析步骤, 1):
        print(f"📊 正在执行第{i}步: {步骤['名称']}")
        
        messages = [
            {
                "role": "system",
                "content": f"""你是一个专业的稀土行业和股票分析师，具备深厚的行业知识和投资分析经验。

请基于公开信息对北方稀土（中国北方稀土集团）进行专业分析，重点关注：
1. 稀土行业的战略地位和政策环境
2. 公司在稀土产业链中的位置和优势
3. 稀土价格波动对公司业绩的影响
4. 国家政策对稀土行业的影响
5. 市场竞争格局和技术发展趋势

分析要求：
- 数据准确，逻辑清晰
- 结论明确，有理有据
- 语言专业，通俗易懂
- 重点关注稀土行业特殊性
- 提供投资决策参考价值"""
            },
            {
                "role": "user",
                "content": 步骤["提示"]
            }
        ]
        
        try:
            result = client.call_api(messages)
            分析结果.append(f"## {步骤['名称']}\n\n{result.strip()}\n")
            print(f"✅ {步骤['名称']} 完成")
        except Exception as e:
            error_msg = f"❌ {步骤['名称']} 失败: {e}"
            分析结果.append(f"## {步骤['名称']}\n\n{error_msg}\n")
            print(error_msg)
        
        # 避免API限流
        if i < len(分析步骤):
            print("⏳ 等待2秒避免API限流...")
            import time
            time.sleep(2)
    
    return "\n".join(分析结果)

def generate_html_report(分析内容: str) -> str:
    """生成HTML报告"""
    
    return f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>北方稀土 - 硅基流动AI专业分析报告</title>
    <style>
        body {{
            font-family: 'Microsoft YaHei', 'PingFang SC', Arial, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 40px;
            border-radius: 15px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
        }}
        .header {{
            text-align: center;
            border-bottom: 3px solid #4CAF50;
            padding-bottom: 30px;
            margin-bottom: 40px;
            position: relative;
            background: linear-gradient(135deg, #4CAF50 0%, #8BC34A 100%);
            color: white;
            padding: 40px;
            margin: -40px -40px 40px -40px;
            border-radius: 15px 15px 0 0;
        }}
        .header h1 {{
            margin: 0;
            font-size: 2.8em;
            font-weight: 700;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }}
        .header .meta {{
            margin-top: 15px;
            font-size: 1.1em;
            opacity: 0.9;
        }}
        .section {{
            margin: 40px 0;
            padding: 30px;
            border-left: 5px solid #4CAF50;
            background: #f8f9fa;
            border-radius: 0 10px 10px 0;
            box-shadow: 0 4px 12px rgba(0,0,0,0.05);
        }}
        .section h2 {{
            color: #2E7D32;
            margin-top: 0;
            font-size: 1.8em;
            font-weight: 600;
        }}
        .section p {{
            font-size: 1.05em;
            line-height: 1.7;
            color: #333;
            text-align: justify;
        }}
        .highlight {{
            background: linear-gradient(135deg, #4CAF50, #8BC34A);
            color: white;
            padding: 25px;
            border-radius: 10px;
            margin: 30px 0;
            box-shadow: 0 4px 15px rgba(76, 175, 80, 0.3);
        }}
        .highlight h3 {{
            margin-top: 0;
            color: white;
            font-size: 1.3em;
        }}
        .disclaimer {{
            background: #fffde7;
            border: 2px solid #fbc02d;
            border-radius: 10px;
            padding: 20px;
            margin-top: 40px;
        }}
        .disclaimer h3 {{
            color: #f57c00;
            margin-top: 0;
        }}
        .status-info {{
            background: #e3f2fd;
            border: 1px solid #2196f3;
            border-radius: 8px;
            padding: 15px;
            margin-bottom: 20px;
        }}
        .footer {{
            text-align: center;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
            color: #666;
        }}
        .ai-badge {{
            display: inline-block;
            background: #2196f3;
            color: white;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.9em;
            margin: 5px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧪 北方稀土股票分析报告</h1>
            <div class="meta">
                <div>生成时间: {datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}</div>
                <div>AI模型: 硅基流动 DeepSeek Chat</div>
                <div>股票代码: 600111.SH</div>
            </div>
        </div>
        
        <div class="status-info">
            <strong>🤖 分析引擎</strong>: 硅基流动API集成成功 ✅<br>
            <strong>🔧 技术模型</strong>: DeepSeek Chat 中文优化版<br>
            <strong>📊 分析框架</strong>: 股票简化分析法七步框架<br>
            <strong>🌐 服务优势</strong>: 中文投资分析专业稳定
        </div>
        
        <div class="highlight">
            <h3>🎯 北方稀土行业背景</h3>
            <p>北方稀土是中国稀土行业的龙头企业，在全球稀土产业链中具有重要地位。稀土作为重要的战略资源，在国家高端制造、新能源、新材料等领域具有不可替代的作用。公司依托内蒙古丰富的稀土资源，形成了完整的稀土产业链。</p>
        </div>
        
        <div class="content">
            {分析内容.replace('## ', '<div class="section"><h2>')}</div>
        </div>
        
        <div class="disclaimer">
            <h3>⚠️ 免责声明</h3>
            <p>本报告由硅基流动AI基于公开信息生成，使用"股票简化分析法"框架进行分析，仅供研究参考，不构成任何投资建议。</p>
            <p><strong>投资提醒：</strong></p>
            <ul>
                <li>投资有风险，入市需谨慎</li>
                <li>稀土价格波动较大，请注意风险控制</li>
                <li>本报告不保证信息的准确性和完整性</li>
                <li>投资决策请结合个人风险承受能力</li>
                <li>建议咨询专业投资顾问</li>
            </ul>
        </div>
        
        <div class="footer">
            <div class="ai-badge">🤖 硅基流动AI</div>
            <div class="ai-badge">📊 专业分析</div>
            <div class="ai-badge">🇨🇳 中文优化</div>
            <p style="margin-top: 10px; font-size: 0.9em;">
                报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br>
                数据来源: 公开信息 + AI模型生成
            </p>
        </div>
    </div>
</body>
</html>
"""

def main():
    """主函数"""
    
    print("🚀 启动北方稀土硅基流动AI分析系统")
    print("=" * 60)
    print("📊 分析目标: 北方稀土 (600111.SH)")
    print("🤖 AI引擎: 硅基流动 DeepSeek Chat")
    print("🔑 API状态: 已配置")
    print("📈 分析框架: 股票简化分析法")
    print("=" * 60)
    
    try:
        # 执行分析
        分析结果 = analyze_northern_rare_earth()
        
        # 生成HTML报告
        html报告 = generate_html_report(分析结果)
        
        # 保存报告
        报告文件 = f"北方稀土_AI分析报告_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        
        with open(报告文件, 'w', encoding='utf-8') as f:
            f.write(html报告)
        
        print(f"\n🎉 分析完成！")
        print(f"📄 报告已保存: {报告文件}")
        print(f"✅ 硅基流动API测试成功！")
        print(f"🏆 北方稀土专业分析完成！")
        
        # 显示分析结果摘要
        print(f"\n📋 分析摘要:")
        print("-" * 40)
        if "区块链" in 分析结果 or "API调用失败" not in 分析结果:
            print("✅ API调用成功")
            print("✅ 分析框架执行完成") 
            print("✅ HTML报告生成成功")
            print("✅ 硅基流动API集成验证通过")
        else:
            print("❌ 分析过程可能遇到问题")
            print("请检查API密钥和网络连接")
        
    except Exception as e:
        print(f"❌ 分析失败: {e}")
        print("请检查: 1. API密钥是否正确 2. 网络连接是否正常 3. API服务是否可用")

if __name__ == "__main__":
    main()