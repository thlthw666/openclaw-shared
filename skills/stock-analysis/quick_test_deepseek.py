#!/usr/bin/env python3
"""
快速测试 deepseek-ai/DeepSeek-V3.1-Terminus 模型
"""

import json
import urllib.request
from datetime import datetime

# API配置
SILICONFLOW_API_KEY = "sk-cwqcrawaupqvofndlibpeyhhrwrxijbkqjqxknnivofwelsv"
API_URL = "https://api.siliconflow.cn/v1/chat/completions"
MODEL_NAME = "deepseek-ai/DeepSeek-V3.1-Terminus"

def quick_test():
    """快速测试新模型"""
    
    print("🧪 快速测试 deepseek-ai/DeepSeek-V3.1-Terminus")
    print("=" * 50)
    
    headers = {
        "Authorization": f"Bearer {SILICONFLOW_API_KEY}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": "你是专业的股票分析师。"
            },
            {
                "role": "user",
                "content": "请用100字分析北方稀土(600111.SH)的投资价值。"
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
            analysis_text = result["choices"][0]["message"]["content"]
            
            print("✅ 新模型测试成功!")
            print(f"🤖 分析结果: {analysis_text[:100]}...")
            
            # 保存快速测试报告
            html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>DeepSeek-V3.1-Terminus 快速测试</title>
    <style>
        body {{ font-family: 'Microsoft YaHei', sans-serif; margin: 40px; background: linear-gradient(135deg, #4CAF50, #8BC34A); }}
        .container {{ max-width: 800px; margin: 0 auto; background: white; padding: 40px; border-radius: 15px; box-shadow: 0 20px 40px rgba(0,0,0,0.2); }}
        .header {{ text-align: center; background: linear-gradient(135deg, #2E7D32, #4CAF50); color: white; padding: 30px; margin: -40px -40px 30px -40px; border-radius: 15px 15px 0 0; }}
        .success {{ background: #e8f5e8; padding: 20px; border-radius: 10px; margin: 20px 0; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 DeepSeek-V3.1-Terminus 测试</h1>
            <p>硅基流动API - 北方稀土快速分析</p>
        </div>
        <div class="success">
            <h3>✅ 测试状态: 成功</h3>
            <p><strong>模型:</strong> {MODEL_NAME}</p>
            <p><strong>分析时间:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        <div class="analysis">
            <h3>📊 北方稀土投资分析</h3>
            <p>{analysis_text}</p>
        </div>
    </div>
</body>
</html>"""
            
            with open("DeepSeek-V3.1-快速测试.html", 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            print(f"📄 测试报告已保存: DeepSeek-V3.1-快速测试.html")
            return True
            
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        return False

def update_skill_files():
    """更新技能文件中的模型配置"""
    
    print(f"\n🔧 更新技能文件中的模型配置...")
    
    # 更新主分析程序的默认模型
    try:
        with open("stock_analyzer_siliconflow.py", 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 确保模型已更新
        if MODEL_NAME in content:
            print(f"✅ stock_analyzer_siliconflow.py 中的模型已设置为: {MODEL_NAME}")
        else:
            print(f"⚠️ 需要手动更新 stock_analyzer_siliconflow.py 中的模型")
            
    except Exception as e:
        print(f"❌ 更新文件失败: {e}")

if __name__ == "__main__":
    print("🚀 DeepSeek-V3.1-Terminus 模型集成")
    print("=" * 60)
    
    if quick_test():
        update_skill_files()
        print(f"\n🎉 DeepSeek-V3.1-Terminus 模型集成成功!")
        print(f"💡 现在可以使用该模型进行股票分析")
        print(f"⚡ 模型特点: DeepSeek最新版本，性能更强")
    else:
        print(f"\n❌ 模型集成失败，请检查:")
        print(f"1. 模型名称是否正确")
        print(f"2. API密钥是否有权限")
        print(f"3. 网络连接状态")