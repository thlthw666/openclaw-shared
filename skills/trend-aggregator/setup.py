#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TrendRadar 技能安装和配置脚本
完全复刻TrendRadar的Docker式部署体验

作者: OpenClaw AI
版本: 1.0.0
"""

import os
import sys
import yaml
import json
import subprocess
from pathlib import Path
from datetime import datetime

def print_banner():
    """打印安装横幅"""
    banner = """
🔥 TrendRadar-Style 热点智能聚合器
📁 完全复刻TrendRadar核心功能的OpenClaw技能

🎯 功能特性:
- 多平台热点聚合 (35个平台)
- 智能推送系统 (3种模式)
- 个性化筛选 (智能语法支持)
- AI分析工具 (13种分析能力)
- 多渠道推送 (飞书/钉钉/Telegram/邮件)

🚀 开始安装...
"""
    print(banner)

def check_dependencies():
    """检查依赖"""
    print("📋 检查系统依赖...")
    
    required_packages = [
        'aiohttp',
        'pyyaml', 
        'beautifulsoup4',
        'jieba',
        'asyncio',
        'sqlite3'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'sqlite3':
                import sqlite3
            elif package == 'asyncio':
                import asyncio
            else:
                __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ 缺少依赖: {', '.join(missing_packages)}")
        print("📥 正在安装依赖...")
        
        try:
            subprocess.check_call([
                sys.executable, "-m", "pip", "install"
            ] + missing_packages)
            print("✅ 依赖安装完成")
        except subprocess.CalledProcessError as e:
            print(f"❌ 依赖安装失败: {e}")
            return False
    
    print("✅ 所有依赖检查通过")
    return True

def create_directories():
    """创建必要目录"""
    print("📁 创建目录结构...")
    
    directories = [
        "data",
        "reports", 
        "logs",
        "config",
        "temp"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"  ✅ {directory}")

def create_default_configs():
    """创建默认配置文件"""
    print("⚙️  创建默认配置...")
    
    # 创建环境配置文件
    env_config = {
        "FEISHU_WEBHOOK_URL": "",
        "DINGTALK_WEBHOOK_URL": "", 
        "WEWORK_WEBHOOK_URL": "",
        "TELEGRAM_BOT_TOKEN": "",
        "TELEGRAM_CHAT_ID": "",
        "EMAIL_FROM": "",
        "EMAIL_PASSWORD": "",
        "EMAIL_TO": ""
    }
    
    env_file = Path(".env")
    with open(env_file, 'w', encoding='utf-8') as f:
        for key, value in env_config.items():
            f.write(f"{key}={value}\n")
    
    print("  ✅ .env (环境变量配置)")
    
    # 创建启动脚本
    startup_script = """#!/bin/bash
# TrendRadar 启动脚本

# 设置环境变量
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# 启动监控
python cli/trend_aggregator_cli.py start --mode current
"""
    
    script_file = Path("start.sh")
    with open(script_file, 'w', encoding='utf-8') as f:
        f.write(startup_script)
    
    # 设置执行权限
    os.chmod(script_file, 0o755)
    
    print("  ✅ start.sh (启动脚本)")

def download_external_configs():
    """下载外部配置文件"""
    print("📥 下载配置文件...")
    
    base_url = "https://raw.githubusercontent.com/sansan0/TrendRadar/master/config/"
    configs = [
        "config.yaml",
        "frequency_words.txt"
    ]
    
    for config_file in configs:
        target_path = Path("config") / config_file
        
        try:
            print(f"  📥 下载 {config_file}...")
            # 使用curl下载
            result = subprocess.run([
                "curl", "-s", "-o", str(target_path), 
                f"{base_url}{config_file}"
            ], capture_output=True, text=True)
            
            if result.returncode == 0 and target_path.exists():
                print(f"    ✅ {config_file}")
            else:
                print(f"    ⚠️  {config_file} 下载失败，将使用默认配置")
                _create_fallback_config(config_file, target_path)
                
        except Exception as e:
            print(f"    ⚠️  {config_file} 下载异常: {e}")
            _create_fallback_config(config_file, target_path)

def _create_fallback_config(config_file, target_path):
    """创建后备配置文件"""
    if config_file == "config.yaml":
        fallback_config = {
            "monitoring": {
                "enabled_platforms": ["weibo", "zhihu", "baidu_hot"],
                "check_interval": 300
            },
            "notification": {
                "default_channels": ["feishu"],
                "push_interval": 1800
            }
        }
        with open(target_path, 'w', encoding='utf-8') as f:
            yaml.dump(fallback_config, f, allow_unicode=True)
            
    elif config_file == "frequency_words.txt":
        fallback_words = """
的
了
是
在
和
的
人
有
我
他
这
个
们
中
来
上
大
为
以
个
我
不
他
这
是
的
        """
        with open(target_path, 'w', encoding='utf-8') as f:
            f.write(fallback_words.strip())

def install_cli():
    """安装CLI工具"""
    print("🔧 安装CLI工具...")
    
    # 创建CLI符号链接
    cli_path = Path("cli/trend_aggregator_cli.py")
    bin_dir = Path.home() / ".local" / "bin"
    bin_dir.mkdir(parents=True, exist_ok=True)
    
    if cli_path.exists():
        symlink_path = bin_dir / "trend-aggregator"
        
        try:
            if symlink_path.exists():
                symlink_path.unlink()
            
            symlink_path.symlink_to(cli_path.resolve())
            print("  ✅ CLI工具已安装")
            print(f"  📍 路径: {symlink_path}")
            print("  💡 请确保 ~/.local/bin 在 PATH 中")
            
        except Exception as e:
            print(f"  ⚠️  CLI工具安装失败: {e}")
            print("  💡 可以使用: python cli/trend_aggregator_cli.py")
    else:
        print("  ❌ CLI文件不存在")

def create_database():
    """初始化数据库"""
    print("🗄️  初始化数据库...")
    
    try:
        from core.aggregator import TrendAggregator
        
        # 创建聚合器实例来初始化数据库
        aggregator = TrendAggregator()
        print("  ✅ 数据库初始化完成")
        
    except Exception as e:
        print(f"  ❌ 数据库初始化失败: {e}")

def run_self_test():
    """运行自检"""
    print("🧪 运行自检测试...")
    
    tests_passed = 0
    tests_total = 0
    
    # 测试1: 配置文件检查
    tests_total += 1
    config_files = [
        "config/platforms.yaml",
        "config/filters.yaml", 
        "config/push_settings.yaml"
    ]
    
    if all(Path(f).exists() for f in config_files):
        print("  ✅ 配置文件检查通过")
        tests_passed += 1
    else:
        print("  ❌ 配置文件检查失败")
    
    # 测试2: 数据库连接
    tests_total += 1
    try:
        import sqlite3
        conn = sqlite3.connect("data/trend_data.db")
        conn.close()
        print("  ✅ 数据库连接检查通过")
        tests_passed += 1
    except Exception:
        print("  ❌ 数据库连接检查失败")
    
    # 测试3: 核心模块导入
    tests_total += 1
    try:
        from core.aggregator import TrendAggregator
        from core.analyzer import TrendAnalyzer  
        from core.pusher import SmartPushSystem
        print("  ✅ 核心模块导入检查通过")
        tests_passed += 1
    except Exception as e:
        print(f"  ❌ 核心模块导入检查失败: {e}")
    
    print(f"\n📊 自检结果: {tests_passed}/{tests_total} 通过")
    
    if tests_passed == tests_total:
        print("🎉 所有测试通过，安装成功!")
        return True
    else:
        print("⚠️  部分测试失败，请检查配置")
        return False

def print_next_steps():
    """打印下一步操作说明"""
    next_steps = """
🎉 TrendRadar 技能安装完成!

📋 下一步操作:

1️⃣  配置推送渠道:
   编辑 .env 文件，设置推送webhook:
   FEISHU_WEBHOOK_URL=你的飛書webhook地址

2️⃣  启动技能:
   方式1: python cli/trend_aggregator_cli.py start --mode current
   方式2: ./start.sh
   方式3: trend-aggregator start --mode current (如果CLI已安装)

3️⃣  配置关键词过滤:
   python cli/trend_aggregator_cli.py config --filters "+AI,!娱乐,科技"

4️⃣  查询热点:
   python cli/trend_aggregator_cli.py query "昨天知乎的热点"

5️⃣  生成报告:
   python cli/trend_aggregator_cli.py report --format html

📖 更多命令:
   python cli/trend_aggregator_cli.py --help

🔗 技能文档:
   skills/trend-aggregator/SKILL.md

🌟 基于TrendRadar开源项目为OpenClaw生态深度定制
"""
    print(next_steps)

def main():
    """主安装流程"""
    print_banner()
    
    # 检查当前目录
    if not Path("SKILL.md").exists():
        print("❌ 请在技能根目录运行此安装脚本")
        sys.exit(1)
    
    # 执行安装步骤
    steps = [
        ("检查依赖", check_dependencies),
        ("创建目录", create_directories),
        ("创建配置", create_default_configs),
        ("下载配置", download_external_configs),
        ("安装CLI", install_cli),
        ("初始化数据库", create_database),
        ("自检测试", run_self_test)
    ]
    
    for step_name, step_func in steps:
        print(f"\n{step_name}...")
        
        if step_name in ["检查依赖", "自检测试"]:
            result = step_func()
            if result is False:
                print(f"❌ {step_name}失败，安装中止")
                sys.exit(1)
        else:
            try:
                step_func()
            except Exception as e:
                print(f"❌ {step_name}失败: {e}")
                sys.exit(1)
    
    # 打印完成信息
    print_next_steps()

if __name__ == "__main__":
    main()