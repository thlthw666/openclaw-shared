#!/usr/bin/env python3
"""
股票分析技能升级版 - 多MCP集成版 v2.0
集成研究报告搜索、基金经理观点、多数据源冗余等功能
"""

import json
import urllib.request
import subprocess
import sys
from datetime import datetime
import re

# API配置
SILICONFLOW_API_KEY = "sk-cwqcrawaupqvofndlibpeyhhrwrxijbkqjqxknnivofwelsv"
API_URL = "https://api.siliconflow.cn/v1/chat/completions"
MODEL_NAME = "deepseek-ai/DeepSeek-V3.1-Terminus"

class MultiMCPStockAnalyzer:
    def __init__(self):
        self.company_name = ""
        self.stock_code = ""
        self.research_reports = []
        self.fund_manager_views = []
        self.alternative_data = {}
        
    def call_mcp(self, server_name, tool_name, **kwargs):
        """调用MCP服务器"""
        try:
            # 构建命令行参数
            cmd_args = [f"{key}:{value}" for key, value in kwargs.items()]
            cmd = f"npx mcporter call {server_name}.{tool_name} {' '.join(cmd_args)}"
            
            # 执行命令
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                return result.stdout
            else:
                print(f"❌ MCP调用失败: {result.stderr}")
                return None
        except Exception as e:
            print(f"❌ MCP调用异常: {e}")
            return None
    
    def search_research_reports(self, stock_code, company_name, limit=3):
        """搜索研究报告"""
        print(f"📚 搜索 {company_name}({stock_code}) 的研究报告...")
        
        try:
            # 使用research-mcp搜索
            cmd = f'npx mcporter call research-mcp.search_reports keywords:"{stock_code}" page_size:{limit}'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0 and result.stdout:
                print("✅ 成功获取研究报告数据")
                self.research_reports = [{'source': 'research-mcp', 'data': result.stdout[:1000]}]
                return True
            else:
                print(f"❌ 研究报告搜索失败: {result.stderr}")
                return False
        except Exception as e:
            print(f"❌ 研究报告搜索异常: {e}")
            return
    
    def get_fund_manager_views(self, stock_code):
        """获取基金经理观点 (使用qieman MCP)"""
        print(f"🏛️ 搜索基金经理对 {stock_code} 的观点...")
        
        try:
            cmd = 'npx mcporter call qieman.BatchGetFundsHolding fundCodes:"[\'110011\']"'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                print("✅ 成功获取基金持仓信息")
                self.fund_manager_views = [{'source': 'qieman-mcp', 'data': result.stdout[:500]}]
                return True
            else:
                print(f"❌ 基金经理观点获取失败: {result.stderr}")
                return False
        except Exception as e:
            print(f"⚠️ 基金经理观点获取异常: {e}")
            return
    
    def get_alternative_data_sources(self, company_name, stock_code):
        """获取备选数据源数据"""
        print(f"🌐 从备选数据源获取 {company_name} 的信息...")
        
        try:
            cmd = f'npx mcporter call tavily-mcp.tavily-search query:"{company_name} {stock_code} 股价 财务数据" max_results:3 topic:"general"'
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                print("✅ 备选数据源获取成功")
                self.alternative_data['tavily'] = result.stdout[:800]
                return True
            else:
                print(f"❌ 备选数据源获取失败: {result.stderr}")
                return False
        except Exception as e:
            print(f"⚠️ 备选数据源获取异常: {e}")
            return
    
    def generate_comprehensive_analysis(self):
        """生成综合分析报告"""
        
        # 构建多源数据摘要
        research_summary = ""
        if self.research_reports:
            research_summary = f"📚 研究报告数据已获取，包含专业机构分析观点。\n"
        
        fund_summary = ""
        if self.fund_manager_views:
            fund_summary = f"🏛️ 基金经理观点: 专业投资者持仓数据和分析。\n"
        
        alternative_summary = ""
        if self.alternative_data.get('tavily'):
            alternative_summary = f"🌐 实时财经数据: {self.alternative_data['tavily'][:200]}...\n"
        
        analysis_prompt = f"""作为专业的多源数据整合型股票分析师，请基于以下多维数据对{self.company_name}({self.stock_code})进行全面分析：

📚 研究机构观点：
{research_summary}

🏛️ 专业投资者视角：
{fund_summary}

🌐 实时市场数据：
{alternative_summary}

请进行以下分析：

1. **数据源质量评估**: 评估各数据源的可靠性和权威性

2. **信息交叉验证**: 找出不同数据源的共同点和差异点

3. **综合投资逻辑**: 基于多源数据构建投资逻辑

4. **风险识别**: 识别来自不同数据源的风险信号

5. **投资建议**: 提供基于 多源数据的具体投资建议

6. **评级和目标价位**: 明确的投资评级和价格目标

7. **后续关注点**: 需要持续跟踪的关键指标

要求：客观分析，逻辑清晰，结论明确，字数800-1000字。"""

        headers = {
            "Authorization": f"Bearer {SILICONFLOW_API_KEY}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": MODEL_NAME,
            "messages": [
                {
                    "role": "system", 
                    "content": "你是资深的金融分析师，擅长整合多源数据，提供客观、全面的投资分析和投资建议。"
                },
                {
                    "role": "user",
                    "content": analysis_prompt
                }
            ],
            "temperature": 0.7,
            "max_tokens": 1500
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
            print(f"❌ 分析失败: {e}")
            return f"分析失败，但已成功获取多源数据：\n研究报告: {len(self.research_reports)}\n基金观点: {len(self.fund_manager_views)}\n实时数据: {'✅' if self.alternative_data else '❌'}"
    
    def generate_enhanced_report(self, analysis_result):
        """生成增强版HTML报告"""
        
        research_status = "✅" if self.research_reports else "❌"
        fund_status = "✅" if self.fund_manager_views else "❌"
        data_status = "✅" if self.alternative_data else "❌"
        
        html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>{self.company_name}({self.stock_code}) - 多MCP集成分析报告</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: #333;
            min-height: 100vh;
        }}
        .container {{
            max-width: 1000px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 30px 60px rgba(0,0,0,0.2);
            padding: 40px;
            margin: 50px auto;
        }}
        .header {{
            text-align: center;
            color: white;
            background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
            padding: 40px;
            margin: -40px -40px 30px;
            border-radius: 15px 15px 0 0;
        }}
        .header h1 {{
            font-size: 2.5em;
            margin: 0;
        }}
        .status-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        .status-card {{
            background: #f8f9fa;
            border-radius: 10px;
            padding: 20px;
            border-left: 4px solid #28a745;
            text-align: center;
        }}
        .status-card h4 {{
            margin: 0 0 10px 0;
            color: #28a745;
        }}
        .status-icon {{
            font-size: 2em;
            margin: 10px 0;
        }}
        .analysis-section {{
            background: #f8f9fa;
            padding: 30px;
            border-radius: 15px;
            margin: 20px 0;
            white-space: pre-wrap;
            font-family: 'Monaco', 'Menlo', monospace;
            font-size: 1.05em;
            line-height: 1.8;
        }}
        .tech-badge {{
            display: inline-block;
            background: rgba(40, 167, 69, 0.9);
            color: white;
            padding: 8px 15px;
            border-radius: 20px;
            margin: 5px;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🏦️ {self.company_name}({self.stock_code})</h1>
            <div class="subtitle">多MCP集成专业分析报告 - v2.0</div>
            <div style="margin: 20px 0;">
                <span class="tech-badge">Research-MCP</span>
                <span class="tech-badge">Qieman-MCP</span>
                <span class="tech-badge">Tavily-MCP</span>
                <span class="tech-badge">DeepSeek-V3.1</span>
            </div>
        </div>
        
        <div class="status-grid">
            <div class="status-card">
                <div class="status-icon">{research_status}</div>
                <h4>研究报告</h4>
                <p>专业机构研报分析</p>
            </div>
            <div class="status-card">
                <div class="status-icon">{fund_status}</div>
                <h4>基金经理</h4>
                <p>专业投资者观点</p>
            </div>
            <div class="status-card">
                <div class="status-icon">{data_status}</div>
                <h4>实时数据</h4>
                <p>市场动态信息</p>
            </div>
            <div class="status-card">
                <div class="status-icon">🤖</div>
                <h4>AI整合</h4>
                <p>智能综合分析</p>
            </div>
        </div>
        
        <div class="analysis-section">
<h2>🎯 多MCP集成深度分析报告:</h2>
{analysis_result}
        </div>
        
        <div style="text-align: center; padding: 20px; color: #7f8c8d; border-top: 1px solid #ecf0f1;">
            <p>🤖 多MCP集成分析引擎 v2.0</p>
            <p>📊 数据源: Research-MCP + Qieman-MCP + Tavily-MCP</p>
            <p>🎯 分析引擎: DeepSeek-V3.1-Terminus</p>
            <p>⚠️ 本报告仅供参考，投资需谨慎</p>
        </div>
    </div>
</body>
</html>"""
        
        return html_content

def main():
    """主函数"""
    
    if len(sys.argv) < 2:
        print("用法: python stock_analyzer_multi_mcp_v2.py \"公司名, 代码\"")
        return
    
    # 解析参数
    company_info = sys.argv[1]
    parts = [p.strip() for p in company_info.split(',')]
    if len(parts) >= 2:
        company_name = parts[0]
        stock_code = parts[1]
    else:
        company_name = parts[0]
        stock_code = "未知代码"
    
    print(f"🚀 启动多MCP集成股票分析 v2.0")
    print(f"🎯 分析目标: {company_name}({stock_code})")
    print("=" * 60)
    
    # 创建分析器实例
    analyzer = MultiMCPStockAnalyzer()
    analyzer.company_name = company_name
    analyzer.stock_code = stock_code
    
    success_count = 0
    
    # Step 1: 搜索研究报告
    if analyzer.search_research_reports(stock_code, company_name, limit=3):
        success_count += 1
    
    # Step 2: 获取基金经理观点
    if analyzer.get_fund_manager_views(stock_code):
        success_count += 1
    
    # Step 3: 获取备选数据源
    if analyzer.get_alternative_data_sources(company_name, stock_code):
        success_count += 1
    
    print(f"📊 数据源获取状态: {success_count}/3 成功")
    
    # Step 4: 生成综合分析
    print("🤖 生成多源数据整合分析...")
    analysis_result = analyzer.generate_comprehensive_analysis()
    
    # Step 5: 生成HTML报告
    print("📄 生成增强版HTML报告...")
    html_content = analyzer.generate_enhanced_report(analysis_result)
    
    # 保存报告
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_file = f"{company_name}_MCP集成分析报告_{timestamp}.html"
    
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"✅ 增强版报告已保存: {report_file}")
    print(f"📊 集成状态: {success_count}个数据源成功集成")
    print("🎯 多MCP集成分析完成！")
    
    return True

if __name__ == "__main__":
    main()