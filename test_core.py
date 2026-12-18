import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from app import CanyonSection, load_sections, main


class CanyonTests(unittest.TestCase):
    def test_depth_and_below_sea_level_floor(self) -> None:
        section = CanyonSection("Narrows", 120.0, -20.0)
        self.assertEqual(section.depth_m, 140.0)

    def test_invalid_sections(self) -> None:
        cases = [
            (" ", 100.0, 50.0),
            ("Bend", 10.0, 20.0),
            ("Bend", float("nan"), 0.0),
            ("Bend", 100.0, float("inf")),
        ]
        for values in cases:
            with self.subTest(values=values):
                with self.assertRaises(ValueError):
                    CanyonSection(*values)

    def test_load_sections(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "profile.csv"
            path.write_text(
                'name,rim_m,floor_m\n"Upper, bend",300,100\n Narrows ,400,150\n',
                encoding="utf-8",
            )
            sections = load_sections(path)
        self.assertEqual([s.name for s in sections], ["Upper, bend", "Narrows"])
        self.assertEqual([s.depth_m for s in sections], [200.0, 250.0])

    def test_load_sections_with_utf8_bom(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "profile.csv"
            path.write_bytes(
                b'\xef\xbb\xbf\x6eame,rim_m,floor_m\r\n'
                + '"Río, bend",300,100\r\n'.encode("utf-8")
            )
            sections = load_sections(path)
        self.assertEqual(sections, [CanyonSection("Río, bend", 300.0, 100.0)])

    def test_bad_csv_reports_useful_errors(self) -> None:
        cases = [
            ("name,height\nBend,100\n", "CSV needs"),
            ("name,rim_m,floor_m\n", "no sections"),
            ("name,rim_m,floor_m\nBend,high,10\n", "line 2"),
            ("name,rim_m,floor_m\nBend,100\n", "line 2"),
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "profile.csv"
            for content, message in cases:
                with self.subTest(content=content):
                    path.write_text(content, encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, message):
                        load_sections(path)

    def test_main_first_section_wins_ties(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "profile.csv"
            path.write_text(
                "name,rim_m,floor_m\nBend,200,100\nNarrows,300,200\n",
                encoding="utf-8",
            )
            output = io.StringIO()
            with redirect_stdout(output):
                result = main([str(path)])
        self.assertEqual(result, 0)
        self.assertEqual(
            output.getvalue(),
            "Bend: 100.0 m\nNarrows: 100.0 m\nDeepest: Bend (100.0 m)\n",
        )

    def test_main_invalid_profile(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "profile.csv"
            path.write_text("name,rim_m,floor_m\n", encoding="utf-8")
            errors = io.StringIO()
            output = io.StringIO()
            with redirect_stderr(errors), redirect_stdout(output):
                with self.assertRaises(SystemExit) as caught:
                    main([str(path)])
        self.assertEqual(caught.exception.code, 1)
        self.assertIn("no sections", errors.getvalue())
        self.assertEqual(output.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
