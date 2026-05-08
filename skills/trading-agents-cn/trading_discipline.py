#!/usr/bin/env python3
"""
交易纪律检查模块
基于daily_stock_analysis的交易规则
"""

from typing import Dict, Tuple

class TradingDiscipline:
    """交易纪律和风险控制"""
    
    @staticmethod
    def check_deviation_rate(current_price: float, ma20: float) -> Dict:
        """
        检查乖离率（防止追高）
        
        Args:
            current_price: 当前价格
            ma20: 20日均线
            
        Returns:
            {
                'rate': 乖离率百分比,
                'status': '✅正常' / '⚠️注意' / '❌警告',
                'message': 提示信息
            }
        """
        if ma20 == 0:
            return {
                'rate': 0,
                'status': '⚠️',
                'message': '无法计算（MA20为0）'
            }
        
        deviation = ((current_price - ma20) / ma20) * 100
        
        if abs(deviation) <= 3:
            status = '✅'
            message = f'乖离率 {deviation:.2f}%，安全区间'
        elif abs(deviation) <= 5:
            status = '⚠️'
            message = f'乖离率 {deviation:.2f}%，注意风险'
        else:
            status = '❌'
            if deviation > 0:
                message = f'乖离率 {deviation:.2f}%，**严禁追高**'
            else:
                message = f'乖离率 {deviation:.2f}%，超跌注意反弹'
        
        return {
            'rate': deviation,
            'status': status,
            'message': message
        }
    
    @staticmethod
    def check_trend_alignment(ma5: float, ma10: float, ma20: float) -> Dict:
        """
        检查均线趋势排列
        
        Args:
            ma5: 5日均线
            ma10: 10日均线
            ma20: 20日均线
            
        Returns:
            {
                'alignment': '多头' / '空头' / '混乱',
                'status': '✅' / '⚠️' / '❌',
                'message': 提示信息
            }
        """
        if ma5 > ma10 > ma20:
            return {
                'alignment': '多头',
                'status': '✅',
                'message': 'MA5 > MA10 > MA20 多头排列，趋势向上'
            }
        elif ma5 < ma10 < ma20:
            return {
                'alignment': '空头',
                'status': '❌',
                'message': 'MA5 < MA10 < MA20 空头排列，趋势向下'
            }
        else:
            return {
                'alignment': '混乱',
                'status': '⚠️',
                'message': '均线排列混乱，等待趋势明朗'
            }
    
    @staticmethod
    def calculate_stop_loss(
        buy_price: float,
        support_price: float,
        atr: float = 0
    ) -> Tuple[float, str]:
        """
        计算止损价
        
        Args:
            buy_price: 买入价格
            support_price: 支撑位价格
            atr: 平均真实波幅（可选）
            
        Returns:
            (止损价, 说明)
        """
        # 方法1：支撑位下方3%
        support_stop = support_price * 0.97
        
        # 方法2：固定止损8%
        fixed_stop = buy_price * 0.92
        
        # 方法3：ATR止损（如果提供）
        atr_stop = buy_price - (atr * 2) if atr > 0 else 0
        
        # 取较高者（更宽松的止损）
        candidates = [support_stop, fixed_stop]
        if atr_stop > 0:
            candidates.append(atr_stop)
        
        stop_price = max(candidates)
        
        loss_percent = ((buy_price - stop_price) / buy_price) * 100
        
        explanation = f"止损价 ¥{stop_price:.2f} (跌破立即止损，最大亏损 {loss_percent:.1f}%)"
        
        return stop_price, explanation
    
    @staticmethod
    def calculate_target_price(
        buy_price: float,
        resistance_price: float,
        risk_reward_ratio: float = 2.0
    ) -> Tuple[float, str]:
        """
        计算目标价
        
        Args:
            buy_price: 买入价格
            resistance_price: 压力位价格
            risk_reward_ratio: 风险收益比（默认2:1）
            
        Returns:
            (目标价, 说明)
        """
        # 方法1：基于压力位
        resistance_target = resistance_price * 0.98  # 压力位下方2%
        
        # 方法2：基于风险收益比
        # 假设止损8%，则目标16%（2:1）
        risk_percent = 8
        reward_percent = risk_percent * risk_reward_ratio
        ratio_target = buy_price * (1 + reward_percent / 100)
        
        # 取两者中较保守的
        target = min(resistance_target, ratio_target)
        
        gain_percent = ((target - buy_price) / buy_price) * 100
        
        explanation = f"目标价 ¥{target:.2f} (预期收益 {gain_percent:.1f}%)"
        
        return target, explanation
    
    @staticmethod
    def generate_checklist(
        trend_check: Dict,
        deviation_check: Dict,
        volume_status: str,
        capital_flow: str
    ) -> str:
        """
        生成操作检查清单
        
        Args:
            trend_check: 趋势检查结果
            deviation_check: 乖离率检查结果
            volume_status: 成交量状态
            capital_flow: 资金流向
            
        Returns:
            格式化的检查清单文本
        """
        checklist = "✅ 操作检查清单:\n"
        
        # 趋势检查
        checklist += f"{trend_check['status']} 趋势: {trend_check['message']}\n"
        
        # 乖离率检查
        checklist += f"{deviation_check['status']} 乖离率: {deviation_check['message']}\n"
        
        # 成交量
        volume_icon = '✅' if '放量' in volume_status else '⚠️' if '缩量' in volume_status else '○'
        checklist += f"{volume_icon} 成交量: {volume_status}\n"
        
        # 资金流向
        capital_icon = '✅' if '流入' in capital_flow else '❌' if '流出' in capital_flow else '○'
        checklist += f"{capital_icon} 主力资金: {capital_flow}\n"
        
        return checklist
    
    @staticmethod
    def calculate_comprehensive_score(
        technical_score: int,
        fundamental_score: int,
        sentiment_score: int,
        risk_score: int,
        trend_check: Dict,
        deviation_check: Dict
    ) -> int:
        """
        计算综合评分（0-100）
        
        Args:
            technical_score: 技术面评分
            fundamental_score: 基本面评分
            sentiment_score: 情绪面评分
            risk_score: 风险评分
            trend_check: 趋势检查结果
            deviation_check: 乖离率检查结果
            
        Returns:
            综合评分（0-100）
        """
        # 基础分：各维度加权平均
        base_score = (
            technical_score * 0.3 +
            fundamental_score * 0.3 +
            sentiment_score * 0.2 +
            risk_score * 0.2
        )
        
        # 趋势奖惩
        if trend_check['alignment'] == '多头':
            base_score += 5
        elif trend_check['alignment'] == '空头':
            base_score -= 10
        else:
            base_score -= 5
        
        # 乖离率奖惩
        deviation_rate = abs(deviation_check['rate'])
        if deviation_rate <= 3:
            base_score += 5
        elif deviation_rate <= 5:
            base_score += 0
        else:
            base_score -= 10
        
        # 确保在0-100范围内
        final_score = max(0, min(100, int(base_score)))
        
        return final_score
    
    @staticmethod
    def get_rating_by_score(score: int) -> Tuple[str, str, str]:
        """
        根据评分获取评级
        
        Args:
            score: 综合评分
            
        Returns:
            (评级, 颜色emoji, 操作建议)
        """
        if score >= 80:
            return ('买入', '🟢', '积极买入，设好止损')
        elif score >= 65:
            return ('增持', '🟡', '可适当加仓，谨慎操作')
        elif score >= 50:
            return ('观望', '⚪', '观望为主，等待更好时机')
        elif score >= 35:
            return ('减持', '🟠', '考虑减仓，降低仓位')
        else:
            return ('卖出', '🔴', '建议卖出，规避风险')

# 使用示例
if __name__ == "__main__":
    discipline = TradingDiscipline()
    
    # 示例数据
    current_price = 1780
    ma5, ma10, ma20 = 1770, 1750, 1700
    support_price = 1700
    resistance_price = 1850
    
    # 检查乖离率
    dev_check = discipline.check_deviation_rate(current_price, ma20)
    print("乖离率检查:", dev_check)
    
    # 检查趋势
    trend_check = discipline.check_trend_alignment(ma5, ma10, ma20)
    print("趋势检查:", trend_check)
    
    # 计算止损价
    stop_price, stop_exp = discipline.calculate_stop_loss(current_price, support_price)
    print("止损价:", stop_exp)
    
    # 计算目标价
    target_price, target_exp = discipline.calculate_target_price(current_price, resistance_price)
    print("目标价:", target_exp)
    
    # 生成检查清单
    checklist = discipline.generate_checklist(
        trend_check, dev_check,
        "放量上涨", "净流入2.3亿"
    )
    print("\n" + checklist)
    
    # 计算综合评分
    score = discipline.calculate_comprehensive_score(
        75, 80, 65, 70,
        trend_check, dev_check
    )
    print(f"\n综合评分: {score}/100")
    
    rating, emoji, advice = discipline.get_rating_by_score(score)
    print(f"投资评级: {emoji} {rating}")
    print(f"操作建议: {advice}")
