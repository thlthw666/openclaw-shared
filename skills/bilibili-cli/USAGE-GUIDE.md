---
name: bilibili-analyzer
description: 基于 bilibili-cli 的视频分析、用户研究、内容总结技能集合
dependencies:
  - bilibili-cli
---

# Bilibili 分析技能集

利用 bilibili-cli 组合出的高级技能场景。

## 技能1：视频深度总结

**场景**：给定 BV 号，生成完整的视频总结报告

```bash
# 步骤1：获取视频基本信息
bili video BV1ABcsztEcY --json > /tmp/video_info.json

# 步骤2：获取字幕（用于总结）
bili video BV1ABcsztEcY --subtitle > /tmp/subtitle.txt

# 步骤3：获取 AI 摘要
bili video BV1ABcsztEcY --ai > /tmp/ai_summary.txt

# 步骤4：获取热门评论（了解观众反馈）
bili video BV1ABcsztEcY --comments > /tmp/comments.txt

# 步骤5：组合生成报告
# Agent 读取以上文件，生成综合分析报告
```

**输出示例**：
```markdown
# 视频分析报告：[视频标题]

## 基本信息
- UP主：XXX
- 播放量：XXX
- 时长：XXX

## 内容摘要
[基于字幕和AI摘要的综合总结]

## 观众反馈
[基于热门评论的观点分析]

## 相关推荐
[基于相关视频的扩展阅读]
```

## 技能2：UP主深度分析

**场景**：分析某个 UP 主的内容风格、发展趋势

```bash
# 步骤1：获取 UP 主信息
bili user 946974 --json > /tmp/user_profile.json

# 步骤2：获取最近视频列表
bili user-videos 946974 --max 50 --json > /tmp/user_videos.json

# 步骤3：分析视频数据
# Agent 分析：
# - 发布频率
# - 内容类型分布
# - 播放量趋势
# - 粉丝增长
```

**输出示例**：
```markdown
# UP主分析报告：[UP主名称]

## 基本数据
- 粉丝数：XXX
- 总播放量：XXX
- 视频数：XXX

## 内容分析
- 主要内容类型：[分类统计]
- 发布频率：平均每周X个视频
- 热门视频：[Top 5]

## 趋势分析
- 播放量趋势：[上升/稳定/下降]
- 内容演变：[风格变化分析]
```

## 技能3：热点追踪

**场景**：追踪 B 站热点，生成趋势报告

```bash
# 步骤1：获取热门视频
bili hot --max 20 --json > /tmp/hot_videos.json

# 步骤2：获取排行榜
bili rank --max 30 --json > /tmp/rank_videos.json

# 步骤3：分析热点话题
# Agent 分析：
# - 热门话题分类
# - UP主分布
# - 内容类型趋势
```

## 技能4：音频提取 + ASR 转录

**场景**：提取视频音频并转录为文字

```bash
# 步骤1：提取音频并分段（25秒/段，适合 ASR）
bili audio BV1ABcsztEcY -o /tmp/audio_output/

# 步骤2：使用 ASR 工具转录
# 输出：/tmp/audio_output/{title}/seg_000.wav, seg_001.wav, ...

# 步骤3：合并转录结果
# Agent 将所有分段转录结果合并成完整文本
```

## 技能5：内容搜索 + 批量分析

**场景**：搜索特定主题，批量分析相关视频

```bash
# 步骤1：搜索视频
bili search "人工智能" --type video --json > /tmp/search_results.json

# 步骤2：批量获取视频详情
# 遍历搜索结果，对每个视频执行：
for bvid in $(jq -r '.[].bvid' /tmp/search_results.json); do
  bili video $bvid --json >> /tmp/video_details.jsonl
done

# 步骤3：生成主题分析报告
```

## 技能6：与 crawler-search 配合

**场景**：结合 crawler-search 做跨平台内容分析

```bash
# 使用 crawler-search 的 bilibili adapter
node ~/.openclaw/skills/crawler-search/run_pipeline.mjs \
  --queries '[
    {"query":"https://www.bilibili.com/video/BV1ABcsztEcY"},
    {"query":"相关搜索词"}
  ]' \
  --mode deep

# crawler-search 会：
# 1. 识别 bilibili URL
# 2. 调用 bilibili-cli 获取详细信息
# 3. 结合其他数据源（微信、网页等）
# 4. 生成综合研究报告
```

## 登录配置

### 方法1：浏览器 Cookie（推荐）

bilibili-cli 会自动从以下浏览器提取 cookie：
- Chrome
- Firefox
- Edge
- Brave

**无需手动操作**，只要浏览器已登录 B 站即可。

### 方法2：QR 码登录

```bash
bili login
# 扫描终端显示的二维码
# 登录成功后 credential 保存到 ~/.bilibili-cli/credential.json
```

### 验证登录状态

```bash
bili status          # 快速检查
bili whoami          # 详细信息（等级、硬币、粉丝数）
```

## Agent 使用指南

### 基本模式

```javascript
// 在 Agent 中调用
const { exec } = require('child_process');

// 获取视频信息
exec('bili video BV1ABcsztEcY --json', (error, stdout) => {
  const videoInfo = JSON.parse(stdout);
  // 处理视频信息
});
```

### 与现有技能配合

1. **与 crawler-search 配合**：
   - crawler-search 识别 bilibili URL
   - 调用 bilibili-cli 获取详细信息
   - 结合其他数据源生成报告

2. **与 deep-research 配合**：
   - 使用 bilibili-cli 搜索相关视频
   - 提取字幕和评论
   - 作为研究素材输入 deep-research

3. **与 wechat-reader 配合**：
   - 分析 B 站 UP 主的微信公众号
   - 跨平台内容关联分析

## 错误处理

```bash
# 检查命令是否成功
bili video BV1ABcsztEcY && echo "成功" || echo "失败"

# 登录检查
if bili status; then
  bili like BV1ABcsztEcY
else
  echo "需要先登录：bili login"
fi
```

## 性能优化

1. **使用 --json 输出**：便于程序化处理
2. **批量操作时添加延时**：避免触发限流
3. **缓存结果**：相同视频不重复获取
4. **并发控制**：同时最多 3-5 个请求

## 示例：完整的视频分析流程

```bash
#!/bin/bash
# 视频深度分析脚本

BVID=$1
OUTPUT_DIR="/tmp/bili_analysis_${BVID}"
mkdir -p $OUTPUT_DIR

echo "📺 开始分析视频：$BVID"

# 1. 基本信息
echo "1/5 获取基本信息..."
bili video $BVID --json > $OUTPUT_DIR/info.json

# 2. 字幕
echo "2/5 获取字幕..."
bili video $BVID --subtitle > $OUTPUT_DIR/subtitle.txt 2>/dev/null || echo "无字幕"

# 3. AI 摘要
echo "3/5 获取 AI 摘要..."
bili video $BVID --ai > $OUTPUT_DIR/ai_summary.txt 2>/dev/null || echo "无 AI 摘要"

# 4. 评论
echo "4/5 获取评论..."
bili video $BVID --comments > $OUTPUT_DIR/comments.txt

# 5. 相关视频
echo "5/5 获取相关视频..."
bili video $BVID --related --json > $OUTPUT_DIR/related.json

echo "✅ 分析完成！结果保存在：$OUTPUT_DIR"
echo "现在可以让 Agent 读取这些文件生成报告"
```

## 总结

bilibili-cli 提供了完整的 B 站数据访问能力，可以组合出：
- 📊 视频深度分析
- 👤 UP 主研究
- 🔥 热点追踪
- 🎵 音频提取
- 🔍 内容搜索
- 🤝 跨平台分析

**关键优势**：
- CLI 工具，易于集成
- JSON 输出，便于程序化处理
- 官方支持 OpenClaw
- 功能丰富，覆盖主要场景
