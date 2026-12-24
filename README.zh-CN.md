# COT 指数（COT index）

[English](README.md) · **简体中文**

黄金等 40 个期货市场的 COT 指数（0–100），根据美国商品期货交易委员会（CFTC）的持仓报告（Commitments of Traders）计算。新报告发布后由 GitHub Actions 自动更新。历史数据提供 CSV 和 JSON，最早的市场从 1992 年 10 月开始；计算代码只有一个 Python 文件，无需安装第三方库。

**在我们的检验中，极端读数不是有效信号。** 我们逐一检验了 8 个外汇期货：从 1995 年 10 月第一次算起，它们各自的商业持仓指数共 502 次进入极端区间（0–10 或 90–100）。13 周后，货币走势符合预期方向（90–100 后上涨，0–10 后下跌）的占 48.0%；随机选取日期作对照，为 50.0%。黄金未做检验。[查看检验](#极端读数能预示反转吗)

## 黄金

<!-- gold:start -->
从 2026 年 12 月 16 日起，CFTC 持仓报告由一周一份改为[一周两份](https://www.cftc.gov/PressRoom/PressReleases/9336-26)，分别是周一和周三的持仓，两天后公布。

**黄金（截至 2026 年 12 月 21 日）：52 周 COT 指数为 18.6（范围 0–100）。** 大型投机者净多头 169,813 手，净持仓较 2026 年 12 月 16 日增加 1,256 手。近 52 周净持仓最低点在 2026 年 12 月 1 日，最高点在 2026 年 1 月 13 日。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/gold-zh-dark.svg">
  <img src="charts/gold-zh-light.svg" width="720" alt="黄金：大型投机者净持仓与 52 周 COT 指数，近三年">
</picture>
<!-- gold:end -->

## 在 Claude 或 Codex 中使用

[`skills/cot-index`](skills/cot-index/SKILL.md) 是一个 AI 助手技能（skill）。安装后直接问“黄金的 COT 指数是多少？”，助手会读取本仓库的最新数据，给出数值和报告日期，而不是凭记忆回答。它不提供买卖建议。

- **Claude Code 和 Codex**（需要 Node.js）：`npx skills add FibAlgo/cot-index`。加上 `-g`，所有项目都能使用。
- **Codex**（不用 Node.js）：输入 `$skill-installer https://github.com/FibAlgo/cot-index/tree/main/skills/cot-index`
- **Claude Code**（不用 Node.js）：把 [`SKILL.md`](skills/cot-index/SKILL.md) 保存为 `~/.claude/skills/cot-index/SKILL.md`

## 按周计算，不按报告份数

自 2026 年 12 月 16 日起，CFTC 的持仓报告从每周一份改为[每周两份](https://www.cftc.gov/PressRoom/PressReleases/9336-26)。如果代码把“最近 52 份报告”当作一年，实际窗口会逐渐缩短到半年：

| 报告 | 最近 52 份报告覆盖的天数 |
|---|---:|
| 2026 年 12 月 8 日 | 357 天 |
| 2027 年 1 月 27 日 | 316 天 |
| 2027 年 3 月 31 日 | 253 天 |
| 2027 年 6 月 14 日 | 182 天 |

未来日期按 CFTC 的[暂定发布日程](https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm)推算。`cot_index()` 按日历计算：不管有多少份报告，52 周就是 52 周。

## 使用数据

| 文件 | 内容 |
|---|---|
| [`data/latest.csv`](data/latest.csv)、[`data/latest.json`](data/latest.json) | 40 个市场的最新一份报告 |
| `data/history/gold.csv`、`data/history/gold.json` 等 | 单个市场的全部报告：多头、空头、净持仓，以及 26、52、156 周指数 |

```python
import pandas as pd

url = "https://raw.githubusercontent.com/FibAlgo/cot-index/main/data/history/gold.csv"
gold = pd.read_csv(url, index_col="date", parse_dates=True)
print(gold["spec_index_52w"].tail())
```

`spec` 是大型投机者（非商业持仓），`comm` 是商业持仓，`small` 是非报告持仓（未达到申报标准的小户）。

**回测时请计入发布延迟，避免未来函数。** `date` 是持仓日期。报告在两天后发布（2026 年 12 月以前是三天），遇到节假日或美国政府停摆会更晚。

## 使用代码

支持 CFTC Legacy 报告（仅期货）中的所有合约代码，不限于这 40 个市场，无需安装任何库：

```text
$ python cot_index.py 088691 --last 4
52 weeks    large speculators     commercials
date             net   index       net   index
2026-12-08    160260     9.0   -181263    92.3
2026-12-14    167713    16.5   -189393    85.8
2026-12-16    168557    17.3   -190375    85.0
2026-12-21    169813    18.6   -192197    83.6
```

用自己的数据计算：

```python
from cot_index import cot_index

cot_index(dates, net, weeks=52)  # 每份报告对应一个 0 到 100 的值
```

想在 fork 中加入其他市场，在 [`markets.csv`](markets.csv) 里加一行，然后运行 `python update.py`。

## 全部 40 个市场

<!-- markets:start -->
大型投机者，持仓截至 2026 年 12 月 21 日。“变化”为较上一份报告的增减，后三列为 COT 指数。点击市场名称可打开历史数据（CSV，同一目录下有 JSON）。

| 市场 | 净持仓（手） | 变化 | 26 周 | 52 周 | 156 周 |
|---|---:|---:|---:|---:|---:|
| [黄金](data/history/gold.csv) | 169,813 | +1,256 | 20.2 | **18.6** | 21.0 |
| [白银](data/history/silver.csv) | 11,837 | -1,690 | 0.0 | **0.0** | 0.0 |
| [铜](data/history/copper.csv) | 13,788 | +59 | 6.6 | **6.6** | 37.1 |
| [铂金](data/history/platinum.csv) | 1,233 | -746 | 0.0 | **0.0** | 14.0 |
| [钯金](data/history/palladium.csv) | -12,797 | +405 | 4.1 | **2.8** | 7.4 |
| [欧元](data/history/euro.csv) | -83,079 | -2,785 | 39.8 | **22.1** | 22.1 |
| [英镑](data/history/british-pound.csv) | -20,938 | -10,833 | 88.8 | **88.8** | 34.5 |
| [日元](data/history/japanese-yen.csv) | 17,512 | +12,688 | 59.7 | **59.7** | 55.5 |
| [瑞士法郎](data/history/swiss-franc.csv) | -21,578 | -738 | 52.7 | **56.3** | 60.9 |
| [加元](data/history/canadian-dollar.csv) | -138,684 | -12,595 | 27.6 | **18.8** | 24.8 |
| [澳元](data/history/australian-dollar.csv) | -99,527 | -11,076 | 49.6 | **31.5** | 31.5 |
| [新西兰元](data/history/new-zealand-dollar.csv) | -45,021 | +890 | 26.6 | **26.6** | 21.0 |
| [墨西哥比索](data/history/mexican-peso.csv) | -25,755 | -716 | 0.0 | **0.0** | 0.0 |
| [美元指数](data/history/us-dollar-index.csv) | 18,371 | +754 | 66.1 | **85.7** | 89.4 |
| [E-mini 标普 500](data/history/sp-500.csv) | -112,151 | -65,917 | 25.4 | **46.8** | 36.1 |
| [E-mini 纳斯达克 100](data/history/nasdaq-100.csv) | 41,209 | +18,866 | 82.6 | **82.6** | 82.6 |
| [E-mini 道琼斯](data/history/dow-jones.csv) | 400 | -2,231 | 0.0 | **33.7** | 47.1 |
| [E-mini 罗素 2000](data/history/russell-2000.csv) | -51,252 | -34,206 | 40.3 | **33.8** | 36.2 |
| [VIX 波动率指数](data/history/vix.csv) | -24,140 | -1,460 | 98.0 | **95.1** | 73.3 |
| [比特币](data/history/bitcoin.csv) | 739 | +1,814 | 36.4 | **36.4** | 50.5 |
| [以太币 (Ethereum)](data/history/ethereum.csv) | 1,606 | +703 | 23.8 | **24.1** | 46.2 |
| [WTI 原油](data/history/crude-oil.csv) | 30,039 | +1,215 | 1.1 | **0.6** | 0.4 |
| [天然气](data/history/natural-gas.csv) | -233,186 | +12,492 | 35.2 | **32.0** | 17.2 |
| [RBOB 汽油](data/history/gasoline.csv) | 71,302 | +1,356 | 82.2 | **46.9** | 65.9 |
| [取暖油 (ULSD)](data/history/heating-oil.csv) | 9,148 | +2,927 | 64.3 | **38.5** | 61.9 |
| [2 年期美国国债](data/history/2-year-note.csv) | -936,076 | +65,195 | 72.7 | **84.9** | 84.9 |
| [5 年期美国国债](data/history/5-year-note.csv) | -1,475,758 | -134,422 | 0.0 | **60.9** | 67.0 |
| [10 年期美国国债](data/history/10-year-note.csv) | -733,206 | -59,589 | 85.9 | **64.7** | 49.1 |
| [30 年期美国国债](data/history/30-year-bond.csv) | 18,365 | +13,840 | 92.5 | **90.9** | 89.0 |
| [玉米](data/history/corn.csv) | -92,867 | -13,272 | 0.0 | **0.0** | 21.4 |
| [小麦](data/history/wheat.csv) | -54,658 | +6,552 | 11.2 | **33.0** | 44.4 |
| [大豆](data/history/soybeans.csv) | 142,669 | +2,367 | 32.2 | **38.0** | 71.0 |
| [豆油](data/history/soybean-oil.csv) | 18,283 | -172 | 4.3 | **33.9** | 38.0 |
| [豆粕](data/history/soybean-meal.csv) | 145,064 | +4,331 | 55.4 | **68.4** | 74.9 |
| [咖啡](data/history/coffee.csv) | 11,372 | +4,520 | 22.0 | **20.2** | 7.7 |
| [原糖](data/history/sugar.csv) | 113,351 | +2,034 | 68.2 | **76.1** | 76.1 |
| [可可](data/history/cocoa.csv) | -7,950 | +6,820 | 62.1 | **58.4** | 15.8 |
| [棉花](data/history/cotton.csv) | 94,762 | +986 | 42.1 | **80.7** | 81.7 |
| [活牛](data/history/live-cattle.csv) | 12,204 | -90 | 0.0 | **0.0** | 0.0 |
| [瘦肉猪](data/history/lean-hogs.csv) | -71,063 | -4,175 | 36.2 | **9.6** | 8.5 |
<!-- markets:end -->

## 计算方法

```text
指数 = 100 ×（净持仓 − 最低净持仓）÷（最高净持仓 − 最低净持仓）
```

- 净持仓 = 多头 − 空头，单位为手。最低值和最高值取自最近“7 × 周数”天内的所有报告，包括当前这一份。
- 历史数据短于窗口，或窗口内超过十分之一的周没有报告时，不给出数值。
- 数据来源：CFTC 的 [Legacy 报告（仅期货）](https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm)。Disaggregated 和 TFF 报告对交易者的分类不同，因此采用这两种报告的网站，数值会与这里不同。

## 在 TradingView 上看，不用写代码

1. 在周线图上打开 `COT:088691_F_NCP_L-COT:088691_F_NCP_S`，即黄金大型投机者的净持仓。
2. 添加内置的随机指标（Stochastic），%K 长度设为 52，两个平滑参数都设为 1。

2026 年 12 月 23 日实测显示 17.32，本仓库的代码对同一份报告算出 17.3。请使用周线图：在日线图上，52 根 K 线只是 52 份报告。想看商业持仓，把 `NCP` 换成 `CP`。

## 极端读数能预示反转吗

传统用法认为：商业持仓的指数升到 90，行情应该上涨；降到 10，行情应该下跌。[`turn_test.py`](turn_test.py) 用 8 个外汇期货和美联储公布的汇率检验这条规则：指数窗口为 156 周，看 13 周后汇率的方向。指数进入极端区间后的第一份报告算作一个信号。

| | 信号数 | 符合预期 |
|---|---:|---:|
| 进入极端区间（首次在 1995 年 10 月） | 502 | 48.0% |
| 同一组信号平移到其他日期 | 502 | 平均 50.0%，95% 的结果在 44.6% 到 55.6% 之间 |

结果并不优于随机。这项检验只包括外汇，没有计入交易成本；大约 8 个百分点以上的优势才能可靠地测出来。窗口、阈值、观察周数和交易者类别都可以在命令行里修改。

## 许可证

代码采用 [MIT 许可证](LICENSE)，CFTC 的数据属于公有领域。内容不构成投资建议。发现数字有误，欢迎提 Issue，中文、英文都可以。

---

由 FibAlgo 制作。我们网站上的英文页面：[40 个市场的图表](https://fibalgo.com/tools/cot-report?utm_source=github&utm_medium=referral&utm_campaign=cot-index&utm_content=readme-zh) · [COT 指数教程](https://fibalgo.com/education/cot-index?utm_source=github&utm_medium=referral&utm_campaign=cot-index&utm_content=readme-zh)

我们有 35 个免费的 TradingView 指标（订单块、FVG、流动性扫荡、威科夫等），[注册免费的 FibAlgo 账号](https://fibalgo.com/zh/signup?plan=basic&utm_source=github&utm_medium=referral&utm_campaign=cot-index&utm_content=readme-zh-signup)即可使用。
