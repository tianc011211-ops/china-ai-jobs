"""Count distinct calendar months for one type of experience."""
import argparse
import datetime as dt
import re


def covered_months(periods, as_of):
    def month(value):
        if not re.fullmatch(r'(?!0000)[0-9]{4}-(0[1-9]|1[0-2])', value):
            raise ValueError('起止月份需写成 YYYY-MM，结束月份也可填“至今”')
        year, number = map(int, value.split('-'))
        return year * 12 + number - 1

    current = month(as_of)
    covered = set()
    for period in periods:
        start, separator, end = period.partition('..')
        if not separator:
            raise ValueError('每段经历用 YYYY-MM..YYYY-MM 表示')
        first = month(start)
        last = current if end == '至今' else month(end)
        if first > last or last > current:
            raise ValueError('请核对倒置或尚未发生的经历月份')
        covered.update(range(first, last + 1))
    return len(covered)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='统计同类经历覆盖的自然月，含首尾月，重叠月份只计一次')
    parser.add_argument('periods', nargs='+', metavar='YYYY-MM..YYYY-MM')
    args = parser.parse_args()
    as_of = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).strftime('%Y-%m')
    try:
        count = covered_months(args.periods, as_of)
    except ValueError as exc:
        parser.error(str(exc))
    print(f'覆盖 {count} 个不同自然月（截至 {as_of}，按月计，含首尾月）。')
