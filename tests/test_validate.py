import datetime as dt
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "validator"))
import validate  # noqa: E402

TODAY = dt.date(2026, 12, 28)
SPEC = validate.load_dictionary(os.path.join(ROOT, "data_dictionary.csv"))
ISO = validate.read_csv(os.path.join(ROOT, "templates", "isolates_example.csv"))
AST = validate.read_csv(os.path.join(ROOT, "templates", "ast_results_example.csv"))


class TestValidator(unittest.TestCase):
    def test_example_files_are_clean(self):
        self.assertEqual(validate.check_all(SPEC, ISO, AST, TODAY), [])

    def test_bad_values_are_caught(self):
        iso = [dict(ISO[0]), dict(ISO[0])]           # duplicate id
        iso[0]["collection_date"] = "2027-01-01"     # future
        iso[1]["host_age_years"] = "150"             # out of range
        iso[1]["specimen"] = "saliva"                # not in list
        errs = validate.check_all(SPEC, iso, [], TODAY)
        text = "\n".join(errs)
        self.assertIn("in the future", text)
        self.assertIn("outside 0 to 120", text)
        self.assertIn("'saliva' is not one of", text)
        self.assertIn("duplicate isolate_id", text)

    def test_ast_cross_checks(self):
        ast = [dict(AST[0]), dict(AST[3])]
        ast[0]["isolate_id"] = "NOPE"
        ast[0]["zone_diameter_mm"] = ""
        ast[1]["mic_mg_per_l"] = ""
        errs = "\n".join(validate.check_all(SPEC, ISO, ast, TODAY))
        self.assertIn("not found in isolates", errs)
        self.assertIn("disc_diffusion needs zone_diameter_mm", errs)
        self.assertIn("broth_microdilution needs mic_mg_per_l", errs)

    def test_missing_column_reported(self):
        iso = [{k: v for k, v in ISO[0].items() if k != "organism"}]
        errs = validate.check_table("isolates", iso, SPEC["isolates"], TODAY)
        self.assertTrue(any("column 'organism' is missing" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
