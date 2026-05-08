# bdpan-video-summary Architecture

## Goal
Build an MVP skill that converts a Baidu Netdisk video into a transcript and structured summary without keeping a persistent local video copy.

## Layered Design

### 1. Source Adapter
Input:
- Baidu Netdisk remote path
- Baidu share link + password

Output:
- normalized metadata
- list of video candidates
- a future media-read handle or short-lived direct URL

Current status:
- share-link metadata probing works via `resolve_source.py`
- remote-path probing is scaffolded through `bdpan ls --json`

### 2. Media Extraction
Responsibility:
- turn video bytes into standard audio for ASR

Preferred order:
1. stream or short-lived direct URL
2. ephemeral temp cache (`/tmp` or memory-backed tmpfs)
3. immediately delete after ASR

### 3. ASR
Preferred order:
1. FunASR for Chinese-heavy content
2. faster-whisper as fallback
3. WhisperX only for later precision upgrades

Current host reality:
- no GPU
- no ffmpeg CLI
- Python 3.12.3 available

Implication:
- prioritize CPU-friendly backends
- avoid assuming CUDA
- prefer libraries that can decode audio without a system ffmpeg binary when possible

### 4. Summary + Delivery
Output layers:
- short summary
- structured outline
- detailed transcript
- Feishu doc for long-form delivery

## Non-Negotiable Constraint
Do not keep a persistent local video copy.

Engineering interpretation:
- stream processing is ideal
- ephemeral temp caching is acceptable
- durable local storage is not

## Open Questions
1. What is the most stable way to get a readable media source from logged-in Netdisk files?
2. Can share-link flows expose a short-lived direct media URL without full file download?
3. Is FunASR practical enough on this CPU-only host for long course videos, or should faster-whisper be the default first?

## MVP Order
1. Resolve source metadata
2. Resolve/obtain media source
3. Transcribe one selected video
4. Summarize transcript
5. Write Feishu doc
