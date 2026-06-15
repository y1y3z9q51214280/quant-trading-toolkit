注意 - 该文件是配套回马枪战法分析脚本所需的数据获取脚本，由 cron 任务自动调用。cron 任务使用 web_fetch 获取数据，保存到本地后调用 analyze_huimaqiang.ps1 进行分析。

当前已有：
- analyze_huimaqiang.ps1 (PowerShell 分析脚本)
- huimaqiang_tdx_formula.txt (通达信选股公式)

Cron 回马枪监控任务已创建。
