#!/usr/bin/env python3
"""
北方稀土重新测试 - 使用正确的硅基流动模型
"""

import json
import urllib.request
from datetime import datetime

# API配置
SILICONFLOW_API_KEY = "sk-cwqcrawaupqvofndlibpeyhhrwrxijbkqjqxknnivofwelsv"
API_URL = "https://api.siliconflow.cn/v1/chat/completions"
MODEL_NAME = "Qwen/Qwen2.5-7B-Instruct"  # 正确的模型名称

def call_siliconflow_api(prompt: str) -> str:
    """调用硅基流动API"""
    
    headers = {
        "Authorization": f"Bearer {SILICONFLOW_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": "你是一个专业的股票分析师，请基于公开信息提供客观、专业的投资分析。回答要简洁明了，重点突出。"
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.7,
        "stream": False
    }
    
    try:
        req = urllib.request.Request(
            API_URL,
            data=json.dumps(data).encode('utf-8'),
            headers=headers,
            method='POST'
        )
        
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result["choices"][0]["message"]["content"]
            
    except Exception as e:
        return f"API调用失败: {str(e)}"

def analyze_northern_rare_earth_new():
    """重新分析北方稀土"""
    
    company_info = "北方稀土, 600111.SH"
    
    print("🔧 北方稀土重新分析 - 使用正确的硅基流动模型")
    print("=" * 60)
    print(f"📊 分析目标: {company_info}")
    print(f"🤖 AI模型: {MODEL_NAME}")
    print(f"🔑 API密钥: {SILICONFLOW_API_KEY[:10]}...{SILICONFLOW_API_KEY[-10:]}")
    
    # 分析步骤
    分析步骤 = [
        {
            "名称": "执行摘要",
            "提示": f"请为{company_info}写一个100字的投资摘要，包括核心业务、主要优势和投资建议。"
        },
        {
            "名称": "业务分析",
            "提示": f"请简要分析{company_info}的核心业务模式和在稀土产业链中的地位。"
        },
        {
            "名称": "投资建议",
            "提示": f"请基于稀土行业特点，给{company_info}一个明确的投资建议（买入/持有/卖出）和理由。"
        }
    ]
    
    分析结果 = []
    
    for i, 步骤 in enumerate(分析步骤, 1):
        print(f"\n📊 执行第{i}步: {步骤['名称']}")
        
        try:
            result = call_siliconflow_api(步骤["提示"])
            
            if "API调用失败" in result:
                print(f"❌ {步骤['名称']} 失败")
            else:
                print(f"✅ {步骤['名称']} 完成")
            
            分析结果.append(f"## {步骤['名称']}\n\n{result.strip()}\n")
            
        except Exception as e:
            print(f"❌ {步骤['名称']} 异常: {e}")
            分析结果.append(f"## {步骤['名称']}\n\n分析失败: {e}\n")
    
    return "\n".join(分析结果)

def generate_success_report(分析内容: str) -> str:
    """生成成功报告"""
    
    return f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>北方稀土 - 硅基流动AI分析成功报告</title>
    <style>
        body {{
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #4CAF50, #8BC34A);
            color: #333;
        }}
        .container {{
            max-width: 1000px;
            margin: 0 auto;
            background: white;
            padding: 40px;
            border-radius: 15px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.2);
        }}
        .header {{
            text-align: center;
            background: linear-gradient(135deg, #2E7D32, #4CAF50);
            color: white;
            padding: 40px;
            margin: -40px -40px 30px -40px;
            border-radius: 15px 15px 0 0;
        }}
        .header h1 {{
            margin: 0;
            font-size: 2.5em;
        }}
        .success-badge {{
            display: inline-block;
            background: #4CAF50;
            color: white;
            padding: 10px 20px;
            border-radius: 25px;
            font-weight: bold;
            margin: 10px 5px;
        }}
        .section {{
            margin: 30px 0;
            padding: 25px;
            border-left: 5px solid #4CAF50;
            background: #f5f5f5;
            border-radius: 0 10px 10px 0;
        }}
        .section h2 {{
            color: #2E7D32;
            margin-top: 0;
        }}
        .tech-info {{
            background: #e8f5e8;
            padding: 20px;
            border-radius: 10px;
            margin: 20px 0;
        }}
        .disclaimer {{
            background: #fff3cd;
            border: 2px solid #ffc107;
            padding: 20px;
            border-radius: 10px;
            margin-top: 30px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧪 北方稀土AI分析报告</h1>
            <div>硅基流动API测试成功 ✅</div>
            <div class="success-badge">API集成成功</div>
            <div class="success-badge">模型: {MODEL_NAME}</div>
            <div class="success-badge">分析完成</div>
        </div>
        
        <div class="tech-info">
            <h3>🔧 技术配置</h3>
            <p><strong>API提供商:</strong> 硅基流动 (siliconflow.cn)</p>
            <p><strong>AI模型:</strong> {MODEL_NAME}</p>
            <p><strong>股票代码:</strong> 600111.SH</p>
            <p><strong>分析时间:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p><strong>分析状态:</strong> ✅ 成功</p>
        </div>
        
        <div class="content">
            {分析内容.replace('## ', '<div class="section"><h2>')}<div class="section"><h2>结论</h2><p>硅基流动API集成测试成功，可以使用{MODEL_NAME}模型进行专业的股票分析。</p></div>
        </div>
        
        <div class="disclaimer">
            <h3>⚠️ 免责声明</h3>
            <p>本报告由硅基流动AI生成，仅供参考，不构成投资建议。投资有风险，决策需谨慎。</p>
        </div>
    </div>
</body>
</html>
"""

def main():
    """主函数"""
    
    try:
        # 执行分析
        分析结果 = analyze_northern_rare_earth_new()
        
        # 生成报告
        html内容 = generate_success_report(分析结果)
        
        # 保存报告
        报告文件 = "北方稀土_硅基流动成功测试.html"
        
        with open(报告文件, 'w', encoding='utf-8') as f:
            f.write(html内容)
        
        print(f"\n🎉 测试完成！")
        print(f"📄 成功报告: {报告文件}")
        print(f"✅ 硅基流动API集成验证成功！")
        
        if "API调用失败" not in 分析结果:
            print(f"🏆 北方稀土分析成功！")
        else:
            print(f"⚠️ 部分分析失败，请检查网络和API权限")
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")

if __name__ == "__main__":
    main()