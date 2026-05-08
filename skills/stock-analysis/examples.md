# Examples

## Full Analysis with SiliconFlow API (Recommended)
```bash
export SILICONFLOW_API_KEY="your_key"
python3 stock_analyzer_siliconflow.py -c "新华人寿, 601336.SH"
```

## Alternative Analysis with Gemini API
```bash
export GEMINI_API_KEY="your_key"
python3 src/stock_analyzer.py -c "新华人寿, 601336.SH"
```

## Analysis with Additional Resources
```bash
export SILICONFLOW_API_KEY="your_key"
python3 stock_analyzer_siliconflow.py -c "平安银行, 000001.SZ" -l "https://example.com/report.pdf" -o analysis.html
```

## Offline Fallback
If external API calls fail, the system will generate an offline summary and still produce the HTML report.

## Direct Skill Invocation
```
股票分析：贵州茅台, 600519
股票分析：宁德时代, 300750
股票分析：比亚迪, 002594
```

## Expected Output
- Professional stock analysis report based on 7-step framework
- HTML report with embedded charts and visualizations
- Chinese language optimized analysis using SiliconFlow's DeepSeek model
- Executive summary with investment recommendations
