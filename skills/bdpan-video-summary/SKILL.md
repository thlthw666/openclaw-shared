---
description: Summarize Baidu Netdisk videos into readable text, structured notes,
  and Feishu-ready reports. Use when the user wants a Baidu Netdisk video, course,
  lecture, or shared link turned into a transcript or summary without keeping a persistent
  local video copy. Triggers on requests like “读百度网盘视频”, “总结网盘课程”, “把网盘视频转文字”, “从百度网盘分享链接生成文字稿”,
  or any task that requires Netdisk video transcription and summary delivery.
metadata: {}
name: bdpan-video-summary
---



# Baidu Netdisk Video Summary

Turn a Baidu Netdisk video or share link into:
- a transcript
- a structured summary
- a Feishu doc deliverable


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


## Workflow Decision Tree

1. **Identify source type**
   - Logged-in Netdisk path -> use `scripts/resolve_source.py --remote-path`
   - Share link -> use `scripts/resolve_source.py --share-url ... --pwd ...`

2. **Resolve metadata first**
   - Confirm the source contains at least one video candidate
   - If multiple videos are present, ask the user which file or whether to batch-process

3. **Choose processing mode**
   - Default: ephemeral processing only (stream or temp cache, then delete)
   - Never promise literal zero-byte local handling; define the guarantee as **no persistent local video copy**

4. **Run transcript pipeline**
   - Chinese-first path: prefer FunASR
   - Fallback path: faster-whisper
   - Only add WhisperX later when precise timestamps or diarization are required

5. **Deliver output**
   - Return quick summary in chat
   - Write full transcript + structured summary to Feishu doc for long outputs
   - If `run_pipeline.py` emits `delivery.feishu_plan`, treat that as the canonical one-shot delivery contract: do not stop at showing the plan unless the user explicitly asks for the plan itself
   - Default behavior for real delivery requests is: `run_pipeline.py` -> execute `delivery.feishu_plan.steps[]` immediately with `feishu_create_doc` / `feishu_update_doc` -> return `doc_url`

## Current MVP Status

This skill is no longer just a scaffold; the primary share-link path has been validated on a real user sample.

What is ready now:
- source metadata probing for share links
- `share_direct.py`: `share/verify -> tplconfig(sign,timestamp) -> share/streaming(m3u8)`
- `transcribe_share_segments.py`: full-video TS segment iteration without keeping a persistent local video copy
- `polish_transcript.py`: Chinese transcript correction with glossary support
- `run_pipeline.py`: unified output for raw transcript, polished transcript, summary, and Feishu-ready chunked markdown payloads
  - includes `delivery.create_markdown` + `delivery.append_chunks` so the caller can create a Feishu doc with the first chunk and append the rest in order
  - also emits `delivery.feishu_plan.steps[]`, a machine-consumable create+append action plan for Feishu doc delivery
  - delivery payload now carries `delivery.template_name` + `delivery.template_contract` so single-video output follows a fixed doc skeleton
  - default delivery style is now **summary + polished transcript only**; raw ASR is excluded from delivery unless explicitly enabled with `--include-raw-transcript`
  - supports `--delivery-style clean|audit`
    - `clean` (default): fixed user-facing template, no separate correction-notes section, transcript rendered as normal prose
    - `audit`: retains a readable `审校附录` section for review/debug use
  - `render_course_bundle.py`: combine multiple lesson result JSONs into one stable long-form delivery markdown / Feishu plan for `1-5课`、`6-9课` 这类合辑交付
  - `course_bundle_runner.py`: standard long-task runner for course bundles; can reuse existing lesson result JSONs or run selected share videos sequentially, writes a standard output directory (`source_meta.json` / `course_manifest.json` / `results/*.json` / `bundle_delivery.json` / `run_state.json`), and can emit milestone progress through the existing subagent progress runner

What is still being improved:
- stronger Chinese ASR options beyond the current CPU-friendly default
- a deeper content-layer split beyond `clean|audit` (for example, concise-summary vs full-transcript product modes)
- `apaas share transfer` remains a fallback research route, not the primary path

Current default quality baseline:
- the pipeline now exposes explicit quality presets
  - `--quality-preset balanced` (default): `small + beam_size=5`
  - `--quality-preset fast`: `tiny + beam_size=1`
- rationale: on the real user sample, `balanced` materially reduced ASR noise before the LLM polishing layer while remaining CPU-viable
- callers can still override with `--model` / `--beam-size` if they need custom runs beyond the built-in presets

## How to Use the Resources

### `scripts/resolve_source.py`
Use this first to inspect the input source and discover video files.

Examples:

```bash
python3 skills/bdpan-video-summary/scripts/resolve_source.py \
  --share-url "https://pan.baidu.com/s/1xxxxx" \
  --pwd abcd \
  --recursive
```

```bash
python3 skills/bdpan-video-summary/scripts/resolve_source.py \
  --remote-path "/apps/bdpan/my-course/lesson01.mp4"
```

Read `references/architecture.md` before changing the transport, ASR, or summary layers.

For final delivery structure changes, use these files together:
- `templates/delivery_contract.json` — canonical section order / title hierarchy / clean-audit boundary
- `scripts/delivery_template.py` — code path that consumes the contract
- `scripts/render_course_bundle.py` — long-task final doc renderer for course bundles
- `scripts/course_bundle_runner.py` — standard bundle runner that turns lesson outputs into a stable output directory + final bundle payload
- `scripts/run_delivery_template_smoke.py` — regression for the fixed delivery skeleton
- `scripts/run_course_bundle_runner_smoke.py` — regression for the standard bundle runner + progress integration

## One-Shot Feishu Delivery Rule

When the user wants the result delivered as a usable document, the skill should be treated as a full workflow, not just a content generator.

### Canonical behavior
1. Run `run_pipeline.py`
2. Inspect `delivery.feishu_plan.steps[]`
3. Execute the steps in order:
   - `feishu_create_doc` for the first chunk
   - `feishu_update_doc(mode=append)` for the remaining chunks
4. Return the resulting `doc_url`

For course folders / long bundles (`1-5课`, `6-9课`, etc.), prefer `course_bundle_runner.py` as the standard runner instead of hand-stitching ad-hoc shell steps. It standardizes output paths, supports result reuse/resume, and leaves the final Feishu delivery contract in one stable `bundle_delivery.json` / `run_state.json` pair.

### Important
- Do **not** stop at "here is the plan" unless the user explicitly asks to inspect the plan itself
- Default to `--delivery-style clean` unless the user asks for审校/纠错轨迹
- Keep `--include-raw-transcript` opt-in only
- For long outputs, trust the chunk order emitted by `run_pipeline.py`; do not re-split markdown ad hoc at the agent layer


## Out of Scope

本技能**不适用**于以下场景：
- 需要实时交互或人工判断的复杂决策
- 超出技能明确定义范围的任务
- 需要其他专用技能或工具的场景

遇到不适用场景时，应主动告知用户并推荐合适的替代方案。

## User-Learned Best Practices & Constraints

> **Auto-Generated Section**: This section is maintained by `skill-evolution-manager`. Do not edit manually.