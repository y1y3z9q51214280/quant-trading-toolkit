"""
回测引擎
用于回测交易策略
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from loguru import logger
from strategies.base_strategy import BaseStrategy


class BacktestEngine:
    """回测引擎"""
    
    def __init__(self, 
                 initial_capital: float = 100000,
                 commission: float = 0.001,
                 slippage: float = 0.001):
        """
        初始化回测引擎
        
        Args:
            initial_capital: 初始资金
            commission: 手续费率
            slippage: 滑点率
        """
        self.initial_capital = initial_capital
        self.commission = commission
        self.slippage = slippage
        self.capital = initial_capital
        self.position = 0  # 持仓数量
        self.trades = []    # 交易记录
        
        logger.info(f"回测引擎初始化: 初始资金={initial_capital}, 手续费={commission}, 滑点={slippage}")
    
    def run(self, strategy: BaseStrategy, data: pd.DataFrame) -> Dict:
        """
        运行回测
        
        Args:
            strategy: 策略实例
            data: 历史数据
            
        Returns:
            回测结果字典
        """
        logger.info(f"开始回测: {strategy.name}")
        
        # 生成信号
        signals = strategy.generate_signals(data)
        
        # 初始化结果列表
        results = []
        capital = self.initial_capital
        position = 0
        entry_price = 0
        
        for i in range(1, len(signals)):
            date = signals.index[i]
            price = signals['close'].iloc[i]
            signal = signals['signal'].iloc[i]
            
            # 买入
            if signal == 1 and position == 0:
                # 计算买入数量（全仓）
                shares = int(capital * (1 - self.commission) / (price * (1 + self.slippage)))
                cost = shares * price * (1 + self.slippage) * (1 + self.commission)
                
                if shares > 0 and cost <= capital:
                    position = shares
                    entry_price = price
                    capital -= cost
                    
                    self.trades.append({
                        'date': date,
                        'action': 'buy',
                        'price': price,
                        'shares': shares,
                        'cost': cost
                    })
                    
                    logger.debug(f"买入: {date}, 价格={price:.2f}, 数量={shares}, 成本={cost:.2f}")
            
            # 卖出
            elif signal == -1 and position > 0:
                revenue = position * price * (1 - self.slippage) * (1 - self.commission)
                profit = revenue - (position * entry_price)
                capital += revenue
                
                self.trades.append({
                    'date': date,
                    'action': 'sell',
                    'price': price,
                    'shares': position,
                    'revenue': revenue,
                    'profit': profit
                })
                
                logger.debug(f"卖出: {date}, 价格={price:.2f}, 数量={position}, 收入={revenue:.2f}, 利润={profit:.2f}")
                position = 0
            
            # 记录每日结果
            portfolio_value = capital + position * price
            results.append({
                'date': date,
                'price': price,
                'position': position,
                'capital': capital,
                'portfolio_value': portfolio_value,
                'return': (portfolio_value - self.initial_capital) / self.initial_capital
            })
        
        # 计算回测指标
        results_df = pd.DataFrame(results).set_index('date')
        
        total_return = (results_df['portfolio_value'].iloc[-1] - self.initial_capital) / self.initial_capital
        returns = results_df['portfolio_value'].pct_change().dropna()
        sharpe_ratio = returns.mean() / returns.std() * np.sqrt(252) if len(returns) > 0 else 0
        
        # 最大回撤
        cumulative = (1 + returns).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        max_drawdown = drawdown.min()
        
        # 胜率
        profits = [t['profit'] for t in self.trades if t['action'] == 'sell']
        win_rate = sum(1 for p in profits if p > 0) / len(profits) if profits else 0
        
        result = {
            'strategy': strategy.name,
            'initial_capital': self.initial_capital,
            'final_value': results_df['portfolio_value'].iloc[-1],
            'total_return': total_return,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'num_trades': len(self.trades) // 2,
            'trades': self.trades
        }
        
        logger.info(f"回测完成: {strategy.name}")
        logger.info(f"总收益率: {total_return:.2%}")
        logger.info(f"夏普比率: {sharpe_ratio:.2f}")
        logger.info(f"最大回撤: {max_drawdown:.2%}")
        logger.info(f"胜率: {win_rate:.2%}")
        logger.info(f"交易次数: {len(self.trades) // 2}")
        
        return result


# 使用示例
if __name__ == "__main__":
    from strategies.mean_reversion.dual_ma import DualMovingAverageStrategy
    
    # 创建策略
    strategy = DualMovingAverageStrategy(params={'short_window': 20, 'long_window': 50})
    
    # 加载数据（示例）
    import yfinance as yf
    data = yf.download("AAPL", start="2023-01-01", end="2024-01-01")
    
    # 运行回测
    engine = BacktestEngine(initial_capital=100000, commission=0.001)
    result = engine.run(strategy, data)
    
    print(f"\n回测结果:")
    print(f"策略: {result['strategy']}")
    print(f"初始资金: ${result['initial_capital']:,.2f}")
    print(f"最终价值: ${result['final_value']:,.2f}")
    print(f"总收益率: {result['total_return']:.2%}")
    print(f"夏普比率: {result['sharpe_ratio']:.2f}")
    print(f"最大回撤: {result['max_drawdown']:.2%}")
    print(f"胜率: {result['win_rate']:.2%}")
    print(f"交易次数: {result['num_trades']}")
