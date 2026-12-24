'''python -m unittest'''
import csv
import json
import random
import unittest
from datetime import date, timedelta

from cot_index import cot_index, parse
from update import COLUMNS, HISTORY, ROOT, history, read_history, to_csv


def place(window):
    return 100 * (window[-1] - min(window)) / (max(window) - min(window))


class Index(unittest.TestCase):
    def setUp(self):
        numbers = random.Random(7)
        self.weekly = [date(2020, 1, 7) + timedelta(days=7 * i) for i in range(200)]
        self.twice = [date(2020, 1, 6) + timedelta(days=7 * (i // 2) + 2 * (i % 2)) for i in range(400)]  # Mondays and Wednesdays
        self.net = [numbers.randrange(-900, 900) for _ in range(400)]

    def test_small_example(self):
        self.assertEqual(cot_index(self.weekly[:4], [500, 0, 100, 25], 3), [None, None, None, 25])

    def test_one_report_a_week(self):
        index = cot_index(self.weekly, self.net[:200])
        self.assertEqual(index[:52], [None] * 52)
        self.assertEqual(index[52:], [place(self.net[i - 51:i + 1]) for i in range(52, 200)])

    def test_two_reports_a_week(self):
        self.assertEqual(cot_index(self.twice, self.net)[-1], place(self.net[-104:]))

    def test_missing_weeks(self):
        self.assertIsNone(cot_index(self.twice[:200] + self.twice[220:], self.net[:200] + self.net[220:])[210])

    def test_position_that_never_changed(self):
        self.assertIsNone(cot_index(self.weekly, [5] * 200)[-1])


class File(unittest.TestCase):
    line = '"GOLD - COMMODITY EXCHANGE INC.",261221,2026-12-21,088691,CMX,1,088,%d,40,10,5,30,60,70,75,25,25\n'

    def test_parse(self):
        rows = parse('Market,Date,As of,Code\n' + self.line % 100, ['088691', '084691'])
        self.assertEqual(rows['084691'], {})
        self.assertEqual(rows['088691'][date(2026, 12, 21)]['spec_long'] - rows['088691'][date(2026, 12, 21)]['spec_short'], 30)

    def test_positions_that_do_not_add_up(self):
        with self.assertRaises(ValueError):
            parse(self.line % 103, ['088691'])


class Data(unittest.TestCase):
    def test_every_market(self):
        with open(ROOT / 'markets.csv', encoding='utf-8') as file:
            markets = list(csv.DictReader(file))
        with open(ROOT / 'data' / 'latest.csv', encoding='utf-8') as file:
            latest = {line['code']: line for line in csv.DictReader(file)}
        self.assertEqual(list(latest), [market['code'] for market in markets])
        for market in markets:
            with self.subTest(market['market']):
                lines = history(read_history(market['slug']))
                text = (HISTORY / (market['slug'] + '.csv')).read_text(encoding='utf-8')
                self.assertEqual(text, to_csv(COLUMNS, lines))
                rows = json.loads((HISTORY / (market['slug'] + '.json')).read_text(encoding='utf-8'))['rows']
                self.assertEqual(rows, [[str(line['date'])] + [line[c] for c in COLUMNS[1:]] for line in lines])
                last = {c: '' if lines[-1][c] is None else str(lines[-1][c]) for c in COLUMNS}
                self.assertEqual({c: latest[market['code']][c] for c in COLUMNS}, last)


if __name__ == '__main__':
    unittest.main()
