# COT index

**English** · [简体中文](README.zh-CN.md)

The COT index (0 to 100) of gold and 39 other futures markets, from the CFTC's Commitments of Traders report. A GitHub Action adds each new report. History in CSV and JSON goes back to October 1992 for the oldest markets. The calculation is one Python file without dependencies.

**In our test, an extreme reading was not a signal.** We tested eight currency futures one by one. Their commercial COT indexes entered the extreme zone (0–10 or 90–100) 502 times, the first time in October 1995. After 13 weeks, the currency moved the expected way (up after 90–100, down after 0–10) 48.0% of the time. On random dates it was 50.0%. Gold was not tested. [See the test](#does-an-extreme-reading-call-the-turn).

## Gold

<!-- gold:start -->
Since December 16, 2026, the CFTC publishes [two COT reports a week](https://www.cftc.gov/PressRoom/PressReleases/9336-26) instead of one: Monday's positions and Wednesday's, each two days later.

**Gold on December 21, 2026: 52-week COT index 18.6 out of 100.** Large speculators were net long 169,813 contracts, a change of +1,256 since December 16, 2026. In the last 52 weeks their net position was lowest on December 1, 2026 and highest on January 13, 2026.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/gold-dark.svg">
  <img src="charts/gold-light.svg" width="720" alt="Gold: net position of large speculators and its 52-week COT index over the last three years">
</picture>
<!-- gold:end -->

## Ask Claude or Codex

The skill in [`skills/cot-index`](skills/cot-index/SKILL.md) lets an AI assistant answer "What's the COT index for gold?" with the newest number and report date from this repository instead of from memory. It gives no buy or sell calls.

- **Claude Code and Codex**, with Node.js: `npx skills add FibAlgo/cot-index`. Add `-g` to use it in every project.
- **Codex**, without Node.js: type `$skill-installer https://github.com/FibAlgo/cot-index/tree/main/skills/cot-index`
- **Claude Code**, without Node.js: save [`SKILL.md`](skills/cot-index/SKILL.md) as `~/.claude/skills/cot-index/SKILL.md`

## Weeks, not reports

Since December 16, 2026 the CFTC has published [two reports a week](https://www.cftc.gov/PressRoom/PressReleases/9336-26) instead of one. Code that treats the last 52 reports as one year will cover only half a year by June 2027:

| Report | The last 52 reports go back |
|---|---:|
| December 8, 2026 | 357 days |
| January 27, 2027 | 316 days |
| March 31, 2027 | 253 days |
| June 14, 2027 | 182 days |

The dates to come follow the CFTC's [tentative schedule](https://www.cftc.gov/MarketReports/CommitmentsofTraders/ReleaseSchedule/index.htm). `cot_index()` goes by the calendar: 52 weeks stay 52 weeks, however many reports they hold.

## Use the data

| File | Content |
|---|---|
| [`data/latest.csv`](data/latest.csv), [`data/latest.json`](data/latest.json) | The newest report of all 40 markets |
| `data/history/gold.csv`, `data/history/gold.json` and so on | Every report of one market: long and short positions, net positions, the index over 26, 52 and 156 weeks |

```python
import pandas as pd

url = "https://raw.githubusercontent.com/FibAlgo/cot-index/main/data/history/gold.csv"
gold = pd.read_csv(url, index_col="date", parse_dates=True)
print(gold["spec_index_52w"].tail())
```

`spec` are large speculators (non-commercial), `comm` commercials, `small` traders below the reporting level.

**In a backtest, add the delay.** `date` is the day of the positions. The report comes out two days later (three until December 2026), and later than that around holidays and government shutdowns.

## Use the code

It works for every market code in the CFTC's Legacy futures-only report, not only for these 40, and needs no packages:

```text
$ python cot_index.py 088691 --last 4
52 weeks    large speculators     commercials
date             net   index       net   index
2026-12-08    160260     9.0   -181263    92.3
2026-12-14    167713    16.5   -189393    85.8
2026-12-16    168557    17.3   -190375    85.0
2026-12-21    169813    18.6   -192197    83.6
```

With your own numbers:

```python
from cot_index import cot_index

cot_index(dates, net, weeks=52)  # one value from 0 to 100 per report
```

To follow another market in a fork, add a line to [`markets.csv`](markets.csv) and run `python update.py`.

## All 40 markets

<!-- markets:start -->
Large speculators, positions of December 21, 2026. The change is from the previous report, the last three columns are the COT index. A name opens the history as CSV, the JSON file is next to it.

| Market | Net, contracts | Change | 26 weeks | 52 weeks | 156 weeks |
|---|---:|---:|---:|---:|---:|
| [Gold](data/history/gold.csv) | 169,813 | +1,256 | 20.2 | **18.6** | 21.0 |
| [Silver](data/history/silver.csv) | 11,837 | -1,690 | 0.0 | **0.0** | 0.0 |
| [Copper](data/history/copper.csv) | 13,788 | +59 | 6.6 | **6.6** | 37.1 |
| [Platinum](data/history/platinum.csv) | 1,233 | -746 | 0.0 | **0.0** | 14.0 |
| [Palladium](data/history/palladium.csv) | -12,797 | +405 | 4.1 | **2.8** | 7.4 |
| [Euro](data/history/euro.csv) | -83,079 | -2,785 | 39.8 | **22.1** | 22.1 |
| [British pound](data/history/british-pound.csv) | -20,938 | -10,833 | 88.8 | **88.8** | 34.5 |
| [Japanese yen](data/history/japanese-yen.csv) | 17,512 | +12,688 | 59.7 | **59.7** | 55.5 |
| [Swiss franc](data/history/swiss-franc.csv) | -21,578 | -738 | 52.7 | **56.3** | 60.9 |
| [Canadian dollar](data/history/canadian-dollar.csv) | -138,684 | -12,595 | 27.6 | **18.8** | 24.8 |
| [Australian dollar](data/history/australian-dollar.csv) | -99,527 | -11,076 | 49.6 | **31.5** | 31.5 |
| [New Zealand dollar](data/history/new-zealand-dollar.csv) | -45,021 | +890 | 26.6 | **26.6** | 21.0 |
| [Mexican peso](data/history/mexican-peso.csv) | -25,755 | -716 | 0.0 | **0.0** | 0.0 |
| [US Dollar Index](data/history/us-dollar-index.csv) | 18,371 | +754 | 66.1 | **85.7** | 89.4 |
| [E-mini S&P 500](data/history/sp-500.csv) | -112,151 | -65,917 | 25.4 | **46.8** | 36.1 |
| [E-mini Nasdaq-100](data/history/nasdaq-100.csv) | 41,209 | +18,866 | 82.6 | **82.6** | 82.6 |
| [E-mini Dow Jones](data/history/dow-jones.csv) | 400 | -2,231 | 0.0 | **33.7** | 47.1 |
| [E-mini Russell 2000](data/history/russell-2000.csv) | -51,252 | -34,206 | 40.3 | **33.8** | 36.2 |
| [VIX](data/history/vix.csv) | -24,140 | -1,460 | 98.0 | **95.1** | 73.3 |
| [Bitcoin](data/history/bitcoin.csv) | 739 | +1,814 | 36.4 | **36.4** | 50.5 |
| [Ether (Ethereum)](data/history/ethereum.csv) | 1,606 | +703 | 23.8 | **24.1** | 46.2 |
| [WTI crude oil](data/history/crude-oil.csv) | 30,039 | +1,215 | 1.1 | **0.6** | 0.4 |
| [Natural gas](data/history/natural-gas.csv) | -233,186 | +12,492 | 35.2 | **32.0** | 17.2 |
| [Gasoline (RBOB)](data/history/gasoline.csv) | 71,302 | +1,356 | 82.2 | **46.9** | 65.9 |
| [Heating oil (ULSD)](data/history/heating-oil.csv) | 9,148 | +2,927 | 64.3 | **38.5** | 61.9 |
| [2-year Treasury note](data/history/2-year-note.csv) | -936,076 | +65,195 | 72.7 | **84.9** | 84.9 |
| [5-year Treasury note](data/history/5-year-note.csv) | -1,475,758 | -134,422 | 0.0 | **60.9** | 67.0 |
| [10-year Treasury note](data/history/10-year-note.csv) | -733,206 | -59,589 | 85.9 | **64.7** | 49.1 |
| [30-year Treasury bond](data/history/30-year-bond.csv) | 18,365 | +13,840 | 92.5 | **90.9** | 89.0 |
| [Corn](data/history/corn.csv) | -92,867 | -13,272 | 0.0 | **0.0** | 21.4 |
| [Wheat](data/history/wheat.csv) | -54,658 | +6,552 | 11.2 | **33.0** | 44.4 |
| [Soybeans](data/history/soybeans.csv) | 142,669 | +2,367 | 32.2 | **38.0** | 71.0 |
| [Soybean oil](data/history/soybean-oil.csv) | 18,283 | -172 | 4.3 | **33.9** | 38.0 |
| [Soybean meal](data/history/soybean-meal.csv) | 145,064 | +4,331 | 55.4 | **68.4** | 74.9 |
| [Coffee](data/history/coffee.csv) | 11,372 | +4,520 | 22.0 | **20.2** | 7.7 |
| [Sugar](data/history/sugar.csv) | 113,351 | +2,034 | 68.2 | **76.1** | 76.1 |
| [Cocoa](data/history/cocoa.csv) | -7,950 | +6,820 | 62.1 | **58.4** | 15.8 |
| [Cotton](data/history/cotton.csv) | 94,762 | +986 | 42.1 | **80.7** | 81.7 |
| [Live cattle](data/history/live-cattle.csv) | 12,204 | -90 | 0.0 | **0.0** | 0.0 |
| [Lean hogs](data/history/lean-hogs.csv) | -71,063 | -4,175 | 36.2 | **9.6** | 8.5 |
<!-- markets:end -->

## How it is calculated

```text
index = 100 × (net − lowest net) ÷ (highest net − lowest net)
```

- Net is longs minus shorts, in contracts. The lowest and the highest come from all reports less than 7 × weeks days old, the current one included.
- There is no value when the history is shorter than the window or when more than a tenth of its weeks has no report.
- Source: the CFTC's [Legacy report, futures only](https://www.cftc.gov/MarketReports/CommitmentsofTraders/index.htm). The Disaggregated and TFF reports sort traders in another way, so sites that use those show other numbers.

## On TradingView, without code

1. Open `COT:088691_F_NCP_L-COT:088691_F_NCP_S`, the net position of large speculators in gold, on the weekly chart.
2. Add the built-in Stochastic with a %K length of 52 and both smoothings at 1.

On December 23, 2026 this showed 17.32. The code here gives 17.3 for the same report. Stay on the weekly chart, because on the daily chart 52 bars are 52 reports. For commercials write `CP` instead of `NCP`.

## Does an extreme reading call the turn?

The classic rule says: when the index of the commercials reaches 90, the market should rise, and when it falls to 10, it should fall. [`turn_test.py`](turn_test.py) tests this on eight currency futures with the Federal Reserve's exchange rates: a 156-week index, and the direction of the rate 13 weeks later. A signal is the first report in the zone.

| | Signals | Right |
|---|---:|---:|
| Entries into the extreme zone, the first in October 1995 | 502 | 48.0% |
| The same signals moved to other dates | 502 | 50.0% on average, 95% between 44.6% and 55.6% |

We saw no edge over chance. The test covers currencies only and leaves out costs. It would reliably show only an edge of about eight points or more. You can change the window, the threshold, the horizon and the group on the command line.

## License

The code is under the [MIT license](LICENSE), the CFTC's data is in the public domain. Nothing here is investment advice. Found a wrong number? Please open an issue.

---

Made by FibAlgo. On our site: [the 40 markets with charts](https://fibalgo.com/tools/cot-report?utm_source=github&utm_medium=referral&utm_campaign=cot-index&utm_content=readme) · [a guide to the COT index](https://fibalgo.com/education/cot-index?utm_source=github&utm_medium=referral&utm_campaign=cot-index&utm_content=readme)

29 free TradingView indicators (order blocks, fair value gaps, liquidity, Wyckoff) open with a [free FibAlgo account](https://fibalgo.com/signup?plan=basic&utm_source=github&utm_medium=referral&utm_campaign=cot-index&utm_content=readme-signup).
