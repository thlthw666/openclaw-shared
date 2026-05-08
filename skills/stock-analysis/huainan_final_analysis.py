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
                "content": "请分析淮南矿业(600991.SH)的今日走势和投资价值，包括：1. 今日技术面走势和成交量分析 2. 基本面评估 3. 投资亮点和主要风险 4. 明确的投资建议。请控制在300字以内，给出简洁明确的分析结论。"
            }
        ],
        "temperature": 0.7,
        "stream": False
    }
    
    print("🔍 淮南矿业(600991.SH) - DeepSeek-V3.1-Terminus专业分析")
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
            
            # 生成简单报告
            time_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            report_file = f"淮南矿业_DeepSeek分析_{time_str.replace(':', '-').replace(' ', '_')}.md"
            
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(f"# 🏭 淮南矿业(600991.SH) - DeepSeek-V3.1-Terminus分析报告\n\n")
                f.write(f"**分析时间**: {time_str}\n")
                f.write(f"**股票代码**: 600991.SH\n")
                f.write(f"**AI模型**: {MODEL_NAME}\n")
                f.write(f"**分析结果**:\n\n{analysis}\n")
                f.write("---\n\n# ⚠️ 免责声明\n")
                f.write("本报告由DeepSeek-V3.1-Terminus AI基于公开信息生成，仅供研究参考，不构成投资建议。投资有风险，入市需谨慎。")
            
            print(f"\n📄 分析报告已保存: {report_file}")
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
        print("💡 建议: 查看生成的报告文件获取详细分析结果")
        print("🚀 功能: 可为任意股票提供专业AI分析服务")