"""
双均线策略 - 示例策略
当短期均线上穿长期均线时买入，下穿时卖出
"""

import pandas as pd
from typing import Dict, Optional
from .base_strategy import BaseStrategy
from loguru import logger


class DualMovingAverageStrategy(BaseStrategy):
    """双均线策略"""
    
    def __init__(self, params: Optional[Dict] = None):
        """
        初始化双均线策略
        
        默认参数:
            short_window: 短期均线窗口（默认20）
            long_window: 长期均线窗口（默认50）
        """
        default_params = {
            'short_window': 20,
            'long_window': 50
        }
        if params:
            default_params.update(params)
        
        super().__init__("双均线策略", default_params)
        logger.info(f"双均线策略参数: {self.params}")
    
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        生成交易信号
        
        Args:
            data: 包含'close'列的DataFrame
            
        Returns:
            添加'signal'列的DataFrame（1=买入, -1=卖出, 0=持有）
        """
        if 'close' not in data.columns:
            raise ValueError("数据必须包含'close'列")
        
        df = data.copy()
        
        # 计算均线
        short_window = self.params['short_window']
        long_window = self.params['long_window']
        
        df['ma_short'] = df['close'].rolling(window=short_window).mean()
        df['ma_long'] = df['close'].rolling(window=long_window).mean()
        
        # 生成信号
        df['signal'] = 0
        df.loc[df['ma_short'] > df['ma_long'], 'signal'] = 1   # 买入信号
        df.loc[df['ma_short'] < df['ma_long'], 'signal'] = -1  # 卖出信号
        
        # 计算持仓
        df['position'] = df['signal'].shift(1)  # 避免未来函数
        
        logger.debug(f"生成信号完成，数据长度: {len(df)}")
        return df
    
    def calculate_position(self, signal: float) -> int:
        """
        计算目标仓位
        
        Args:
            signal: 交易信号（1=买入, -1=卖出）
            
        Returns:
            目标仓位（0=空仓, 1=持仓）
        """
        if signal > 0:  # 买入信号
            return 1
        elif signal < 0:  # 卖出信号
            return 0
        else:  # 持有
            return self.position
