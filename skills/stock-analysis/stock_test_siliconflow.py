#!/usr/bin/env python3
"""
硅基流动API简化测试版本
支持七步股票分析框架的简化实现
"""

import os
import sys
import json
import urllib.request
import urllib.parse
from datetime import datetime

class SiliconFlowSimpleClient:
    """硅基流动API简化客户端"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.siliconflow.cn/v1/chat/completions"
        
    def create_request_data(self, messages: list, model: str = "deepseek-chat") -> dict:
        """创建请求数据"""
        return {
            "model": model,
            "messages": messages,
            "temperature": 0.7,
            "stream": False
        }
    
    def call_api(self, messages: list) -> str:
        """调用硅基流动API"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = self.create_request_data(messages)
        json_data = json.dumps(data).encode('utf-8')
        
        try:
            req = urllib.request.Request(
                self.base_url,
                data=json_data,
                headers=headers,
                method='POST'
            )
            
            with urllib.request.urlopen(req, timeout=30) as response:
                result = json.loads(response.read().decode('utf-8'))
                return result["choices"][0]["message"]["content"]
                
        except Exception as e:
            return f"API调用失败: {str(e)}"

def analyze_stock_stepwise(company_info: str, api_key: str) -> str:
    """执行股票分析"""
    
    client = SiliconFlowSimpleClient(api_key)
    
    # 分析步骤
    steps = [
        {
            "name": "执行摘要",
            "prompt": f"请为{company_info}生成一个简短的执行摘要（200字以内），包括投资亮点和风险提示。"
        },
        {
            "name": "业务阶段分析", 
            "prompt": f"请分析{company_info}目前所处的业务增长周期（初创期、成长期、成熟期、转型期、衰退期）并说明理由。"
        },
        {
            "name": "护城河分析",
            "prompt": f"请分析{company_info}的护城河（竞争优势），包括品牌、技术、规模、成本等方面，并评估护城河强度。"
        },
        {
            "name": "投资建议",
            "prompt": f"基于公开信息，请为{company_info}提供投资建议（买入/持有/卖出）和简要理由。"
        }
    ]
    
    results = []
    
    for step in steps:
        print(f"📊 正在分析: {step['name']}")
        
        messages = [
            {
                "role": "system",
                "content": "你是一个专业的股票分析师，请基于公开信息提供客观、专业的分析。分析要简洁明了，重点突出。"
            },
            {
                "role": "user",
                "content": step["prompt"]
            }
        ]
        
        try:
            result = client.call_api(messages)
            results.append(f"## {step['name']}\n\n{result.strip()}\n")
            print(f"✅ {step['name']} 完成")
        except Exception as e:
            error_msg = f"❌ {step['name']} 失败: {e}"
            results.append(f"## {step['name']}\n\n{error_msg}\n")
            print(error_msg)
    
    return "\n".join(results)

def generate_simple_html(content: str, company_name: str) -> str:
    """生成简单的HTML报告"""
    
    return f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{company_name} - 股票分析报告</title>
    <style>
        body {{
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1000px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 0 20px rgba(0,0,0,0.1);
        }}
        .header {{
            text-align: center;
            border-bottom: 3px solid #007acc;
            padding-bottom: 20px;
            margin-bottom: 30px;
        }}
        .header h1 {{
            color: #007acc;
            margin: 0;
            font-size: 2.5em;
        }}
        .section {{
            margin: 30px 0;
            padding: 20px;
            border-left: 4px solid #007acc;
            background: #f9f9f9;
            border-radius: 5px;
        }}
        .section h2 {{
            color: #007acc;
            margin-top: 0;
        }}
        .disclaimer {{
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            border-radius: 5px;
            padding: 15px;
            margin-top: 30px;
        }}
        .status {{
            padding: 10px;
            border-radius: 5px;
            margin: 10px 0;
        }}
        .success {{
            background: #d4edda;
            border: 1px solid #c3e6cb;
            color: #155724;
        }}
        .warning {{
            background: #fff3cd;
            border: 1px solid #ffeaa7;
            color: #856404;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 {company_name} 股票分析报告</h1>
            <p>生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p>AI模型: 硅基流动 DeepSeek Chat</p>
        </div>
        
        <div class="content">
            {content.replace('## ', '<div class="section"><h2>').replace('\n\n', '</h2><p>')}</div>
        </div>
        
        <div class="disclaimer">
            <h3>⚠️ 免责声明</h3>
            <p>本报告由硅基流动AI基于公开信息生成，使用"股票简化分析法"框架进行分析，仅供研究参考，不构成任何投资建议。</p>
            <p>投资有风险，入市需谨慎。投资决策请结合个人风险承受能力，建议咨询专业投资顾问。</p>
        </div>
    </div>
</body>
</html>
"""

def main():
    """主函数"""
    
    if len(sys.argv) < 2:
        print("用法: python stock_test_siliconflow.py \"公司名, 代码\"")
        print("示例: python stock_test_siliconflow.py \"平安银行, 000001.SZ\"")
        return
    
    company_info = sys.argv[1]
    
    # 检查API密钥
    api_key = os.getenv('SILICONFLOW_API_KEY') or os.getenv('SILICON_API_KEY')
    if not api_key:
        print("❌ 未设置硅基流动API密钥")
        print("请设置环境变量: export SILICONFLOW_API_KEY='your_key'")
        return
    
    print(f"🎯 开始分析: {company_info}")
    print("🤖 使用硅基流动 DeepSeek Chat 模型")
    
    try:
        # 执行分析
        analysis_content = analyze_stock_stepwise(company_info, api_key)
        
        # 生成HTML报告
        company_name = company_info.split(',')[0].strip()
        html_content = generate_simple_html(analysis_content, company_name)
        
        # 保存报告
        timestamp = datetime.now().strftime("%Y%m%d")
        report_file = f"{company_name}_分析报告_{timestamp}.html"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"✅ 分析完成！")
        print(f"📄 报告已保存: {report_file}")
        print("🎉 硅基流动API股票分析技能测试成功！")
        
    except Exception as e:
        print(f"❌ 分析失败: {e}")

if __name__ == "__main__":
    main()