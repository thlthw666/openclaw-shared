#!/usr/bin/env python3
"""
硅基流动API密钥测试
"""

import json
import urllib.request
import urllib.parse

def test_api_key():
    """测试API密钥有效性"""
    
    api_key = "sk-cwqcrawaupqvofndlibpeyhhrwrxijbkqjqxknnivofwelsv"
    url = "https://api.siliconflow.cn/v1/chat/completions"
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    # 简单测试请求
    data = {
        "model": "deepseek-chat",
        "messages": [
            {
                "role": "user",
                "content": "你好，请简单介绍一下你自己。"
            }
        ],
        "temperature": 0.7,
        "stream": False
    }
    
    print("🔑 硅基流动API密钥测试")
    print("=" * 40)
    print(f"API密钥: {api_key[:10]}...{api_key[-10:]}")
    print(f"模型: deepseek-chat")
    print(f"端点: {url}")
    
    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(data).encode('utf-8'),
            headers=headers,
            method='POST'
        )
        
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode('utf-8'))
            response_text = result["choices"][0]["message"]["content"]
            
            print("✅ API调用成功!")
            print(f"📱 AI回复: {response_text}")
            return True
            
    except urllib.error.HTTPError as e:
        if e.code == 400:
            print("❌ HTTP 400 Bad Request - 可能原因:")
            print("   1. API密钥格式错误")
            print("   2. 请求参数格式错误")
            print("   3. 模型名称不正确")
            print(f"   4. 错误详情: {e.read().decode()}")
        else:
            print(f"❌ HTTP错误 {e.code}: {e.reason}")
        return False
        
    except Exception as e:
        print(f"❌ 其他错误: {e}")
        return False

def test_alternative_models():
    """测试其他可用模型"""
    
    api_key = "sk-cwqcrawaupqvofndlibpeyhhrwrxijbkqjqxknnivofwelsv"
    url = "https://api.siliconflow.cn/v1/chat/completions"
    
    # 可能的模型列表
    models = [
        "deepseek-chat",
        "deepseek-coder", 
        "Qwen/Qwen2.5-7B-Instruct",
        "meta-llama/Meta-Llama-3.1-8B-Instruct",
        "01-ai/Yi-1.5-9B-Chat-16K"
    ]
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    print("\n🧪 测试可用模型:")
    print("=" * 40)
    
    for model in models:
        data = {
            "model": model,
            "messages": [{"role": "user", "content": "测试"}],
            "temperature": 0.7,
            "stream": False
        }
        
        try:
            req = urllib.request.Request(
                url,
                data=json.dumps(data).encode('utf-8'),
                headers=headers,
                method='POST'
            )
            
            with urllib.request.urlopen(req, timeout=10) as response:
                result = json.loads(response.read().decode('utf-8'))
                print(f"✅ {model} - 可用")
                
        except Exception as e:
            print(f"❌ {model} - 不可用: {str(e)[:50]}")

if __name__ == "__main__":
    success = test_api_key()
    test_alternative_models()
    
    if success:
        print("\n🎉 硅基流动API测试成功!")
        print("💡 提示: API密钥有效，可以正常使用")
    else:
        print("\n⚠️ 硅基流动API测试失败")
        print("💡 建议: 检查API密钥是否正确，或联系硅基流动客服")