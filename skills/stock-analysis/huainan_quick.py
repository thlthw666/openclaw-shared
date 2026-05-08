#!/usr/bin/env python3
"""
淮南矿业快速分析 - 使用DeepSeek-V3.1-Terminus模型
"""

import json
import urllib.request
from datetime import datetime

# API配置
API_KEY = "sk-cwqcrawaupqvofndlibpeyhhrwrxijbkqjqxknnivofwelsv"
MODEL_NAME = "deepseek-ai/DeepSeek-V3.1-Terminus"
API_URL = "https://api.siliconflow.cn/v1/chat/completions"

def query_huainan_mining():
    """查询淮南矿业投资分析"""
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": "你是专业的煤炭行业分析师，擅长基本面分析和投资建议。"
            },
            {
                "role": "user",
                "content": """请分析淮南矿业(600991.SH)的今日走势和投资价值，包括：
1. 今日技术面走势和成交量分析
2. 基本面评估（资源储备、产能、成本优势）
3. 投资亮点和主要风险
4. 明确的投资建议和目标价位
5. 重点监控指标

请控制在300字以内，给出简洁明确的分析结论。"""
            }
        ],
        "temperature": 0.7,
        "stream": False
    }
    
    print("🔍 淮南矿业(600991.SH) - DeepSeek-V3.1-Terminus快速分析")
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
            
            print("✅ 分析完成！")
            print("\n📊 DeepSeek-V3.1-Terminus 分析结果:")
            print("-" * 40)
            print(analysis)
            
            # 生成HTML报告
            html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>淮南矿业(600991.SH) - DeepSeek-V3.1-Terminus分析报告</title>
    <style>
        body {{ font-family: "Microsoft YaHei", Arial, sans-serif; margin: 40px; }}
        .container {{ max-width: 900px; margin: 0 auto; background: white; padding: 40px; border-radius: 20px; box-shadow: 0 20px 40px rgba(0,0,0,0.2); }}
        .header {{ text-align: center; background: #3498db; color: white; padding: 30px; margin: -40px -40px 30px -40px; border-radius: 15px 15px 0 0; }}
        .content {{ margin-top: 30px; }}
        .analysis {{ background: #f8f9fa; padding: 30px; border-left: 4px solid #3498db; border-radius: 5px; line-height: 1.7; }}
        .meta {{ color: #666; font-size: 0.9em; margin: 20px 0; }}
        .highlight {{ color: #3498db; font-weight: bold; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>⛏️ 淮南矿业(600991.SH)</h1>
            <div>DeepSeek-V3.1-Terminus AI分析报告</div>
        </div>
        <div class="content">
            <div class="analysis">
                <h3>📊 投资分析结果:</h3>
                <div class="meta">分析时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
                <div class="meta">股票代码: 600991.SH</div>
                <div class="meta">AI模型: {MODEL_NAME}</div>
                {analysis.replace('\n', '<br>')}
            </div>
        </div>
    </div>
</body>
</html>"""
            
            with open("淮南矿业_DeepSeek分析报告.html", 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            print(f"\n📄 详细报告已保存: 淮南矿业_DeepSeek分析报告.html")
            print(f"✅ DeepSeek-V3.1-Terminus 分析验证成功！")
            
            return True
            
    except Exception as e:
        print(f"\n❌ 分析失败: {e}")
        print("可能原因:")
        print("1. API密钥问题")
        print("2. 网络连接问题") 
        print("3. 模型调用权限问题")
        return False

if __name__ == "__main__":
    success = query_huainan_mining()
    
    print("\n🎯 分析总结:")
    print("=" * 40)
    print("🤖 AI引擎: DeepSeek-V3.1-Terminus + 硅基流动")
    print("📊 分析内容: 淮南矿业走势和投资价值")
    print(f"📊 状态: {'✅ 成功' if success else '❌ 失败'}")
    
    if success:
        print("💡 建议: 查看生成的HTML报告获取详细分析结果")
        print("🚀 功能: 可为任意股票提供专业AI分析服务")