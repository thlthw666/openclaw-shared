# Stock Analysis Skill Reference

## Environment
- `SILICONFLOW_API_KEY` or `SILICON_API_KEY` must be set for full online analysis using SiliconFlow API (recommended).
- Alternatively, `GEMINI_API_KEY` or `GOOGLE_API_KEY` can be used for Gemini API version.
- Tushare MCP is optional but recommended for richer data.
- Never store API keys in files or commit them to Git.

## Primary Commands

### SiliconFlow API Version (Recommended)
```bash
python3 stock_analyzer_siliconflow.py -c "<公司名, 代码>"
```

### Gemini API Version (Alternative)
```bash
python3 src/stock_analyzer.py -c "<公司名, 代码>"
```

## Output
- HTML report generated in current directory:
  - `<公司名>_分析报告_YYYYMMDD.html`

## SiliconFlow API Features
- Model: DeepSeek Chat (default, high-performance Chinese model)
- Endpoint: https://api.siliconflow.cn/v1/chat/completions
- Advantages: Better Chinese understanding, cost-effective, stable service
- Rate limiting: Built-in retry mechanism with configurable attempts

## Mermaid Rendering
- Mermaid blocks must be in the final HTML as:
  ```html
  <div class="mermaid">graph TD ...</div>
  ```
- The report template loads Mermaid:
  - Preferred: embedded script in HTML
  - Fallback: CDN (requires internet)

## Common Issues
- **Charts missing**: placeholders not replaced or images not embedded.
- **Mermaid not rendering**: no Mermaid script or blocks were escaped.
- **SiliconFlow API errors**: check API key validity and network connectivity.
- **Model availability**: SiliconFlow supports multiple models, default is deepseek-chat.

## API Comparison
| Feature | SiliconFlow | Gemini |
|---------|-------------|---------|
| Cost | More cost-effective | Higher cost |
| Chinese Support | Excellent | Good |
| Speed | Fast | Moderate |
| Reliability | High in China | Global service |
| Rate Limits | Generous | Stricter |
