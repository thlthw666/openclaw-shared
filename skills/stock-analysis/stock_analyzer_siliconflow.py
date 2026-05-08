#!/usr/bin/env python3
"""
股票简化分析法 - 专业股票分析工具 (硅基流动API版)
Stock Simplified Analysis Method (SiliconFlow API Version)

使用 硅基流动AI API + Tushare MCP 进行系统化的股票分析。
基于 7 步 Subagent 架构，每个步骤由专门的 AI 智能体负责。
"""

import os
import sys
import argparse
import time
import json
import requests
from typing import Optional, List
import urllib.parse
from bs4 import BeautifulSoup

# 系统提示词（用于测试与一致性校验）
SYSTEM_PROMPT = """
步骤一：业务增长周期分析
步骤二：业务分析
步骤三：护城河分析
步骤四：长期潜力分析
步骤五：关键指标分析
步骤六：风险分析
步骤七：估值分析

报告结构：
- 执行摘要
- 业务阶段分析
- 业务模式分析
- 护城河分析
- 长期增长潜力分析
- 关键指标健康检查
- 执行风险评估
- 估值框架分析
""".strip()


class SiliconFlowClient:
    """硅基流动API客户端"""
    
    def __init__(self, api_key: str, base_url: str = "https://api.siliconflow.cn/v1"):
        self.api_key = api_key
        self.base_url = base_url
        self.default_model = "deepseek-ai/DeepSeek-V3.1-Terminus"
        
    def chat_completion(self, messages: List[Dict], model: str = None, temperature: float = 0.7) -> str:
        """调用硅基流动的聊天完成API"""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": model or self.default_model,
            "messages": messages,
            "temperature": temperature,
            "stream": False
        }
        
        try:
            response = requests.post(f"{self.base_url}/chat/completions", 
                                   headers=headers, 
                                   json=data, 
                                   timeout=30)
            response.raise_for_status()
            
            result = response.json()
            return result["choices"][0]["message"]["content"]
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"API请求失败: {e}")
        except KeyError as e:
            raise Exception(f"API响应格式错误: {e}")


class StockAnalyzer:
    """股票分析器主类 (硅基流动API版本)"""

    def __init__(self, api_key: Optional[str] = None):
        """
        初始化分析器

        Args:
            api_key: 硅基流动API密钥
        """
        self.api_key = api_key or os.getenv('SILICONFLOW_API_KEY') or os.getenv('SILICON_API_KEY')
        if not self.api_key:
            raise ValueError("请设置 SILICONFLOW_API_KEY 或 SILICON_API_KEY 环境变量")

        # 初始化硅基流动客户端
        self.client = SiliconFlowClient(self.api_key)
        print("✅ AI财务分析师已初始化（硅基流动API），准备就绪。")

    def get_webpage_title(self, url: str) -> str:
        """获取网页或文件标题"""
        def _extract_filename(raw_url: str) -> str:
            decoded_url = urllib.parse.unquote(raw_url)
            clean_url = decoded_url.split('?', 1)[0]
            filename = clean_url.split('/')[-1]
            return filename.strip() if filename.strip() else "外部参考文档"

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        try:
            response = requests.get(url, headers=headers, timeout=5, stream=True)
            if 'text/html' in response.headers.get('Content-Type', '').lower():
                response.encoding = response.apparent_encoding
                soup = BeautifulSoup(response.content, 'html.parser')
                if soup.title and soup.title.string:
                    return soup.title.string.strip()
            return _extract_filename(url)
        except Exception as e:
            print(f"⚠️ 无法抓取标题 ({url}): {e}")
            return _extract_filename(url)

    def format_links(self, links: List[str]) -> str:
        """格式化链接列表为Markdown"""
        formatted_links = []
        for link in links:
            title = self.get_webpage_title(link)
            formatted_links.append(f"- [{title}]({link})")
        return "\n".join(formatted_links)

    def call_ai_analysis(self, prompt: str, context: str = "", retry_count: int = 3) -> str:
        """调用AI进行分析"""
        
        messages = [
            {
                "role": "system",
                "content": f"""你是一个专业的财务分析师，精通"股票简化分析法"七步分析框架。
请严格按照分析框架进行分析，提供专业、准确的分析结果。

{SYSTEM_PROMPT}

分析要求：
1. 数据准确，逻辑清晰
2. 结论明确，有理有据
3. 语言专业，通俗易懂
4. 结构完整，便于理解

{context}
"""
            },
            {
                "role": "user", 
                "content": prompt
            }
        ]
        
        for attempt in range(retry_count):
            try:
                response = self.client.chat_completion(messages, temperature=0.7)
                return response.strip()
            except Exception as e:
                if attempt == retry_count - 1:
                    print(f"❌ AI分析失败（已重试{retry_count}次）: {e}")
                    return f"分析失败: {str(e)}"
                print(f"⚠️ 分析重试 {attempt + 1}/{retry_count}...")
                time.sleep(2)
        
        return "分析超时，请稍后重试。"

    def analyze_company_step(self, company_info: str, step_name: str, step_prompt: str, context: str = "") -> str:
        """执行单步分析"""
        full_prompt = f"""
请对 {company_info} 进行{step_name}：

{step_prompt}

请提供详细、专业的分析结果，重点关注具体数据和事实支撑。
"""
        
        return self.call_ai_analysis(full_prompt, context)

    def analyze(
        self,
        company: str,
        links: Optional[List[str]] = None,
        file_paths: Optional[List[str]] = None,
        output_file: Optional[str] = None,
        max_retries: int = 3
    ) -> str:
        """
        执行完整的股票分析

        Args:
            company: 公司信息（格式：公司名, 股票代码）
            links: 参考链接列表
            file_paths: 文件路径列表
            output_file: 输出文件路径
            max_retries: 最大重试次数

        Returns:
            分析报告内容
        """
        print(f"🎯 开始分析 {company} ...")

        # 构建上下文信息
        context_info = []
        
        if links:
            context_info.append(f"\n📗 参考链接：\n{self.format_links(links)}")
        
        if file_paths:
            context_info.append(f"\n📎 参考文件：{', '.join(file_paths)}")

        context = "\n".join(context_info)

        # 七步分析框架
        analysis_steps = [
            ("业务增长周期分析", """请分析该公司当前所处的业务增长周期阶段：
1. 初创期：产品和市场初期，高增长高投入
2. 成长期：快速增长，市场份额扩张
3. 成熟期：增长放缓，盈利稳定
4. 转型期：业务模式调整，寻求新的增长点
5. 衰退期：业务下滑，需要转型

请结合公司的财务数据、行业地位、发展历程等判断."""),

            ("业务分析", """请深入分析该公司的业务模式：
1. 核心业务：主要产品和服务
2. 收入来源：各业务板块收入占比
3. 客户群体：目标客户和市场定位
4. 商业模式：价值创造和获取方式
5. 竞争地位：在行业中的位置"""),
            
            ("护城河分析", """请分析该公司的护城河（竞争优势）：
1. 品牌优势：品牌价值和市场认知度
2. 技术优势：核心技术和技术壁垒
3. 规模优势：规模效应和成本优势
4. 网络效应：用户网络价值
5. 转换成本：客户转换的难易程度
6. 渠道优势：销售渠道和分销网络

请评估护城河的深度和可持续性."""),
            
            ("长期潜力分析", """请分析该公司的长期增长潜力：
1. 市场空间：所在行业的市场规模和增长趋势
2. 技术驱动：技术创新对业务的推动作用
3. 管理团队：管理层的战略眼光和执行力
4. 财务资源：资金实力和融资能力
5. 政策环境：政策支持和监管环境
6. 国际化：海外市场拓展机会"""),
            
            ("关键指标分析", """请分析该公司的关键财务指标：
1. 盈利能力：ROE、ROA、毛利率、净利率
2. 成长能力：营收增长率、利润增长率
3. 运营效率：存货周转率、应收账款周转率
4. 财务健康：资产负债率、流动比率、速动比率
5. 现金流：经营性现金流、自由现金流
6. 投资回报：股息率、市盈率、市净率

请重点关注同行业比较和历史趋势."""),
            
            ("风险分析", """请分析该公司面临的主要风险：
1. 行业风险：行业周期、政策变化、竞争加剧
2. 经营风险：经营决策、成本控制、质量控制
3. 财务风险：债务风险、流动性风险、汇率风险
4. 管理风险：管理层变动、内控问题
5. 技术风险：技术更新、研发投入
6. 市场风险：市场波动、投资者情绪

请评估风险程度和应对措施."""),
            
            ("估值分析", """请对该公司进行估值分析：
1. 绝对估值：DCF估值模型
2. 相对估值：PE、PB、PS等相对估值方法
3. 分部估值：不同业务板块分别估值
4. 历史估值：历史估值区间分析
5. 同业比较：与同行业公司估值比较

请给出合理的估值区间和投资建议.""")
        ]

        # 执行分析
        analysis_results = []
        
        for step_name, step_prompt in analysis_steps:
            print(f"📊 正在执行: {step_name}...")
            
            try:
                result = self.analyze_company_step(company, step_name, step_prompt, context)
                analysis_results.append(f"## {step_name}\n\n{result}\n")
                print(f"✅ {step_name} 完成")
            except Exception as e:
                error_msg = f"❌ {step_name} 失败: {e}"
                analysis_results.append(f"## {step_name}\n\n{error_msg}\n")
                print(error_msg)
            
            # 添加延迟避免API限流
            time.sleep(1)

        # 生成执行摘要
        print("📝 生成执行摘要...")
        try:
            summary_prompt = f"""
基于以上分析结果，请为 {company} 生成一个简洁的执行摘要，包括：
1. 投资亮点：主要优势和机会
2. 风险提示：主要风险和挑战
3. 投资建议：买入/持有/卖出及理由
4. 目标价位：合理的价格区间

摘要要求：简洁明了，300字以内。
"""
            
            analysis_content = "\n".join(analysis_results)
            summary = self.call_ai_analysis(summary_prompt, f"完整分析内容：\n{analysis_content}\n")
            analysis_results.insert(0, f"# 执行摘要\n\n{summary}\n")
            print("✅ 执行摘要完成")
            
        except Exception as e:
            print(f"⚠️ 执行摘要生成失败: {e}")
            analysis_results.insert(0, "# 执行摘要\n\n摘要生成失败，请详细查看以下分析内容。\n")

        # 生成最终报告
        final_report = "".join(analysis_results)
        
        # 添加免责声明
        final_report += """
\n---\n\n## ⚠️ 免责声明

本报告由硅基流动AI基于公开信息生成，使用"股票简化分析法"框架进行分析，仅供研究参考，不构成任何投资建议。

**重要提示：**
- 投资有风险，入市需谨慎
- 本报告不保证信息的准确性和完整性
- 投资决策请结合个人风险承受能力
- 建议咨询专业投资顾问

**数据来源：** 公开财务报告、行业研究报告、AI模型生成
**分析时间：** """ + str(datetime.now().strftime('%Y-%m-%d %H:%M:%S')) + """
**AI模型：** 硅基流动 DeepSeek Chat
"""

        # 保存报告
        if output_file:
            try:
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(final_report)
                print(f"📄 报告已保存到: {output_file}")
            except Exception as e:
                print(f"❌ 保存报告失败: {e}")

        return final_report


def generate_html_report(analysis_content: str, company_name: str, output_file: str):
    """生成HTML格式的分析报告"""
    
    html_template = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{company_name} - 股票简化分析报告</title>
    <style>
        body {{
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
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
        .header .meta {{
            color: #666;
            margin-top: 10px;
        }}
        .section {{
            margin: 30px 0;
            padding: 20px;
            border-left: 4px solid #007acc;
            background: #f9f9f9;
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
        .disclaimer h3 {{
            color: #856404;
            margin-top: 0;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 {company_name} 股票简化分析报告</h1>
            <div class="meta">生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
            <div class="meta">AI模型: 硅基流动 DeepSeek Chat</div>
        </div>
        
        <div class="content">
            {analysis_content.replace('#', '<h2>').replace('##', '<h3>').replace('###', '<h4>')}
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
    
    # 简单的Markdown到HTML转换
    contentlines = analysis_content.split('\n')
    html_lines = []
    in_code_block = False
    
    for line in contentlines:
        if line.startswith('```'):
            in_code_block = not in_code_block
            if in_code_block:
                html_lines.append('<pre><code>')
            else:
                html_lines.append('</code></pre>')
            continue
            
        if in_code_block:
            html_lines.append(line)
            continue
            
        if line.startswith('# '):
            html_lines.append(f'<h1>{line[2:]}</h1>')
        elif line.startswith('## '):
            html_lines.append(f'<h2>{line[3:]}</h2>')
        elif line.startswith('### '):
            html_lines.append(f'<h3>{line[4:]}</h3>')
        elif line.startswith('- '):
            html_lines.append(f'<li>{line[2:]}</li>')
        elif line.startswith('1. '):
            html_lines.append(f'<li>{line[3:]}</li>')
        elif line.strip() == '':
            html_lines.append('<br>')
        else:
            html_lines.append(f'<p>{line}</p>')
    
    html_content = '\n'.join(html_lines)
    
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{company_name} - 股票简化分析报告</title>
    <style>
        body {{
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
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
        .header .meta {{
            color: #666;
            margin-top: 10px;
        }}
        .section {{
            margin: 30px 0;
            padding: 20px;
            border-left: 4px solid #007acc;
            background: #f9f9f9;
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
        .disclaimer h3 {{
            color: #856404;
            margin-top: 0;
        }}
        pre {{
            background: #f8f9fa;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
        }}
        code {{
            background: #e9ecef;
            padding: 2px 4px;
            border-radius: 3px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 {company_name} 股票简化分析报告</h1>
            <div class="meta">生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
            <div class="meta">AI模型: 硅基流动 DeepSeek Chat</div>
        </div>
        
        <div class="content">
            {html_content}
        </div>
        
        <div class="disclaimer">
            <h3>⚠️ 免责声明</h3>
            <p>本报告由硅基流动AI基于公开信息生成，使用"股票简化分析法"框架进行分析，仅供研究参考，不构成任何投资建议。</p>
            <p>投资有风险，入市需谨慎。投资决策请结合个人风险承受能力，建议咨询专业投资顾问。</p>
        </div>
    </div>
</body>
</html>
""")
        print(f"📄 HTML报告已保存到: {output_file}")
    except Exception as e:
        print(f"❌ 保存HTML报告失败: {e}")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='股票简化分析法 - 硅基流动API版')
    parser.add_argument('-c', '--company', required=True, help='公司信息（格式：公司名, 股票代码）')
    parser.add_argument('-l', '--links', help='参考链接，多个链接用逗号分隔')
    parser.add_argument('-f', '--files', nargs='*', help='参考文件路径')
    parser.add_argument('-o', '--output', help='输出文件路径')
    parser.add_argument('-k', '--api-key', help='硅基流动API密钥')
    parser.add_argument('--retries', type=int, default=3, help='最大重试次数')

    args = parser.parse_args()

    # 设置API密钥
    if args.api_key:
        os.environ['SILICONFLOW_API_KEY'] = args.api_key

    try:
        # 初始化分析器
        analyzer = StockAnalyzer()

        # 处理链接
        links = []
        if args.links:
            links = [link.strip() for link in args.links.split(',') if link.strip()]

        # 执行分析
        report_content = analyzer.analyze(
            company=args.company,
            links=links,
            file_paths=args.files,
            output_file=args.output,
            max_retries=args.retries
        )

        # 生成HTML报告
        if args.output and args.output.endswith('.html'):
            company_name = args.company.split(',')[0].strip()
            generate_html_report(report_content, company_name, args.output)

        print("🎉 分析完成！")

    except Exception as e:
        print(f"❌ 分析失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()