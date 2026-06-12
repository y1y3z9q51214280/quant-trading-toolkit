"""
数据下载工具
从各种数据源下载历史数据
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from loguru import logger
from typing import List, Optional
import os


class DataDownloader:
    """数据下载器"""
    
    def __init__(self, cache_dir: str = "data/raw"):
        """
        初始化下载器
        
        Args:
            cache_dir: 数据缓存目录
        """
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
        logger.info(f"数据下载器初始化，缓存目录: {cache_dir}")
    
    def download_yahoo(self, 
                      symbols: List[str], 
                      start_date: str, 
                      end_date: Optional[str] = None) -> Dict[str, pd.DataFrame]:
        """
        从Yahoo Finance下载数据
        
        Args:
            symbols: 股票代码列表
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)，默认为今天
            
        Returns:
            字典，key为股票代码，value为DataFrame
        """
        if end_date is None:
            end_date = datetime.now().strftime("%Y-%m-%d")
        
        logger.info(f"开始下载数据: {symbols}, 时间范围: {start_date} ~ {end_date}")
        
        data_dict = {}
        for symbol in symbols:
            try:
                logger.debug(f"下载 {symbol}...")
                ticker = yf.Ticker(symbol)
                df = ticker.history(start=start_date, end=end_date)
                
                if df.empty:
                    logger.warning(f"{symbol} 无数据")
                    continue
                
                # 保存到缓存
                cache_path = os.path.join(self.cache_dir, f"{symbol}.parquet")
                df.to_parquet(cache_path)
                logger.info(f"{symbol} 数据已保存: {cache_path}")
                
                data_dict[symbol] = df
                
            except Exception as e:
                logger.error(f"下载 {symbol} 失败: {e}")
        
        logger.info(f"下载完成，成功: {len(data_dict)}/{len(symbols)}")
        return data_dict
    
    def load_from_cache(self, symbol: str) -> Optional[pd.DataFrame]:
        """
        从缓存加载数据
        
        Args:
            symbol: 股票代码
            
        Returns:
            DataFrame或None
        """
        cache_path = os.path.join(self.cache_dir, f"{symbol}.parquet")
        
        if not os.path.exists(cache_path):
            logger.warning(f"缓存文件不存在: {cache_path}")
            return None
        
        try:
            df = pd.read_parquet(cache_path)
            logger.info(f"从缓存加载 {symbol}: {len(df)} 行")
            return df
        except Exception as e:
            logger.error(f"加载缓存失败: {e}")
            return None


# 使用示例
if __name__ == "__main__":
    # 初始化下载器
    downloader = DataDownloader()
    
    # 下载数据
    symbols = ["AAPL", "GOOGL", "MSFT"]
    data = downloader.download_yahoo(
        symbols=symbols,
        start_date="2023-01-01",
        end_date="2024-01-01"
    )
    
    # 打印数据信息
    for symbol, df in data.items():
        print(f"\n{symbol}:")
        print(df.head())
        print(f"形状: {df.shape}")
