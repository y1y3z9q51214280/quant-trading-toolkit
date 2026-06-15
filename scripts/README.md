# 量化交易脚本合集

本目录包含三种短线战法的自动化分析脚本：

## 1. 回马枪战法 (Huimaqiang)
**文件**: `huimaqiang_tdx_formula.txt`, `../stock_monitor/analyze_huimaqiang.ps1`
**核心**: 首板→断板→缩量回踩→再次放量拉升
**信号**: 回踩不破首板低点，量能缩至首板1/4，买入等待回马枪

## 2. 一进二战法 (Yijiner)
**文件**: `yijiner_tdx_formula.txt`, `../stock_monitor/analyze_yijiner.ps1`
**核心**: 首板→放量试盘→次日二板接力
**信号**: 首板放量（3倍量）、次日突破、均线多头

## 3. 平台突破战法 (Pingtai)
**文件**: `pingtai_tdx_formula.txt`, `../stock_monitor/analyze_pingtai.ps1`
**核心**: 不创新低 + 突破前高 + 放量确认
**信号**: 平台整理5-10天，低点抬高，放量突破平台高点

---

## 监控任务

| 任务名称 | Cron表达式 | 说明 |
|---------|-----------|------|
| 回马枪盘中监控 | `*/30 9-14 * * 1-5` | 每30分钟扫描 |
| 一进二盘中监控 | `*/30 9-14 * * 1-5` | 每30分钟扫描 |
| 平台突破盘中监控 | `*/30 9-14 * * 1-5` | 每30分钟扫描 |
| 回马枪盘前提醒 | `0 8 * * 1-5` | 开盘前推送 |
| 一进二盘前提醒 | `0 8 * * 1-5` | 开盘前推送 |

**推送渠道**: 微信 (wechat-access → 2015931183)

---

## 数据来源

所有战法脚本依赖 `web_fetch` 工具获取东方财富API数据：
- 涨停列表: `https://push2.eastmoney.com/api/qt/clist/get`
- K线数据: `https://push2his.eastmoney.com/api/qt/stock/kline/get`

注意：由于 Windows Schannel TLS 限制，本地 PowerShell 脚本无法直连API，必须通过 `web_fetch` 工具获取数据。
