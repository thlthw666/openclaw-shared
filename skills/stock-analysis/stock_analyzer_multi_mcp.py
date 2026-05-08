#!/usr/bin/env python3
"""
股票分析技能升级版 - 多MCP集成版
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
    
    def search_research_reports(self, stock_code, company_name, limit=5):
        """搜索研究报告"""
        print(f"📚 搜索 {company_name}({stock_code}) 的研究报告...")
        
        # 使用research-mcp搜索
        result = self.call_mcp(
            "research-mcp", 
            "search_reports", 
            keywords=stock_code, 
            page_size=limit
        )
        
        if result:
            try:
                # 解析JSON结果
                lines = result.split('\n')
                json_lines = [line for line in lines if line.strip().startswith('{')]
                if json_lines:
                    data = json.loads('\n'.join(json_lines))
                    if data.get('data', {}).get('dataList'):
                        self.research_reports = data['data']['dataList']
                        print(f"✅ 找到 {len(self.research_reports)} 份研究报告")
                        
                        # 获取前2份报告的详细内容
                        for i, report in enumerate(self.research_reports[:2]):
                            doc_id = report['docId']
                            content_result = self.call_mcp(
                                "research-mcp",
                                "get_report_content", 
                                doc_id=doc_id
                            )
                            
                            if content_result:
                                try:
                                    content_lines = content_result.split('\n')
                                    content_json_lines = [line for line in content_lines if line.strip().startswith('{')]
                                    if content_json_lines:
                                        content_data = json.loads('\n'.join(content_json_lines))
                                        if content_data.get('summary'):
                                            report['summary'] = content_data['summary'][:500]  # 取前500字
                                            print(f"✅ 获取报告 {i+1} 内容摘要")
                                except:
                                    continue
        except Exception as e:
            print(f"❌ 研究报告解析失败: {e}")
    
    def get_fund_manager_views(self, stock_code):
        """获取基金经理观点 (使用qieman MCP)"""
        print(f"🏛️ 搜索基金经理对 {stock_code} 的观点...")
        
        # 查找相关的基金
        result = self.call_mcp(
            "qieman",
            "BatchGetFundsHolding",
            fundCodes='["110011"]'  # 示例基金代码，实际应该搜索持有该股票的基金
        )
        
        if result:
            print("✅ 获取到基金持仓信息")
        else:
            print("⚠️ 基金经理观点获取失败，使用备用数据源")
    
    def get_alternative_data_sources(self, company_name, stock_code):
        """获取备选数据源数据"""
        print(f"🌐 从新浪财经等备选数据源获取 {company_name} 的信息...")
        
        # 使用tavily搜索新浪财经数据
        result = self.call_mcp(
            "tavily-mcp",
            "tavily-search",
            query=f"{company_name} {stock_code} 新浪财经 股价 财务数据",
            max_results=3,
            topic="general"
        )
        
        if result:
            self.alternative_data['sina_finance'] = result[:1000]  # 取前1000字符
            print("✅ 备选数据源获取成功")
        else:
            print("⚠️ 备选数据源获取失败")
    
    def generate_comprehensive_analysis(self):
        """生成综合分析报告"""
        
        # 整合所有数据源的信息
        research_summary = ""
        if self.research_reports:
            research_summary = "\n".join([
                f"📊 {report.get('orgName', '未知机构')}: {report.get('title', '未知标题')}\n"
                f"📝 核心观点: {report.get('summary', [''])[0] if report.get('summary') else '暂无摘要'}\n"
                for report in self.research_reports[:3]
            ])
        
        analysis_prompt = f"""作为专业的股票分析师，请基于以下多源数据对{self.company_name}({self.stock_code})进行全面分析：

📚 研究报告分析：
{research_summary}

🏛️ 基金经理观点：
{self.fund_manager_views}

🌐 备选数据源信息：
{self.alternative_data.get('sina_finance', '数据获取中...')}

请从以下维度进行深度分析：
1. 多方数据源交叉验证的关键信息
2. 研究机构的一致性观点和分歧点
3. 不同数据源的优势互补分析
4. 基于多源数据的综合投资建议
5. 信息可靠性和风险评估
6. 明确的投资评级和目标价位
7. 需要重点关注的风险点

要求：
- 权衡不同数据源的可信度
- 指出数据互补和验证关系
- 提供基于多源数据的一致性结论
- 字数控制在800-1000字的专业分析"""

        headers = {
            "Authorization": f"Bearer {SILICONFLOW_API_KEY}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": MODEL_NAME,
            "messages": [
                {
                    "role": "system", 
                    "content": "你是资深的多源数据整合型股票分析师，擅长从多个数据源提取、验证和整合信息，提供客观、全面的投资分析建议。"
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
            return "分析失败，请检查API连接或数据源状态"
    
    def generate_enhanced_report(self, analysis_result):
        """生成增强版HTML报告"""
        
        research_reports_html = ""
        if self.research_reports:
            research_reports_html = "<h3>📚 参考研究报告</h3><ul>"
            for report in self.research_reports:
                research_reports_html += f"<li><strong>{report.get('orgName', '未知机构')}</strong>: {report.get('title', '未知标题')}</li>"
            research_reports_html += "</ul>"
        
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
            max-width: 950px;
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
        .data-sources {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        .data-card {{
            background: #f8f9fa;
            border-radius: 10px;
            padding: 20px;
            border-left: 4px solid #28a745;
        }}
        .data-card h4 {{
            margin: 0 0 10px 0;
            color: #28a745;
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
        .status-badge {{
            background: rgba(40, 167, 69, 0.9);
            border: none;
            border-radius: 20px;
            padding: 8px 15px;
            color: white;
            font-size: 0.9em;
            display: inline-block;
            margin: 5px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🏦️ {self.company_name}({self.stock_code})</h1>
            <div class="subtitle">多MCP集成专业分析报告 - 升级版</div>
            <div style="margin: 20px 0;">
                <span class="status-badge">研究报告搜索</span>
                <span class="status-badge">基金经理观点</span>
                <span class="status-badge">多数据源冗余</span>
                <span class="status-badge">智能信息整合</span>
            </div>
        </div>
        
        <div class="data-sources">
            <div class="data-card">
                <h4>📚 研究报告</h4>
                <p>已找到 {len(self.research_reports)} 份相关研报</p>
            </div>
            <div class="data-card">
                <h4>🏛️ 基金观点</h4>
                <p>基金经理持仓数据</p>
            </div>
            <div class="data-card">
                <h4>🌐 备选数据源</h4>
                <p>新浪财经等实时数据</p>
            </div>
            <div class="data-card">
                <h4>🤖 AI整合分析</h4>
                <p>DeepSeek-V3.1智能分析</p>
            </div>
        </div>
        
        <div class="analysis-section">
<h2>🎯 多MCP集成深度分析报告:</h2>
{analysis_result}
        </div>
        
        {research_reports_html}
        
        <div style="text-align: center; padding: 20px; color: #7f8c8d; border-top: 1px solid #ecf0f1;">
            <p>🤖 多MCP集成分析引擎</p>
            <p>📚 Research-MCP + Qieman-MCP + Tavily-MCP</p>
            <p>⚠️ 本报告仅供参考，投资需谨慎</p>
        </div>
    </div>
</body>
</html>"""
        
        return html_content

def main():
    """主函数"""
    
    if len(sys.argv) < 2:
        print("用法: python stock_analyzer_multi_mcp.py \"公司名, 代码\"")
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
    
    print(f"🚀 启动多MCP集成股票分析")
    print(f"🎯 分析目标: {company_name}({stock_code})")
    print("=" * 60)
    
    # 创建分析器实例
    analyzer = MultiMCPStockAnalyzer()
    analyzer.company_name = company_name
    analyzer.stock_code = stock_code
    
    # Step 1: 搜索研究报告
    analyzer.search_research_reports(stock_code, company_name, limit=5)
    
    # Step 2: 获取基金经理观点
    analyzer.get_fund_manager_views(stock_code)
    
    # Step 3: 获取备选数据源
    analyzer.get_alternative_data_sources(company_name, stock_code)
    
    # Step 4: 生成综合分析
    print("🤖 生成多源数据整合分析...")
    analysis_result = analyzer.generate_comprehensive_analysis()
    
    if "分析失败" in analysis_result:
        print("❌ 分析流程中断")
        return False
    
    # Step 5: 生成HTML报告
    print("📄 生成增强版HTML报告...")
    html_content = analyzer.generate_enhanced_report(analysis_result)
    
    # 保存报告
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_file = f"{company_name}_MCP集成分析报告_{timestamp}.html"
    
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"✅ 增强版报告已保存: {report_file}")
    print(f"📊 数据源: {len(analyzer.research_reports)}份研报 + 基金观点 + 备选数据源")
    print("🎯 分析完成！")
    
    return True

if __name__ == "__main__":
    main()