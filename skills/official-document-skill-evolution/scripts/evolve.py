#!/usr/bin/env python3
"""
公文技能自动进化引擎
用户发送"公文链接 + 进化"，自动完成：抓取 → 分析 → 提取 → 更新 → 报告
"""

import os
import sys
import json
import re
from datetime import datetime
from pathlib import Path

# 添加 hermes_tools 到路径
sys.path.insert(0, os.path.expanduser('~/.hermes/hermes-agent/.venv/lib/python3.10/site-packages'))

try:
    from hermes_tools import terminal, read_file, write_file, patch
    HERMES_TOOLS_AVAILABLE = True
except ImportError:
    HERMES_TOOLS_AVAILABLE = False
    print("⚠️  hermes_tools 不可用，使用 subprocess 备用方案")
    import subprocess


class OfficialDocumentEvolution:
    """公文技能进化引擎"""
    
    def __init__(self):
        self.workspace = Path.home() / '.hermes-profiles/writing/skill-evolution'
        self.workspace.mkdir(parents=True, exist_ok=True)
        
        self.articles_dir = self.workspace / 'articles'
        self.analysis_dir = self.workspace / 'analysis'
        self.templates_dir = self.workspace / 'templates'
        self.reports_dir = self.workspace / 'reports'
        
        for d in [self.articles_dir, self.analysis_dir, self.templates_dir, self.reports_dir]:
            d.mkdir(exist_ok=True)
        
        # 技能目录
        self.skill_dir = Path.home() / '.openclaw/workspace-writer-agent/skills/writing-superpowers/skills/official-document-writing'
        
        # 已知子型列表
        self.known_subtypes = [
            "法定工作报告",
            "理论署名文章",
            "短理论评论",
            "岗位摆入型学习教育短评",
            "辩证关系型理论文章",
            "行动闭环型理论文章",
            "实干落实型理论文章",
            "维度解读型理论文章",
            "总要求拆解型理论文章",
            "误区纠偏型理论文章",
            "症候剖析型理论文章",
            "案例警示型理论文章",
            "核心三问型理论文章",
            "年度工作要点",
            "学习辅导型理论讲稿",
            "领导考察座谈会通稿",
            "人大常委会闭幕会讲话"
        ]
    
    def detect_url_type(self, url: str) -> str:
        """检测 URL 类型"""
        if 'mp.weixin.qq.com' in url:
            return 'wechat'
        elif 'peopleapp.com' in url or 'people.cn' in url:
            return 'people'
        elif 'rmdbw.cn' in url:
            return 'rmdb'
        else:
            return 'generic'
    
    def fetch_article(self, url: str) -> dict:
        """抓取文章正文"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        url_type = self.detect_url_type(url)
        
        print(f"📥 正在抓取文章...")
        print(f"   类型: {url_type}")
        print(f"   链接: {url}")
        
        if url_type == 'wechat':
            # 调用 wechat-reader
            wechat_script = Path.home() / '.hermes/skills/wechat-reader/scripts/fetch_wechat_article.py'
            output_path = self.articles_dir / f'wechat_{timestamp}.md'
            
            if HERMES_TOOLS_AVAILABLE:
                result = terminal(f'python3 {wechat_script} "{url}" {output_path}', timeout=30)
                if result['exit_code'] == 0:
                    data = json.loads(result['output'])
                    if data['status'] == 'success':
                        return {
                            'status': 'success',
                            'title': data['title'],
                            'content': data['content'],
                            'path': str(output_path),
                            'url': url
                        }
            else:
                # 备用方案：直接调用 OpenClaw 的 wechat-reader
                cmd = f"node ~/.openclaw/skills/wechat-reader/main.js json '{url}'"
                result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
                if result.returncode == 0:
                    data = json.loads(result.stdout)
                    markdown = f"# {data['title']}\n\n{data['content']}"
                    output_path.write_text(markdown, encoding='utf-8')
                    return {
                        'status': 'success',
                        'title': data['title'],
                        'content': data['content'],
                        'path': str(output_path),
                        'url': url
                    }
        
        else:
            # 通用网页抓取
            output_path = self.articles_dir / f'article_{timestamp}.md'
            
            if HERMES_TOOLS_AVAILABLE:
                result = terminal(f'curl -s "{url}" | pandoc -f html -t markdown -o {output_path}', timeout=30)
                if result['exit_code'] == 0 and output_path.exists():
                    content = output_path.read_text(encoding='utf-8')
                    title = content.split('\n')[0].replace('#', '').strip()
                    return {
                        'status': 'success',
                        'title': title,
                        'content': content,
                        'path': str(output_path),
                        'url': url
                    }
        
        return {'status': 'error', 'message': '抓取失败'}
    
    def analyze_structure(self, article: dict) -> dict:
        """分析文章结构（需要 LLM）"""
        print(f"\n🔍 正在分析文章结构...")
        
        # 构建分析提示词
        prompt = f"""# 公文结构分析任务

请分析以下文章的结构特征，判断其属于哪种公文子型。

## 文章标题
{article['title']}

## 文章内容（前 2000 字）
{article['content'][:2000]}

## 已知公文子型
{chr(10).join(f"{i+1}. {t}" for i, t in enumerate(self.known_subtypes))}

## 输出要求（必须是有效的 JSON）

{{
  "article_title": "文章标题",
  "article_url": "{article['url']}",
  "subtype_match": "最匹配的子型名称",
  "confidence": 0.85,
  "structure_analysis": {{
    "段落数": 5,
    "结构层次": ["开场定调", "理论阐释", "实践要求", "方法保障", "政治收束"],
    "关键转折词": ["首先", "其次", "再次", "最后"],
    "论证方式": "递进式"
  }},
  "template_extraction": {{
    "开场模式": "引用领导讲话 + 政治定性",
    "主体结构": "三段论：为什么 → 是什么 → 怎么办",
    "收束模式": "政治站位 + 行动号召"
  }},
  "reusable_patterns": [
    "开场引用权威论述的标准格式",
    "三个维度展开的并列结构",
    "收束时的政治高度提升手法"
  ],
  "is_new_subtype": false,
  "suggested_template_name": "template-xxx.md"
}}

只输出 JSON，不要其他内容。
"""
        
        # 保存分析提示词
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        prompt_path = self.analysis_dir / f'prompt_{timestamp}.txt'
        prompt_path.write_text(prompt, encoding='utf-8')
        
        print(f"   提示词已保存: {prompt_path}")
        print(f"   ⚠️  需要 LLM 分析，请手动执行或返回提示词路径")
        
        # 返回提示词路径，由调用者决定如何获取 LLM 响应
        return {
            'status': 'pending',
            'prompt_path': str(prompt_path),
            'message': '需要 LLM 分析，请将提示词发送给 LLM 并保存响应'
        }
    
    def extract_template(self, analysis: dict) -> str:
        """根据分析结果提取模板"""
        print(f"\n📝 正在生成模板...")
        
        template_content = f"""---
description: {analysis['subtype_match']} 结构模板
source: {analysis['article_url']}
extracted_date: {datetime.now().strftime('%Y-%m-%d')}
confidence: {analysis['confidence']}
---

# {analysis['subtype_match']}

## 适用场景
（根据文章内容推断）

## 标准结构

"""
        
        # 添加结构层次
        for i, layer in enumerate(analysis['structure_analysis']['结构层次'], 1):
            template_content += f"""### 第{i}部分：{layer}
- 功能：（待补充）
- 典型开场：（待补充）
- 字数占比：（待补充）

"""
        
        template_content += f"""## 关键要素
- 必备元素：（待补充）
- 可选元素：（待补充）
- 禁忌元素：（待补充）

## 语言特征
- 政治高度：（待补充）
- 理论密度：（待补充）
- 案例使用：（待补充）

## 可复用模式
"""
        
        for pattern in analysis['reusable_patterns']:
            template_content += f"- {pattern}\n"
        
        template_content += f"""
## 注意事项
（待补充）
"""
        
        # 保存模板草稿
        template_path = self.templates_dir / analysis['suggested_template_name']
        template_path.write_text(template_content, encoding='utf-8')
        
        print(f"   ✅ 模板草稿已生成: {template_path}")
        
        return str(template_path)
    
    def update_skill(self, analysis: dict, template_path: str) -> dict:
        """更新技能库"""
        print(f"\n🔄 正在更新技能库...")
        
        updates = []
        
        # 1. 检查是否需要新增子型
        if analysis['is_new_subtype']:
            print(f"   🆕 检测到新子型: {analysis['subtype_match']}")
            
            # 复制模板到技能目录
            target_path = self.skill_dir / 'references' / analysis['suggested_template_name']
            if not target_path.exists():
                import shutil
                shutil.copy(template_path, target_path)
                updates.append(f"新增模板: {analysis['suggested_template_name']}")
                print(f"   ✅ 已复制模板到: {target_path}")
            
            # 更新 SKILL.md（需要手动或使用 patch）
            print(f"   ⚠️  需要手动更新 SKILL.md，添加新子型到列表")
            updates.append("需要手动更新 SKILL.md")
        
        else:
            print(f"   ♻️  已有子型: {analysis['subtype_match']}")
            print(f"   💡 可以补充案例到现有模板")
            updates.append(f"补充案例到现有子型: {analysis['subtype_match']}")
        
        return {
            'status': 'success',
            'updates': updates
        }
    
    def generate_report(self, article: dict, analysis: dict, template_path: str, update_result: dict) -> str:
        """生成进化报告"""
        print(f"\n📊 正在生成进化报告...")
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        report = f"""# 公文技能进化报告

生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 📄 源文章
- 标题: {article['title']}
- 链接: {article['url']}
- 本地路径: {article['path']}

## 🎯 子型判断
- 匹配子型: **{analysis['subtype_match']}**
- 置信度: {analysis['confidence']}
- 是否新子型: {'是' if analysis['is_new_subtype'] else '否'}

## 📊 结构分析
- 段落数: {analysis['structure_analysis']['段落数']}
- 论证方式: {analysis['structure_analysis']['论证方式']}

### 结构层次
"""
        
        for i, layer in enumerate(analysis['structure_analysis']['结构层次'], 1):
            report += f"{i}. {layer}\n"
        
        report += f"""
### 关键转折词
{', '.join(analysis['structure_analysis']['关键转折词'])}

## 📝 提取的模板
- 模板名称: {analysis['suggested_template_name']}
- 草稿位置: {template_path}

### 开场模式
{analysis['template_extraction']['开场模式']}

### 主体结构
{analysis['template_extraction']['主体结构']}

### 收束模式
{analysis['template_extraction']['收束模式']}

## 💡 可复用模式
"""
        
        for pattern in analysis['reusable_patterns']:
            report += f"- {pattern}\n"
        
        report += f"""
## 🔄 技能更新
"""
        
        for update in update_result['updates']:
            report += f"- {update}\n"
        
        report += f"""
## 📦 文件清单
- 原文: {article['path']}
- 分析结果: {self.analysis_dir / f'analysis_{timestamp}.json'}
- 模板草稿: {template_path}
- 本报告: {self.reports_dir / f'report_{timestamp}.md'}

---
**进化完成**！下次写作时可直接使用此模板。
"""
        
        # 保存报告
        report_path = self.reports_dir / f'report_{timestamp}.md'
        report_path.write_text(report, encoding='utf-8')
        
        # 保存分析结果 JSON
        analysis_path = self.analysis_dir / f'analysis_{timestamp}.json'
        analysis_path.write_text(json.dumps(analysis, ensure_ascii=False, indent=2), encoding='utf-8')
        
        print(f"   ✅ 报告已生成: {report_path}")
        
        return str(report_path)
    
    def run(self, url: str, analysis_json: str = None) -> dict:
        """执行完整进化流程"""
        print("=" * 60)
        print("🚀 公文技能自动进化引擎")
        print("=" * 60)
        
        # 1. 抓取文章
        article = self.fetch_article(url)
        if article['status'] != 'success':
            return article
        
        print(f"   ✅ 文章抓取成功")
        print(f"   标题: {article['title']}")
        
        # 2. 分析结构
        if analysis_json:
            # 使用提供的分析结果
            print(f"\n📥 使用提供的分析结果: {analysis_json}")
            with open(analysis_json, 'r', encoding='utf-8') as f:
                analysis = json.load(f)
        else:
            # 生成分析提示词
            analysis_result = self.analyze_structure(article)
            if analysis_result['status'] == 'pending':
                return {
                    'status': 'pending',
                    'message': '需要 LLM 分析',
                    'prompt_path': analysis_result['prompt_path'],
                    'next_step': f"请将提示词发送给 LLM，保存响应为 JSON，然后运行：\npython3 {__file__} --url '{url}' --analysis <response.json>"
                }
        
        # 3. 提取模板
        template_path = self.extract_template(analysis)
        
        # 4. 更新技能
        update_result = self.update_skill(analysis, template_path)
        
        # 5. 生成报告
        report_path = self.generate_report(article, analysis, template_path, update_result)
        
        print("\n" + "=" * 60)
        print("✅ 进化完成！")
        print("=" * 60)
        print(f"\n📊 查看完整报告: {report_path}")
        
        return {
            'status': 'success',
            'report_path': report_path,
            'template_path': template_path
        }


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='公文技能自动进化引擎')
    parser.add_argument('--url', required=True, help='文章链接')
    parser.add_argument('--analysis', help='LLM 分析结果 JSON 文件路径（可选）')
    
    args = parser.parse_args()
    
    engine = OfficialDocumentEvolution()
    result = engine.run(args.url, args.analysis)
    
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
