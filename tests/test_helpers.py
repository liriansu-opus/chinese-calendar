# -*- coding: utf-8 -*-
import datetime
import unittest
from unittest.mock import patch

import chinese_calendar
from chinese_calendar import utils


class HelperTests(unittest.TestCase):
    def test_get_dates(self):
        cases = [
            ((2018, 2, 1), (2018, 1, 1), 0),
            ((2018, 1, 1), (2018, 1, 1), 1),
            ((2018, 1, 1), (2018, 1, 2), 2),
            ((2018, 1, 1), (2018, 2, 1), 32),
            ((2019, 1, 1), (2020, 1, 1), 366),
            ((2020, 1, 1), (2021, 1, 1), 367),
        ]
        for start, end, duration in cases:
            start, end = datetime.date(*start), datetime.date(*end)
            dates = chinese_calendar.get_dates(start, end)
            self.assertEqual(duration, len(dates))
            if dates:
                self.assertIn(start, dates)
                self.assertIn(end, dates)

    def test_get_workdays_holidays(self):
        cases = [
            ((2018, 2, 1), (2018, 1, 1), 0, 0, 0, 0),
            ((2018, 1, 1), (2018, 1, 1), 1, 1, 0, 0),
            ((2018, 1, 1), (2018, 1, 7), 3, 1, 4, 4),
            ((2018, 1, 1), (2018, 2, 1), 9, 1, 23, 23),
            ((2018, 2, 1), (2018, 3, 1), 11, 7, 18, 16),
        ]
        for start, end, include_weekends, exclude_weekends, workdays, workdays_exclude_weekends in cases:
            start, end = datetime.date(*start), datetime.date(*end)
            self.assertEqual(include_weekends, len(chinese_calendar.get_holidays(start, end)))
            self.assertEqual(exclude_weekends, len(chinese_calendar.get_holidays(start, end, include_weekends=False)))
            self.assertEqual(workdays, len(chinese_calendar.get_workdays(start, end)))
            self.assertEqual(
                workdays_exclude_weekends, len(chinese_calendar.get_workdays(start, end, include_weekends=False))
            )

    def test_range_validation_does_not_scale_with_days(self):
        start = datetime.date(2018, 1, 1)
        end = datetime.date(2018, 12, 31)
        for query in (chinese_calendar.get_workdays, chinese_calendar.get_holidays):
            with self.subTest(query=query.__name__):
                with patch.object(utils, "_validate_date", wraps=utils._validate_date) as check:
                    query(start, start)
                    single_day_calls = check.call_count
                    check.reset_mock()
                    query(start, end)
                    self.assertEqual(check.call_count, single_day_calls)

    def test_range_rejects_unsupported_endpoints(self):
        valid = datetime.date(2018, 1, 1)
        unsupported = datetime.date(2001, 1, 1)
        for query in (chinese_calendar.get_workdays, chinese_calendar.get_holidays):
            with self.assertRaises(NotImplementedError):
                query(unsupported, valid)
            with self.assertRaises(NotImplementedError):
                query(valid, unsupported)

    def test_find_workday(self):
        dates = [
            datetime.date(2017, 12, 30),
            datetime.date(2017, 12, 31),
            datetime.date(2018, 1, 1),
            datetime.date(2018, 1, 2),
        ]
        cases = [[chinese_calendar.find_workday(i, date) for i in range(-7, 7)] for date in dates]
        for i in range(len(cases) - 1):
            self.assertListEqual(cases[i], cases[i + 1])
