'''The COT index (0 to 100) of any CFTC futures market, counted in calendar weeks. No packages needed.

    from cot_index import cot_index, load

    gold = load(['088691'], 2024)['088691']      # {date: {'spec_long': ..., 'spec_short': ..., 'comm_long': ..., ...}}
    days = sorted(gold)
    net = [gold[day]['spec_long'] - gold[day]['spec_short'] for day in days]
    cot_index(days, net, weeks=52)               # one value per report, None while the window is not full

On the command line, with the CFTC contract market code of a market:

    python cot_index.py 088691
    python cot_index.py 067651 --weeks 26 --last 30

Data: the CFTC's Commitments of Traders, Legacy report, futures only, from www.cftc.gov.
'''
import argparse
import csv
import io
import re
import time
import urllib.error
import urllib.request
import zipfile
from bisect import bisect_right
from datetime import date, timedelta

LATEST = 'https://www.cftc.gov/dea/newcot/deafut.txt'
YEAR = 'https://www.cftc.gov/files/dea/history/deacot%d.zip'
FIRST_WEEKLY = date(1992, 10, 1)  # before that the report came out twice a month
# spec: non-commercial (large speculators), comm: commercial, small: positions too small to be reported
FIELDS = ('open_interest', 'spec_long', 'spec_short', 'spec_spread', 'comm_long', 'comm_short', 'small_long', 'small_short')
COLUMNS = (7, 8, 9, 10, 11, 12, 15, 16)


def cot_index(dates, net, weeks=52):
    '''Where each net position stands between the lowest (0) and the highest (100) of its window, one value per report.

    dates: datetime.date, oldest first. net: longs minus shorts, in contracts.
    The window holds every report less than 7 * weeks days old, so it covers the same time with one or with two reports a week.
    None: the history is shorter than the window, more than a tenth of its weeks has no report, or the position never changed.
    '''
    count, week = [], 0  # number of calendar weeks with a report so far
    for i, day in enumerate(dates):
        week += i == 0 or (day.toordinal() - 1) // 7 != (dates[i - 1].toordinal() - 1) // 7
        count.append(week)
    out = []
    for i, day in enumerate(dates):
        start = day - timedelta(days=7 * weeks)
        first = bisect_right(dates, start)
        low, high = min(net[first:i + 1]), max(net[first:i + 1])
        full = dates[0] <= start and count[i] - count[first] + 1 >= 0.9 * weeks
        out.append(100 * (net[i] - low) / (high - low) if full and high > low else None)
    return out


def fetch(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'cot-index (+https://github.com/FibAlgo/cot-index)'})
    for wait in (5, 30, None):
        try:
            with urllib.request.urlopen(request, timeout=90) as answer:
                return answer.read()
        except OSError as error:
            if wait is None or getattr(error, 'code', None) == 404:
                raise
            time.sleep(wait)


def parse(text, codes):
    '''{code: {date: positions}} from the text of one of the CFTC's files.'''
    out = {code: {} for code in codes}
    for row in csv.reader(text.splitlines()):
        if len(row) > 16 and row[3].strip() in out and re.fullmatch(r'\d{4}-\d\d-\d\d', row[2].strip()):
            code, day = row[3].strip(), date.fromisoformat(row[2].strip())
            line = dict(zip(FIELDS, (int(float(row[i].replace(',', ''))) for i in COLUMNS)))
            for side in ('long', 'short'):  # every contract has both sides; consolidated markets such as 13874+ are rounded
                total = line['spec_' + side] + line['spec_spread'] + line['comm_' + side] + line['small_' + side]
                if abs(total - line['open_interest']) > 2:
                    raise ValueError('%s on %s: the %s positions do not add up to the open interest' % (code, day, side))
            if day >= FIRST_WEEKLY:
                out[code][day] = line
    return out


def load(codes, first_year=1992):
    '''{code: {date: positions}} from the yearly files since first_year and the newest report.'''
    out = {code: {} for code in codes}

    def add(file):
        for code, rows in parse(file.decode('latin-1'), codes).items():
            out[code].update(rows)

    for year in range(first_year, date.today().year + 1):
        try:
            archive = zipfile.ZipFile(io.BytesIO(fetch(YEAR % year)))
        except urllib.error.HTTPError as error:
            if error.code == 404 and year == date.today().year:
                continue  # early January, before the first report of the year
            raise
        add(archive.read(archive.namelist()[0]))
    add(fetch(LATEST))
    return out


def main():
    parser = argparse.ArgumentParser(description='The COT index of a CFTC futures market, counted in calendar weeks.')
    parser.add_argument('code', help='CFTC contract market code, for example 088691 for gold')
    parser.add_argument('--weeks', type=int, default=52, help='length of the window, 52 if left out')
    parser.add_argument('--last', type=int, default=10, help='how many reports to print, 10 if left out')
    args = parser.parse_args()
    rows = load([args.code], max(1992, date.today().year - (args.weeks + args.last) // 52 - 1))[args.code]
    if not rows:
        parser.error('the CFTC files have no market with the code ' + args.code)
    days = sorted(rows)
    show = lambda value: '-' if value is None else '%.1f' % value
    print('%d weeks    large speculators     commercials' % args.weeks)
    print('date             net   index       net   index')
    nets = [[rows[day][group + '_long'] - rows[day][group + '_short'] for day in days] for group in ('spec', 'comm')]
    indexes = [cot_index(days, net, args.weeks) for net in nets]
    for i in range(max(0, len(days) - args.last), len(days)):
        print('%s %9d %7s %9d %7s' % (days[i], nets[0][i], show(indexes[0][i]), nets[1][i], show(indexes[1][i])))


if __name__ == '__main__':
    main()
