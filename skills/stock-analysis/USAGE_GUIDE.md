# 股票分析技能使用指南

## 🎯 使用方法

### 🚀 **基础用法**
```bash
python3 stock_analyzer_siliconflow.py -c "公司名, 股票代码"

# 示例:
python3 stock_analyzer_siliconflow.py -c "贵州茅台, 600519"
python3 stock_analyzer_siliconflow.py -c "比亚迪, 002594"

### 🚀 **多MCP集成用法（推荐）**
```bash
python3 stock_analyzer_multi_mcp_v2.py "公司名, 股票代码"

# 示例:
python3 stock_analyzer_multi_mcp_v2.py "老板电器,002508"
```

## 📊 功能对比

| 功能 | 基础版 | 多MCP集成版 |
|------|----------|------------|
| **数据源** | 单一API | 5个MCP服务器 |
| **研报搜索** | ❌ | ✅ 🆕️ |
| **基金经理** | ❌ | ✅ 🏦️ |
| **实时数据** | ❌ | ✅ 🌐 |
| **分析质量** | 基础 | 🏆️ |
| **可靠性** | 中等 | 🏆️ |
| **分析速度** | 较慢 | ⚡️ |

## 🎯 核心功能详解

### 📚 Research-MCP功能
- **搜索研报**: 
```bash
npx mcporter call research-mcp.search_reports keywords:"002508" org_names:["中信证券","华泰证券"]
```

- **获取研报内容**:
```bash
npx mcporter call research-mcp.get_report_content doc_id:5138109
```

### 🏛️ Qieman-MCP功能
- **基金查询**:
```bash
npx mcporter call qieman.BatchGetFundsHolding fundCodes:"['110011']"
```

- **业绩分析**:
```bash
npx mcporter call qieman.GetBatchFundPerformance fundCodes:"['110011']"
```

### 🌐 Tavily-MCP功能
- **实时搜索**:
```bash
npx mcporter call tavily-mcp.tavily-search query:"老板电器" max_results:5 topic:"news"
```

- **内容提取**:
```bash
npx mcporter call tavily-mcp.tavily-extract urls:"https://finance.sina.com.cn" 
```

## 🔧 故障排除

### ⚡️ API连接问题
```bash
# 检查API密钥
echo $SILICONFLOW_API_KEY

# 测试API连接
curl -X POST https://api.siliconflow.cn/v1/chat/completions \
  -H "Authorization: Bearer $SILICONFLOW_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"deepseek","messages":[{"role":"user","content":"测试连接"}],"temperature":0.7}'
```

### ⚠️ MCP服务不可用
```bash
# 检查MCP状态
npx mcporter list

# 重启MCP服务
npx mcporter daemon restart

# 重新加载配置
npx mcporter config reload
```

## 📊 报告说明

### 📄 **HTML报告结构**
- **概览**: 公司名称和股票基本指标
- **MCP状态**: 各数据源获取状态
- **核心数据**: 关键财务指标和估值数据
- **分析内容**: AI整合的深度分析
- **投资建议**: 明确的评级和操作策略

### 📋 **分析框架** - ✅ 已验证
- **第一步**: 业务增长周期分析
- **第二步**: 业务分析  
- **第三步**: 护城河分析
- **第四步**: 长期潜力
- **第五步**: 长期潜力
- **第六步**: 风险因素
- **第七步**: 估值分析

## 🚀 **最佳实践**

### 🎯 **最优调用时序**
1. **先使用多MCP版本**: `stock_analyzer_multi_mcp_v2.py`
2. **备用单版本**: `stock_analyzer_simple.py`
3. **API故障时**: 使用离线模式

### 🔍 **数据质量保障**
- **多源验证**: 自动检查数据一致性
- **质量筛选**: 优先使用权威机构数据
- **实时更新**: 优先最新市场数据
- **本地缓存**: 提升执行效率

### 💡 **操作建议**
1. **验证依赖**: 确保MCP服务器正常运行
2. **检查网络**: 确保API连接稳定
3. **监控资源**: 注意执行时间和token使用
4. **保存报告**: 及时保存分析结果

## 🔍 **企业级应用**

### 🏢 团队协作
- **投资研究**: 团队共享研究报告和分析成果
- **投资决策**: 基于多源数据团队决策
- **风险管理**: 分散投资降低组合风险
- **知识积累**: 建立投资知识库

### 📈 **投资顾问服务**
- **客户服务**: 提供专业投资咨询服务
- **组合管理**: 网管客户投资组合
- **业绩跟踪**: 持续跟踪推荐表现
- **合规支持**: 确保合规要求

---

## 🔧 技术支持

### 📞 **技术团队支持**
- **系统诊断**: 快速定位技术问题
- **性能优化**: 分析执行效率和资源使用
- **功能定制**: 根据需求定制分析流程
- **升级支持**: 系统升级和新功能开发

### 📊 **数据接口**
- **API集成**: 接入更多数据源API
- **格式处理**: 支持多种数据格式解析
- **同步机制**: 数据同步和实时更新
- **缓存优化**: 数据访问性能优化

---

**🎯 股票分析技能已升级为多MCP集成版本！**  
**🚀 使用建议**: 优先调用多MCP版本以获得机构级分析质量！ 🏆️

---
*最后更新: 2026-02-11 02:02*  
*版本: v2.0 多MCP集成版*  
*状态**: 全面正常运行*  
*优先级**: 多MCP集成优先*  
*使用建议**: 推荐*