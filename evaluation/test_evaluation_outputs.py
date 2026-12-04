import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from openpyxl import Workbook


class EvaluationOutputsTest(unittest.TestCase):
    def test_scores_each_submitted_workbook_in_the_selected_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workdir = root / "evaluation"
            workdir.mkdir()
            dataset = root / "data" / "sample_data_200"
            cases = dataset / "spreadsheet" / "42"
            cases.mkdir(parents=True)
            outputs = dataset / "outputs" / "single_example"
            outputs.mkdir(parents=True)
            (dataset / "dataset.json").write_text(json.dumps([{
                "id": 42, "instruction_type": "Cell-Level Manipulation", "answer_position": "A1"
            }]))

            def workbook(path, value):
                book = Workbook()
                book.active["A1"] = value
                book.save(path)

            for i in (1, 2, 3):
                workbook(cases / f"{i}_42_answer.xlsx", 10)
                workbook(cases / f"{i}_42_input.xlsx", 0 if i == 1 else 10)
            workbook(outputs / "1_42_output.xlsx", 10)
            workbook(outputs / "2_42_output.xlsx", 0)

            script = Path(__file__).with_name("evaluation.py").resolve()
            completed = subprocess.run(
                [sys.executable, str(script), "--model", "example", "--dataset", "sample_data_200"],
                cwd=workdir, capture_output=True, text=True,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            results = json.loads((root / "outputs" / "eval_single_example.json").read_text())
            self.assertEqual(results[0]["test_case_results"], [1, 0, 0])
            self.assertEqual(results[0]["soft_restriction"], 1 / 3)
            self.assertEqual(results[0]["hard_restriction"], 0)


if __name__ == "__main__":
    unittest.main()
