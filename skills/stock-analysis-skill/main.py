#!/usr/bin/env python3
"""
股票分析技能主入口
"""

import sys
import argparse
from stock_analyzer import StockAnalyzer, analyze_stock

def setup_argparse():
    """设置命令行参数"""
    parser = argparse.ArgumentParser(
        description='股票分析系统 - 智股助手',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s 000001                # 分析平安银行
  %(prog)s AAPL --market US      # 分析苹果股票
  %(prog)s 09988 --market H      # 分析阿里巴巴港股
  %(prog)s 贵州茅台 --basic       # 仅显示基本信息
  %(prog)s 五粮液 --report       # 生成详细报告
        """
    )
    
    parser.add_argument('stock', help='股票代码或名称')
    parser.add_argument('--market', '-m', default='A', 
                       choices=['A', 'H', 'US'],
                       help='市场类型: A=A股, H=港股, US=美股')
    parser.add_argument('--period', '-p', default='3mo',
                       help='分析周期: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, max')
    parser.add_argument('--basic', '-b', action='store_true',
                       help='仅显示基本信息')
    parser.add_argument('--technical', '-t', action='store_true',
                       help='显示技术指标')
    parser.add_argument('--risk', '-r', action='store_true',
                       help='显示风险评估')
    parser.add_argument('--report', action='store_true',
                       help='生成完整报告')
    parser.add_argument('--output', '-o', 
                       choices=['text', 'json', 'markdown', 'feishu'],
                       default='text',
                       help='输出格式')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='详细输出')
    
    return parser

def main():
    """主函数"""
    parser = setup_argparse()
    args = parser.parse_args()
    
    print(f"🔍 开始分析股票: {args.stock} [{args.market}市场]")
    print(f"📅 分析周期: {args.period}")
    print("-" * 50)
    
    try:
        # 初始化分析器
        analyzer = StockAnalyzer(args.stock, args.market)
        
        # 根据参数执行相应分析
        if args.basic:
            info = analyzer.get_basic_info()
            print("\n📋 股票基本信息:")
            for key, value in info.items():
                print(f"  {key}: {value}")
                
        elif args.technical:
            df = analyzer.fetch_data(period=args.period)
            if df is not None:
                df_with_indicators = analyzer.calculate_technical_indicators()
                print("\n📊 技术指标 (最新数据):")
                last_row = df_with_indicators.iloc[-1]
                indicators = {
                    '收盘价': f"{last_row['Close']:.2f}",
                    'MA5日均线': f"{last_row['MA5']:.2f}" if not pd.isna(last_row['MA5']) else 'N/A',
                    'MA20日均线': f"{last_row['MA20']:.2f}" if not pd.isna(last_row['MA20']) else 'N/A',
                    'RSI': f"{last_row['RSI']:.2f}" if not pd.isna(last_row['RSI']) else 'N/A',
                    'MACD': f"{last_row['MACD']:.4f}",
                    '布林上轨': f"{last_row['BB_upper']:.2f}" if not pd.isna(last_row['BB_upper']) else 'N/A',
                    '布林中轨': f"{last_row['BB_middle']:.2f}" if not pd.isna(last_row['BB_middle']) else 'N/A',
                    '布林下轨': f"{last_row['BB_lower']:.2f}" if not pd.isna(last_row['BB_lower']) else 'N/A'
                }
                for key, value in indicators.items():
                    print(f"  {key}: {value}")
                    
        elif args.risk:
            risk = analyzer.risk_assessment()
            print("\n⚠️ 风险评估:")
            for key, value in risk.items():
                print(f"  {key}: {value}")
                
        elif args.report or (not args.basic and not args.technical and not args.risk):
            # 默认生成完整报告
            report = analyzer.generate_report()
            print(report)
            
            if args.output == 'json':
                import json
                print("\n📁 JSON格式数据:")
                data = {
                    'basic_info': analyzer.get_basic_info(),
                    'trend_analysis': analyzer.analyze_trend(),
                    'risk_assessment': analyzer.risk_assessment()
                }
                print(json.dumps(data, ensure_ascii=False, indent=2))
                
        print("-" * 50)
        print("✅ 分析完成!")
        
    except Exception as e:
        print(f"❌ 分析过程中出现错误: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()