# 生图规则

## 信号触发条件
涉及生成图片的任务。

## 硬约束
- 生图前必须 session_status 检查 context；>60% 先 flush 再生图。
- 生图脚本禁止把 base64 打印到 stdout，只返回 saved_path + 文件大小。
- 单次生图完成后立即写 daily notes flush，不堆积。
- 生图重试上限 2 次，超过直接报告失败原因。
- 多轮生图（>3张）优先 spawn 子代理执行，主代理只做验收。
- 图片发送路径必须在 /tmp/openclaw/ 下。
- 人物类图片默认中国人外貌（East Asian features），除非用户另有要求。
