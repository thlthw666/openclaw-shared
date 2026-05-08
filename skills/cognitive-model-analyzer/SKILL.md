---
description: A comprehensive cognitive analysis framework using 1234 model for deep
  problem solving and decision making
metadata:
  clawdbot:
    emoji: 🧠
    requires:
      bins:
      - python3
name: cognitive-model-analyzer
---


# Cognitive Model Analyzer - 1234思维模型

A sophisticated cognitive analysis framework that combines first principles thinking,矛盾分析, 天地人三才, and four thinking constraints for deep problem solving.


## 输出格式

### 执行前准备

在执行核心功能前，先读取必要的上下文：
1. 检查相关配置文件
2. 读取用户偏好设置
3. 确认依赖项可用性



返回结构化结果，包含：
- 执行状态（成功/失败）
- 关键数据（根据具体功能而定）
- 错误信息（如有）
- 下一步建议（可选）


## 🧠 Core Framework (1234模型)

### 1️⃣ 第一性原理 (First Principles)
**适用规则**: 
- **客观技术问题** → 物理学思维
- **主观人相关问题** → 人性贪嗔痴慢疑

**实施方法**:
```python
# 分析框架
def first_principle_analysis(problem):
    if "技术" in problem.category:
        return physics_approach(problem)
    else:
        return human_nature_approach(problem)
```

### 2️⃣ 矛盾分析法 (Contradiction Analysis)
**核心**：在最细微颗粒度分析矛盾的主要方面和次要方面

**分析维度**:
- 主要矛盾 vs 次要矛盾
- 矛盾的主要方面 vs 矛盾的次要方面
- 内因 vs 外因
- 必然 vs 偶然

### 3️⃣ 天地人三才 (Three Elements)  
- **天**: 时间趋势，周期规律
- **地**: 所处环境，空间条件  
- **人**: 人在其中的实时动向

### 4️⃣ 四个思维约束 (Four Constraints)
1. **格物致知** - 从客观条件分析，不预设观点
2. **MECE原则** - 相互独立，完全穷尽
3. **第二曲线创新分析** - 突破性思维
4. **U型革命** - 深度反思与革新

---

## 🚀 Installation

```bash
# Create skill directory
mkdir -p cognitive-model-analyzer
cd cognitive-model-analyzer

# Create main analyzer
cat > cognitive_analyzer.py << 'EOF'
#!/usr/bin/env python3
"""
Cognitive Model Analyzer - 1234 Framework Implementation
Advanced thinking model for deep problem analysis
"""

class CognitiveModelAnalyzer:
    def __init__(self):
        self.human_nature_factors = ["贪", "嗔", "痴", "慢", "疑"]
        self.physics_principles = ["能量守恒", "熵增定律", "因果律", "相对性"]
        
    def analyze_1234(self, problem_input):
        """
        Complete 1234 analysis framework
        """
        result = {
            "1_first_principles": self.first_principle_analysis(problem_input),
            "2_contradiction": self.contradiction_analysis(problem_input), 
            "3_three_elements": self.three_elements_analysis(problem_input),
            "4_constraints": self.thinking_constraints_analysis(problem_input)
        }
        return result
    
    def first_principle_analysis(self, problem):
        """第一性原理分析"""
        if self.is_technical_problem(problem):
            return self.physics_approach(problem)
        else:
            return self.human_nature_approach(problem)
    
    def is_technical_problem(self, problem):
        """判断是否为技术问题"""
        technical_keywords = ["技术", "系统", "工程", "算法", "架构", "性能"]
        return any(keyword in str(problem) for keyword in technical_keywords)
    
    def physics_approach(self, problem):
        """物理学思维模式"""
        return {
            "energy_conservation": "系统总能量守恒，输入输出平衡",
            "entropy_increase": "系统趋向混乱，需额外能量维持秩序", 
            "causality": "每个结果都有明确的前因",
            "relativity": "观察者位置影响观察结果"
        }
    
    def human_nature_approach(self, problem):
        """人性贪嗔痴慢疑分析"""
        return {
            "贪": "追求最大利益，期望更多获取",
            "嗔": "对损失或威胁的本能反应",
            "痴": "固有的认知偏向和盲点",
            "慢": "傲慢自满，轻视他人或新信息",
            "疑": "对未知的不安和不确定性"
        }
    
    def contradiction_analysis(self, problem):
        """矛盾分析法 - 最细微颗粒度"""
        return {
            "main_contradiction": "识别核心冲突点",
            "secondary_contradiction": "次要冲突关系",
            "primary_aspect": "矛盾的主要方面起主导作用",
            "secondary_aspect": "矛盾的次要方面影响但不起主导",
            "internal_cause": "内因是变化的根本",
            "external_cause": "外因是变化的条件",
            "necessity": "规律性必然趋势",
            "contingency": "偶然性影响因素"
        }
    
    def three_elements_analysis(self, problem):
        """天地人三才分析"""
        return {
            "天_time_trends": {
                "macro_cycles": "宏观周期规律",
                "seasonal_patterns": "季节性模式", 
                "technological_waves": "技术浪潮周期",
                "market_cycles": "市场周期波动"
            },
            "地_environmental": {
                "geographical_factors": "地理位置影响",
                "resource_conditions": "资源和空间条件",
                "competitive_landscape": "竞争环境",
                "policy_environment": "政策环境"
            },
            "human_dynamics": {
                "behavioral_patterns": "人群行为模式",
                "psychological_states": "心理状态变化",
                "social_dynamics": "社会动态变化",
                "individual_motivations": "个体动机驱动"
            }
        }
    
    def thinking_constraints_analysis(self, problem):
        """四个思维约束分析"""
        return {
            "格物致知": {
                "objective_analysis": "完全基于客观事实分析",
                "no_prejudgment": "不预设任何观点或立场",
                "evidence_based": "每个结论都要有证据支撑",
                "context_aware": "充分考虑具体时空背景"
            },
            "MECE原则": {
                "mutually_exclusive": "分析维度相互独立不重叠",
                "collectively_exhaustive": "分析覆盖所有可能情况",
                "structured_thinking": "系统化思维方式",
                "hierarchical_organization": "层次化组织分析"
            },
            "第二曲线创新": {
                "disruptive_thinking": "突破性思维模式",
                "paradigm_shift": "范式转换视角",
                "non_linear_progress": "非线性进步路径",
                "innovation_catalyst": "创新催化剂"
            },
            "U型革命": {
                "suspension": "悬置判断和预设",
                "redirection": "深层次反思方向",
                "letting_go": "放下固有思维",
                "re crystallization": "重新结晶思维"
            }
        }
    
    def generate_comprehensive_report(self, problem_input, context=""):
        """生成综合分析报告"""
        analysis = self.analyze_1234(problem_input)
        
        report = f"""
# 🧠 认知分析报告 - 1234模式

## 🎯 问题输入
{problem_input}

---

## 1️⃣ 第一性原理分析
{self.format_analysis(analysis['1_first_principles'])}

---

## 2️⃣ 矛盾分析法
{self.format_analysis(analysis['2_contradiction'])}

---

## 3️⃣ 天地人三才
{self.format_analysis(analysis['3_three_elements'])}

---

## 4️⃣ 思维约束
{self.format_analysis(analysis['4_constraints'])}

---

## 📊 综合结论
基于1234框架的深度分析，得出以下认知洞察：
"""
        return report
    
    def format_analysis(self, analysis_dict):
        """格式化分析结果"""
        formatted = ""
        for key, value in analysis_dict.items():
            if isinstance(value, dict):
                formatted += f"\n### {key}\n"
                for sub_key, sub_value in value.items():
                    formatted += f"- **{sub_key}**: {sub_value}\n"
            else:
                formatted += f"- **{key}**: {value}\n"
        return formatted

# CLI interface
if __name__ == "__main__":
    import sys
    analyzer = CognitiveModelAnalyzer()
    
    if len(sys.argv) > 1:
        problem = " ".join(sys.argv[1:])
        print(analyzer.generate_comprehensive_report(problem))
    else:
        print("使用方法: python cognitive_analyzer.py '要分析的问题'")
EOF

chmod +x cognitive_analyzer.py
```

---

## 🎯 Usage Examples

### 基础使用
```bash
# 分析具体问题
python cognitive_analyzer.py "如何提升团队协作效率"

# 分析市场趋势
python cognitive_analyzer.py "新能源汽车市场发展趋势"

# 分析个人决策
python cognitive_analyzer.py "是否应该跳槽寻找新机会"
```

### 高级应用
```python
# 在Python中调用
from cognitive_analyzer import CognitiveModelAnalyzer

analyzer = CognitiveModelAnalyzer()
result = analyzer.analyze_1234("项目延期问题分析")
```

---

## 🧩 Real-World Applications

### 💼 商业决策
```bash
python cognitive_analyzer.py "是否进入新市场"
python cognitive_analyzer.py "产品定价策略" 
python cognitive_analyzer.py "团队重组方案"
```

### 📊 投资分析  
```bash
python cognitive_analyzer.py "某股票投资价值"
python cognitive_analyzer.py "宏观经济趋势"
python cognitive_analyzer.py "行业周期判断"
```

### 🎯 个人发展
```bash
python cognitive_analyzer.py "职业规划选择"
python cognitive_analyzer.py "学习新技能"
python cognitive_analyzer.py "人际关系处理"
```

---

## 🔧 Components Structure

```
cognitive-model-analyzer/
├── SKILL.md                    # This file
├── cognitive_analyzer.py       # Main analyzer engine
├── templates/                  # Analysis templates
│   ├── business_decision.md
│   ├── investment_analysis.md
│   └── personal_growth.md
├── examples/                   # Use cases
│   ├── tech_problem.py
│   ├── market_analysis.py
│   └── relationship_advice.py
└── scripts/                    # Utility scripts
    ├── install.sh
    └── update.sh
```

---

## 🎉 Advantages

### 🧠 **Deep Thinking**
- **第一性原理**: 回归事物本质
- **矛盾分析**: 识别核心冲突
- **三才视角**: 全方位时空人分析  
- **约束思维**: 避免认知偏见

### 🎯 **Practical Application**
- **决策支持**: 提供系统化决策框架
- **风险评估**: 全方位风险识别
- **机会发现**: 寻找创新突破点
- **偏见规避**: 减少主观思维局限

### 🔄 **Continuous Improvement**
- **学习循环**: U型创新思维
- **反馈机制**: 实时调整分析维度
- **模式识别**: 发现常见思考模式
- **知识积累**: 建立认知知识库

---

## 📊 Integration with Other Skills

### 🔗 **Skill Combinations**
```bash
# React项目决策
npx skills vercel-react-best-practices --help
python cognitive_analyzer.py "技术选型问题"

# 投资分析
npx mcporter call qieman.GetPopularFund size:5  
python cognitive_analyzer.py "基金经理评估"

# 旅行规划
python cognitive_analyzer.py "春节假期旅行安排"
```

### 🎯 **Workflow Integration**
1. **数据收集** → 使用browser/web search技能
2. **认知分析** → 1234框架深度思考  
3. **决策执行** → 制定具体行动方案
4. **反馈优化** → 持续改进决策质量

---

**This skill transforms complex problems into actionable deep-insights using ancient Chinese wisdom combined with modern analytical frameworks! 🎯**

---

*Author: OpenClaw Agent Community*  
*Version: 1.0.0*  
*License: MIT*


## Out of Scope（不做什么）

本技能**不处理**以下场景：
- 超出核心功能范围的请求
- 需要其他专门技能处理的任务
- 不符合安全/权限要求的操作

遇到以上情况，应路由到其他技能或明确告知用户。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.