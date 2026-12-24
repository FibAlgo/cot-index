'''Does an extreme COT index call the turn? Eight currency futures against the exchange rates of the Federal Reserve (H.10).

The classic rule: when the index of the commercials reaches 90 the currency should rise, when it falls to 10 it should fall. For large
speculators it is the other way round. A signal is the first report in the zone. The move is measured from the first rate at least 7 days after
the day of the positions, because the report comes out days later, to the first rate a chosen number of weeks after that. Costs are left out.

Compared with chance: the same signals, all moved by the same number of weeks, for every possible number of weeks. Signals in a row and
currencies that move together stay as they are.

    python turn_test.py
    python turn_test.py --group spec --weeks 52 --edge 80 --ahead 4
'''
import argparse
import io
import re
import xml.etree.ElementTree as ET
import zipfile
from bisect import bisect_left
from datetime import date, timedelta

from cot_index import cot_index, fetch, load

RATES = 'https://www.federalreserve.gov/releases/h10/data/FRB_h10_xml.zip'
# CFTC code: (currency, the Fed's code, 1 if the Fed quotes dollars per currency as the future does, else -1)
CURRENCIES = {'099741': ('EUR', 'EU', 1), '097741': ('JPY', 'JA', -1), '096742': ('GBP', 'UK', 1), '092741': ('CHF', 'SZ', -1),
              '090741': ('CAD', 'CA', -1), '232741': ('AUD', 'AL', 1), '112741': ('NZD', 'NZ', 1), '095741': ('MXN', 'MX', -1)}


def load_rates():
    '''{the Fed's code: [(date, rate)]}'''
    out, series = {}, None
    with zipfile.ZipFile(io.BytesIO(fetch(RATES))).open('H10_data.xml') as file:
        for event, node in ET.iterparse(file, events=('start', 'end')):
            tag = node.tag.rsplit('}', 1)[-1]
            if tag == 'Series' and event == 'start':
                name = re.fullmatch(r'RXI(?:\$US)?_N\.B\.(\w\w)', node.get('SERIES_NAME', ''))
                series = name and out.setdefault(name[1], [])
            elif tag == 'Obs' and event == 'end':
                if series is not None and node.get('OBS_STATUS') == 'A':
                    series.append((date.fromisoformat(node.get('TIME_PERIOD')), float(node.get('OBS_VALUE'))))
                node.clear()
    return {code: sorted(rates) for code, rates in out.items()}


def moves(days, rates, ahead):
    '''1 or -1 for each report: did the rate rise or fall? 0: unchanged. None: no rate within 14 days, or the end is still to come.'''
    dates, out = [day for day, _ in rates], []
    for day in days:
        a = bisect_left(dates, day + timedelta(days=7))
        b = bisect_left(dates, dates[a] + timedelta(days=7 * ahead)) if a < len(dates) else len(dates)
        known = b < len(dates) and (dates[a] - day).days <= 14
        out.append((rates[b][1] > rates[a][1]) - (rates[b][1] < rates[a][1]) if known else None)
    return out


def signals(index, move, edge):
    '''The first reports in a zone as [(place, 1 for the upper zone or -1 for the lower)], and the moves, over the reports that have both.'''
    zone = [None if x is None else (x >= edge) - (x <= 100 - edge) for x in index]
    use = [i for i in range(len(zone)) if zone[i] is not None and move[i] is not None]
    found = [(place, zone[i]) for place, i in enumerate(use) if zone[i] and i and zone[i - 1] is not None and zone[i - 1] != zone[i]]
    return found, [move[i] for i in use]


def share(sets, shift=0):
    '''Percent of all signals that the expected move followed, with every signal moved by shift reports.'''
    right = sum(side * move[(place + shift) % len(move)] > 0 for found, move in sets for place, side in found)
    return 100 * right / sum(len(found) for found, _ in sets)


def quantile(values, q):
    at = q * (len(values) - 1)
    low, high = values[int(at)], values[min(int(at) + 1, len(values) - 1)]
    return low + (high - low) * (at - int(at))


def main():
    parser = argparse.ArgumentParser(description='Does an extreme COT index call the turn?')
    parser.add_argument('--group', choices=('comm', 'spec'), default='comm', help='commercials or large speculators')
    parser.add_argument('--weeks', type=int, default=156, help='window of the index')
    parser.add_argument('--edge', type=int, default=90, help='90 means 90 and above, 10 and below')
    parser.add_argument('--ahead', type=int, default=13, help='weeks from the first rate to the second')
    parser.add_argument('--to', type=date.fromisoformat, default=date(2026, 12, 8), help='last report; 2026-12-08 is the last one of the weekly time')
    args = parser.parse_args()
    positions, rates, sets = load(CURRENCIES), load_rates(), []
    print('currency  signals  right')
    for code, (name, fed, way) in CURRENCIES.items():
        days = sorted(day for day in positions[code] if day <= args.to)
        net = [positions[code][day][args.group + '_long'] - positions[code][day][args.group + '_short'] for day in days]
        way *= 1 if args.group == 'comm' else -1
        found, move = signals(cot_index(days, net, args.weeks), moves(days, rates[fed], args.ahead), args.edge)
        sets.append((found, [way * m for m in move]))
        print('%-8s %8d %6d' % (name, len(found), sum(side * sets[-1][1][place] > 0 for place, side in found)))
    chance = sorted(share(sets, shift) for shift in range(52, max(len(move) for _, move in sets) - 51))
    print('\nAll: %d signals, %.1f%% right' % (sum(len(found) for found, _ in sets), share(sets)))
    print('The same signals on shifted dates: %.1f%% on average, 95%% of the shifts between %.1f%% and %.1f%%' % (sum(chance) / len(chance), quantile(chance, 0.025), quantile(chance, 0.975)))


if __name__ == '__main__':
    main()
