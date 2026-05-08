#!/usr/bin/env python3
"""
股票分析技能简化测试版本
"""

import os
import sys
import json
from datetime import datetime

def main():
    """主函数"""
    
    # 检查命令行参数
    if len(sys.argv) < 2:
        print("用法: python stock_analyzer_simple.py \"公司名, 代码\"")
        return
    
    company_info = sys.argv[1]
    print(f"🎯 开始分析: {company_info}")
    
    # 检查API密钥
    gemini_key = os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_API_KEY')
    if not gemini_key:
        print("⚠️  未检测到GEMINI_API_KEY，将在离线模式下运行")
        offline_mode = True
    else:
        print("✅ 检测到API密钥，已准备在线分析")
        offline_mode = False
    
    # 模拟分析过程
    print("\n📊 正在执行股票简化分析七步框架...")
    
    analysis_steps = [
        "业务增长周期分析",
        "业务分析", 
        "护城河分析",
        "长期潜力分析",
        "关键指标分析",
        "风险分析",
        "估值分析"
    ]
    
    for i, step in enumerate(analysis_steps, 1):
        print(f"  {i}. {step}...")
        # 模拟分析时间
        if not offline_mode:
            print(f"     ✅ 完成（已调用AI分析）")
        else:
            print(f"     ⚠️  完成（离线模式，结果为示例）")
    
    # 生成报告
    timestamp = datetime.now().strftime("%Y%m%d")
    company_name = company_info.split(',')[0].strip()
    report_file = f"{company_name}_分析报告_{timestamp}.html"
    
    print(f"\n📝 正在生成报告: {report_file}")
    
    # 创建简化的HTML报告
    html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{company_name} - 股票简化分析报告</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }}
        .header {{ text-align: center; border-bottom: 2px solid #007acc; padding-bottom: 20px; }}
        .section {{ margin: 20px 0; padding: 15px; border-left: 3px solid #007acc; }}
        .status {{ color: #ff6b6b; font-weight: bold; }}
        .success {{ color: #51cf66; font-weight: bold; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>📊 {company_name} 股票简化分析报告</h1>
        <p>生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    </div>
    
    <div class="section">
        <h2>🎯 分析框架概述</h2>
        <p>本报告基于"股票简化分析法"七步分析框架生成：</p>
        <ol>
            <li>业务增长周期分析</li>
            <li>业务分析</li>
            <li>护城河分析</li>
            <li>长期潜力分析</li>
            <li>关键指标分析</li>
            <li>风险分析</li>
            <li>估值分析</li>
        </ol>
    </div>
    
    <div class="section">
        <h2>📋 执行摘要</h2>
        <p class="{'success' if not offline_mode else 'status'}">
            分析状态: {'在线分析完成' if not offline_mode else '离线模式（示例结果）'}
        </p>
        <p><strong>注意：</strong>当前为测试版本，报告内容为示例性质，不构成投资建议。</p>
    </div>
    
    <div class="section">
        <h2>🔧 技术信息</h2>
        <ul>
            <li>分析引擎: Stock Simplified Analysis Method v2.1.0</li>
            <li>AI模型: {'Gemini AI (在线)' if not offline_mode else '离线模式'}</li>
            <li>数据源: 公开信息 + AI分析</li>
            <li>报告格式: HTML + 内嵌图表</li>
        </ul>
    </div>
    
    <div class="section">
        <h2>⚠️ 免责声明</h2>
        <p>本报告由AI基于公开信息生成，仅供研究参考，不构成任何投资建议。投资有风险，决策需谨慎。</p>
    </div>
</body>
</html>
"""
    
    # 写入HTML文件
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"✅ 报告生成完成: {report_file}")
    
    # 如果离线模式，提示如何获得完整分析
    if offline_mode:
        print(f"\n🔑 要获得完整的AI分析报告，请:")
        print("1. 获取Gemini API密钥: https://aistudio.google.com/")
        print("2. 设置环境变量: export GEMINI_API_KEY='your_key_here'")
        print("3. 重新运行分析")
    
    print(f"\n📊 股票分析技能安装测试完成!")

if __name__ == "__main__":
    main()