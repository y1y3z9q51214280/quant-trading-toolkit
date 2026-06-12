"""
量化交易工具箱 - 主程序入口
"""

import argparse
import yaml
from loguru import logger
from strategies.mean_reversion.dual_ma import DualMovingAverageStrategy
from scripts.backtest_engine import BacktestEngine
from scripts.data_downloader import DataDownloader


def load_config(config_path: str = "config/config.yaml") -> dict:
    """
    加载配置文件
    
    Args:
        config_path: 配置文件路径
        
    Returns:
        配置字典
    """
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        logger.info(f"配置文件加载成功: {config_path}")
        return config
    except Exception as e:
        logger.error(f"加载配置文件失败: {e}")
        raise


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="量化交易工具箱")
    parser.add_argument('--config', type=str, default='config/config.yaml', help='配置文件路径')
    parser.add_argument('--mode', type=str, default='backtest', choices=['backtest', 'download'], help='运行模式')
    args = parser.parse_args()
    
    # 加载配置
    config = load_config(args.config)
    
    if args.mode == 'download':
        # 下载数据模式
        logger.info("开始下载数据...")
        downloader = DataDownloader()
        data_config = config['DATA_SOURCE']
        data = downloader.download_yahoo(
            symbols=data_config['symbols'],
            start_date=data_config['start_date'],
            end_date=data_config['end_date']
        )
        logger.info(f"数据下载完成，共 {len(data)} 个标的")
        
    elif args.mode == 'backtest':
        # 回测模式
        logger.info("开始回测...")
        
        # 创建策略
        strategy_config = config['STRATEGY']
        if strategy_config['name'] == 'dual_ma':
            strategy = DualMovingAverageStrategy(params=strategy_config['params'])
        else:
            raise ValueError(f"未知策略: {strategy_config['name']}")
        
        # 加载数据（示例）
        logger.info("加载数据...")
        downloader = DataDownloader()
        symbol = config['DATA_SOURCE']['symbols'][0]  # 先回测第一个标的
        data = downloader.load_from_cache(symbol)
        
        if data is None:
            logger.warning(f"缓存中没有 {symbol} 的数据，开始下载...")
            data = downloader.download_yahoo(
                symbols=[symbol],
                start_date=config['DATA_SOURCE']['start_date'],
                end_date=config['DATA_SOURCE']['end_date']
            )[symbol]
        
        # 运行回测
        backtest_config = config['BACKTEST']
        engine = BacktestEngine(
            initial_capital=backtest_config['initial_capital'],
            commission=backtest_config['commission'],
            slippage=backtest_config['slippage']
        )
        
        result = engine.run(strategy, data)
        
        # 输出结果
        print("\n" + "="*50)
        print("回测结果")
        print("="*50)
        print(f"策略: {result['strategy']}")
        print(f"初始资金: ${result['initial_capital']:,.2f}")
        print(f"最终价值: ${result['final_value']:,.2f}")
        print(f"总收益率: {result['total_return']:.2%}")
        print(f"夏普比率: {result['sharpe_ratio']:.2f}")
        print(f"最大回撤: {result['max_drawdown']:.2%}")
        print(f"胜率: {result['win_rate']:.2%}")
        print(f"交易次数: {result['num_trades']}")
        print("="*50 + "\n")
        
        logger.info("回测完成！")


if __name__ == "__main__":
    main()
