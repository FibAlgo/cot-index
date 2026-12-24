'''When the CFTC has a new report: builds data/ from its files, draws charts/ and rewrites the two marked parts of each README.

    python update.py            # changes nothing when there is no new report
    python update.py --force    # builds everything again, for example after a change of this script

All years are read each time, because the CFTC also corrects old reports. To add a market, add its line to markets.csv.
'''
import csv
import io
import json
import re
import sys
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from cot_index import FIELDS, LATEST, cot_index, fetch, load, parse

ROOT = Path(__file__).resolve().parent
HISTORY = ROOT / 'data' / 'history'
WEEKS = (26, 52, 156)
COLUMNS = ['date', *FIELDS, 'spec_net', 'comm_net', 'small_net'] + ['%s_index_%dw' % (g, w) for g in ('spec', 'comm') for w in WEEKS]
MONTHS = 'January February March April May June July August September October November December'.split()
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans','PingFang SC','Microsoft YaHei',Helvetica,Arial,sans-serif"
#         text       small text  grid       net line   index line  zone of 0-10 and 90-100
LIGHT = ('#1f2328', '#59636e', '#d1d9e0', '#9a6700', '#0969da', '#eff2f5')
DARK = ('#f0f6fc', '#9198a1', '#3d444d', '#d29922', '#4493f8', '#212830')


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as file:
        file.write(text)


def to_csv(columns, lines):
    out = io.StringIO()
    csv.writer(out, lineterminator='\n').writerows([columns] + [[line[c] for c in columns] for line in lines])
    return out.getvalue()


def read_history(slug):
    path = HISTORY / (slug + '.csv')
    if not path.exists():
        return {}
    with open(path, encoding='utf-8') as file:
        return {date.fromisoformat(line['date']): {f: int(line[f]) for f in FIELDS} for line in csv.DictReader(file)}


def one_decimal(value):
    return None if value is None else float(Decimal(value).quantize(Decimal('0.1'), ROUND_HALF_UP))


def show(value):
    return '–' if value is None else str(value)


def history(rows):
    '''One line per report: positions, net positions and the COT index over each window.'''
    days = sorted(rows)
    lines = [{'date': day, **rows[day]} for day in days]
    for group in ('spec', 'comm', 'small'):
        for line in lines:
            line[group + '_net'] = line[group + '_long'] - line[group + '_short']
    for group in ('spec', 'comm'):
        net = [line[group + '_net'] for line in lines]
        for weeks in WEEKS:
            for line, value in zip(lines, cot_index(days, net, weeks)):
                line['%s_index_%dw' % (group, weeks)] = one_decimal(value)
    return lines


def write_data(markets, tables):
    newest = []
    for market in markets:
        lines = tables[market['code']]
        rows = ',\n'.join(json.dumps([line[c] for c in COLUMNS], default=str) for line in lines)
        head = json.dumps({'code': market['code'], 'market': market['market'], 'columns': COLUMNS})
        write(HISTORY / (market['slug'] + '.csv'), to_csv(COLUMNS, lines))
        write(HISTORY / (market['slug'] + '.json'), head[:-1] + ', "rows": [\n' + rows + '\n]}\n')
        before, now = lines[-2:][0], lines[-1]
        change = {'previous_date': before['date'], 'spec_net_change': now['spec_net'] - before['spec_net'], 'comm_net_change': now['comm_net'] - before['comm_net']}
        newest.append({**market, **{c: now[c] for c in COLUMNS}, **change})
    write(ROOT / 'data' / 'latest.csv', to_csv(list(newest[0]), newest))
    rows = ',\n'.join(json.dumps(line, default=str, ensure_ascii=False) for line in newest)
    write(ROOT / 'data' / 'latest.json', '{"report": "%s", "markets": [\n%s\n]}\n' % (max(line['date'] for line in newest), rows))
    return newest


def say(day, zh):
    return '%d 年 %d 月 %d 日' % (day.year, day.month, day.day) if zh else '%s %d, %d' % (MONTHS[day.month - 1], day.day, day.year)


def chart(lines, zh, colors):
    '''The last three years of gold as SVG: net position above, 52-week index below.'''
    ink, soft, grid, gold, blue, zone = colors
    last = lines[-1]['date']
    lines = [line for line in lines if line['date'] > last - timedelta(days=3 * 365)]
    first, left, right = lines[0]['date'], 12, 622
    out = ["<svg xmlns='http://www.w3.org/2000/svg' width='720' height='440' viewBox='0 0 720 440' font-family=\"%s\">" % FONT]
    text = lambda x, y, words, color, size=15, more='': out.append("<text x='%.1f' y='%.1f' fill='%s' font-size='%d' %s>%s</text>" % (x, y, color, size, more, words))
    rule = lambda x1, y1, x2, y2: out.append("<path d='M%.1f %.1fL%.1f %.1f' stroke='%s'/>" % (x1, y1, x2, y2, grid))
    x = lambda day: left + (right - left) * (day - first).days / (last - first).days

    def panel(top, bottom, title, key, ticks, color):
        y = lambda value: bottom - (bottom - top) * (value - ticks[0]) / (ticks[-1] - ticks[0])
        now = lines[-1][key]
        text(left, top - 16, title, ink, 18, "font-weight='600'")
        for tick in ticks:
            rule(left, y(tick), right, y(tick))
            if now is None or abs(y(tick) - y(now)) > 16:
                text(right + 12, y(tick) + 5, format(tick, ','), soft)
        points = ' '.join('%.1f,%.1f' % (x(line['date']), y(line[key])) for line in lines if line[key] is not None)
        out.append("<polyline points='%s' fill='none' stroke='%s' stroke-width='2.5' stroke-linejoin='round'/>" % (points, color))
        if now is not None:
            out.append("<circle cx='%.1f' cy='%.1f' r='4.5' fill='%s'/>" % (right, y(now), color))
            text(right + 12, y(now) + 6, format(now, ','), color, 18, "font-weight='700'")

    for y in (286, 390):
        out.append("<rect x='%d' y='%d' width='%d' height='13' fill='%s'/>" % (left, y, right - left, zone))
    for day in (date(year, month, 1) for year in range(first.year, last.year + 1) for month in (1, 7)):
        if left + 40 < x(day) < right:
            rule(x(day), 46, x(day), 216)
            rule(x(day), 286, x(day), 403)
            text(x(day), 426, '%d 年 %d 月' % (day.year, day.month) if zh else '%s %d' % (MONTHS[day.month - 1][:3], day.year), soft, 15, "text-anchor='middle'")
    net = [line['spec_net'] for line in lines]
    step = next(s for s in (m * 10 ** k for k in range(9) for m in (1, 2, 5)) if (max(net) - min(net)) / s <= 3)
    ticks = list(range(min(net) // step * step, max(net) + step, step))
    panel(46, 216, '黄金：大型投机者净持仓（手）' if zh else 'Gold: net position of large speculators, contracts', 'spec_net', ticks, gold)
    panel(286, 403, '52 周 COT 指数：0 为最低，100 为最高' if zh else '52-week COT index: 0 is the lowest, 100 the highest', 'spec_index_52w', [0, 50, 100], blue)
    return '\n'.join(out + ['</svg>']) + '\n'


def gold_part(lines, zh):
    before, now = lines[-2:]
    year = [line for line in lines if line['date'] > now['date'] - timedelta(days=364)]
    low, high = min(year, key=lambda line: line['spec_net']), max(year, key=lambda line: line['spec_net'])
    net, change, index = now['spec_net'], now['spec_net'] - before['spec_net'], show(now['spec_index_52w'])
    if zh:
        words = '从 2026 年 12 月 16 日起，CFTC 持仓报告由一周一份改为[一周两份](https://www.cftc.gov/PressRoom/PressReleases/9336-26)，分别是周一和周三的持仓，两天后公布。\n\n**黄金（截至 %s）：52 周 COT 指数为 %s（范围 0–100）。** 大型投机者净%s头 %s 手，净持仓较 %s%s %s 手。近 52 周净持仓最低点在 %s，最高点在 %s。' % (
            say(now['date'], zh), index, '多' if net >= 0 else '空', format(abs(net), ','), say(before['date'], zh), '增加' if change >= 0 else '减少', format(abs(change), ','),
            say(low['date'], zh), say(high['date'], zh))
    else:
        words = 'Since December 16, 2026, the CFTC publishes [two COT reports a week](https://www.cftc.gov/PressRoom/PressReleases/9336-26) instead of one: Monday\'s positions and Wednesday\'s, each two days later.\n\n**Gold on %s: 52-week COT index %s out of 100.** Large speculators were net %s %s contracts, a change of %s since %s. In the last 52 weeks their net position was lowest on %s and highest on %s.' % (
            say(now['date'], zh), index, 'long' if net >= 0 else 'short', format(abs(net), ','), format(change, '+,'), say(before['date'], zh),
            say(low['date'], zh), say(high['date'], zh))
    end = '-zh' if zh else ''
    alt = '黄金：大型投机者净持仓与 52 周 COT 指数，近三年' if zh else 'Gold: net position of large speculators and its 52-week COT index over the last three years'
    return words + '\n\n<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="charts/gold%s-dark.svg">\n  <img src="charts/gold%s-light.svg" width="720" alt="%s">\n</picture>' % (end, end, alt)


def markets_part(newest, zh):
    report = max(line['date'] for line in newest)
    if zh:
        out = ['大型投机者，持仓截至 %s。“变化”为较上一份报告的增减，后三列为 COT 指数。点击市场名称可打开历史数据（CSV，同一目录下有 JSON）。' % say(report, zh), '',
               '| 市场 | 净持仓（手） | 变化 | 26 周 | 52 周 | 156 周 |', '|---|---:|---:|---:|---:|---:|']
    else:
        out = ['Large speculators, positions of %s. The change is from the previous report, the last three columns are the COT index. A name opens the history as CSV, the JSON file is next to it.' % say(report, zh), '',
               '| Market | Net, contracts | Change | 26 weeks | 52 weeks | 156 weeks |', '|---|---:|---:|---:|---:|---:|']
    for line in newest:
        name = '[%s](data/history/%s.csv)' % (line['market_zh' if zh else 'market'], line['slug']) + ('' if line['date'] == report else ' (%s)' % line['date'])
        out.append('| %s | %s | %s | %s | **%s** | %s |' % (name, format(line['spec_net'], ','), format(line['spec_net_change'], '+,'), *(show(line['spec_index_%dw' % w]) for w in WEEKS)))
    return '\n'.join(out)


def fill(text, name, content):
    text, found = re.subn(r'(<!-- %s:start -->\n).*?(<!-- %s:end -->)' % (name, name), lambda m: m[1] + content + '\n' + m[2], text, flags=re.S)
    if found != 1:
        raise ValueError('a README needs the marks of %s exactly once' % name)
    return text


def main():
    with open(ROOT / 'markets.csv', encoding='utf-8') as file:
        markets = list(csv.DictReader(file))
    codes = [market['code'] for market in markets]
    latest = parse(fetch(LATEST).decode('latin-1'), codes)
    if not any(latest.values()):
        raise ValueError('none of the markets is in ' + LATEST)
    stored = {market['code']: read_history(market['slug']) for market in markets}
    if '--force' not in sys.argv and all(stored[c] and all(stored[c].get(day) == line for day, line in latest[c].items()) for c in codes):
        print('No new report')
        return
    rows = load(codes)
    for code in codes:
        if not rows[code]:
            raise ValueError('the CFTC files have no market with the code ' + code)
    tables = {market['slug']: history(rows[market['code']]) for market in markets}
    newest = write_data(markets, {market['code']: tables[market['slug']] for market in markets})
    gold = tables['gold']
    for zh, readme in ((False, 'README.md'), (True, 'README.zh-CN.md')):
        for name, colors in (('light', LIGHT), ('dark', DARK)):
            write(ROOT / 'charts' / ('gold%s-%s.svg' % ('-zh' if zh else '', name)), chart(gold, zh, colors))
        text = (ROOT / readme).read_text(encoding='utf-8')
        write(ROOT / readme, fill(fill(text, 'gold', gold_part(gold, zh)), 'markets', markets_part(newest, zh)))
    print('CFTC report of %s: gold %s' % (say(gold[-1]['date'], False), show(gold[-1]['spec_index_52w'])))


if __name__ == '__main__':
    main()
