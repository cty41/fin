"""
配置文件 - 系统设置
"""
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent

# 数据目录
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 股票清单缓存目录
STOCK_LIST_DIR = DATA_DIR / "stock_lists"
STOCK_LIST_DIR.mkdir(parents=True, exist_ok=True)

# A 股数据目录
A_SHARE_DIR = DATA_DIR / "a_share"
A_SHARE_FINANCIAL_DIR = A_SHARE_DIR / "financial_reports"
A_SHARE_ANNOUNCEMENT_DIR = A_SHARE_DIR / "announcements"

# 港股数据目录
HK_SHARE_DIR = DATA_DIR / "hk_share"
HK_SHARE_FINANCIAL_DIR = HK_SHARE_DIR / "financial_reports"
HK_SHARE_ANNOUNCEMENT_DIR = HK_SHARE_DIR / "announcements"

# 创建所有目录
for directory in [
    A_SHARE_FINANCIAL_DIR,
    A_SHARE_ANNOUNCEMENT_DIR,
    HK_SHARE_FINANCIAL_DIR,
    HK_SHARE_ANNOUNCEMENT_DIR,
]:
    directory.mkdir(parents=True, exist_ok=True)

# 日志配置
LOG_FORMAT = "{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
LOG_LEVEL = "INFO"

# 下载配置
DOWNLOAD_CONFIG = {
    "max_retries": 3,              # 最大重试次数
    "retry_delay": 2,              # 重试延迟（秒）
    "request_timeout": 30,         # 请求超时（秒）
    "concurrent_limit": 5,         # 并发限制
    "delay_between_requests": 1,   # 请求间隔（秒）
}

# 数据存储格式
STORAGE_FORMATS = ["parquet", "excel"]  # 同时保存两种格式

# 股票清单文件
A_SHARE_STOCK_LIST_FILE = STOCK_LIST_DIR / "a_share_stocks.parquet"
HK_SHARE_STOCK_LIST_FILE = STOCK_LIST_DIR / "hk_share_stocks.parquet"

# Tushare 配置
TUSHARE_TOKEN_FILE = PROJECT_ROOT / "config" / "tushare_token.txt"

# 日期格式
DATE_FORMAT = "%Y-%m-%d"
DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"
