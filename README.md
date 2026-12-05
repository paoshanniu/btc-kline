# BTC/USDT 近两周日 K 线

一个单文件（零依赖）的比特币日线 K 线图页面，数据取自 Binance 现货 4H K 线聚合的 UTC+8 日线。

在线地址：https://paoshanniu.github.io/btc-kline/

## 内容

- 14 个交易日（2026-11-22 → 2026-12-05）开高低收 + 成交量
- MA5 / MA10 均线、42,000 插针低点标注、最后三日崩盘区高亮
- 桌面 / 手机自适应，鼠标悬停或手指拖动查看单日明细
- 单文件 `index.html`（数据已内联，可直接下载离线打开）

## 文件

| 文件 | 说明 |
| --- | --- |
| `index.html` | 最终单文件页面（发布用） |
| `fetch_data.py` | 从 Binance data-api 拉 4H K 线 → 聚合日线 → 生成 `data.js` |
| `template.html` | 页面模板（含 `/*__DATA__*/` 占位符） |
| `build.py` | 把 `data.js` 注入模板，产出 `index.html` |

## 复现

```bash
python fetch_data.py   # 更新数据
python build.py        # 重新打包成 index.html
```

> 数据仅作行情记录，不构成投资建议。
