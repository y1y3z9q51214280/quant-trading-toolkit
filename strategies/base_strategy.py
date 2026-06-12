"""
量化交易工具箱 - 策略基类
所有策略应继承此类
"""

from abc import ABC, abstractmethod
import pandas as pd
from loguru import logger
from typing import Dict, Optional


class BaseStrategy(ABC):
    """策略基类"""
    
    def __init__(self, name: str, params: Optional[Dict] = None):
        """
        初始化策略
        
        Args:
            name: 策略名称
            params: 策略参数
        """
        self.name = name
        self.params = params or {}
        self.position = 0  # 持仓：0=空仓, 1=持仓
        self.data = None
        logger.info(f"策略 {name} 初始化完成")
    
    @abstractmethod
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        生成交易信号
        
        Args:
            data: 包含OHLCV的DataFrame
            
        Returns:
            包含信号的DataFrame
        """
        pass
    
    @abstractmethod
    def calculate_position(self, signal: float) -> int:
        """
        计算目标仓位
        
        Args:
            signal: 交易信号
            
        Returns:
            目标仓位（0=空仓, 1=持仓）
        """
        pass
    
    def backtest(self, data: pd.DataFrame, initial_capital: float = 100000) -> Dict:
        """
        回测策略
        
        Args:
            data: 历史数据
            initial_capital: 初始资金
            
        Returns:
            回测结果字典
        """
        logger.info(f"开始回测策略: {self.name}")
        signals = self.generate_signals(data)
        
        # 简单回测逻辑（子类可重写）
        results = {
            'total_return': 0.0,
            'sharpe_ratio': 0.0,
            'max_drawdown': 0.0,
            'win_rate': 0.0
        }
        
        logger.info(f"回测完成: {self.name}")
        return results
    
    def __str__(self):
        return f"Strategy: {self.name}, Position: {self.position}"
