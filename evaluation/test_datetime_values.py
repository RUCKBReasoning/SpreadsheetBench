import datetime
import tempfile
import unittest
from pathlib import Path

from openpyxl import Workbook
from openpyxl.utils.datetime import to_excel

import evaluation
import parity_test


class DatetimeValueTest(unittest.TestCase):
    def test_a_timestamp_keeps_its_time_of_day(self):
        timestamp = datetime.datetime(2021, 8, 9, 10, 6)
        midnight = timestamp.replace(hour=0, minute=0)
        with tempfile.TemporaryDirectory() as tmp:
            def save(name, value):
                book = Workbook()
                cell = book.active["B2"]
                cell.value = value
                if isinstance(value, datetime.datetime):
                    cell.number_format = "m/d/yy h:mm"
                path = Path(tmp) / name
                book.save(path)
                return str(path)

            gold = save("gold.xlsx", timestamp)
            for value, expected in (
                (timestamp, True),
                (timestamp + datetime.timedelta(minutes=1), False),
                (midnight, False),
                (to_excel(midnight), False),
            ):
                with self.subTest(value=value):
                    output = save("output.xlsx", value)
                    self.assertEqual(evaluation.compare_workbooks(gold, output, "", "B2")[0], expected)
                    self.assertEqual(parity_test.compare_workbooks(gold, output, "B2")[0], expected)

    def test_whole_dates_still_match_excel_day_numbers(self):
        date = datetime.datetime(2021, 8, 9)
        for compare in (evaluation.compare_cell_value, parity_test.compare_cell_value):
            self.assertTrue(compare(date, to_excel(date)))
            self.assertFalse(compare(date, to_excel(date) + 1))


if __name__ == "__main__":
    unittest.main()
