"""Safe stdlib-only checks for hash-mode mapping and password parsing."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import crack_pdf  # noqa: E402

# The CLI wraps stdout as UTF-8 in main(); helpers called directly in tests
# would otherwise print box-drawing characters to a cp1252 console.
crack_pdf.section = lambda *args: None
crack_pdf.ok = lambda *args: None
crack_pdf.info = lambda *args: None
crack_pdf.warn = lambda *args: None


class HashModeTests(unittest.TestCase):
    def test_hashcat_supported_profiles(self):
        cases = {
            "$pdf$1*2*40*-1*0*16*aa*32*bb*32*cc": 10400,
            "$pdf$2*2*40*-1*0*16*aa*32*bb*32*cc": 10400,
            "$pdf$2*3*128*-4*1*16*aa*32*bb*32*cc": 10500,
            "$pdf$4*4*128*-4*1*16*aa*32*bb*32*cc": 10500,
            "$pdf$5*5*256*-1028*1*16*aa*127*bb*127*cc*32*dd*32*ee": 10600,
            "$pdf$5*6*256*-1028*1*16*aa*127*bb*127*cc*32*dd*32*ee": 10700,
        }
        for hash_value, expected in cases.items():
            with self.subTest(hash_value=hash_value):
                self.assertEqual(crack_pdf.detect_hash_mode(hash_value), expected)

    def test_unsupported_profiles_fall_back(self):
        for hash_value in ("not-a-pdf-hash", "$pdf$9*9*999*"):
            with self.subTest(hash_value=hash_value):
                self.assertEqual(crack_pdf.detect_hash_mode(hash_value), 10500)


class PasswordParsingTests(unittest.TestCase):
    def test_valid_password(self):
        self.assertEqual(crack_pdf._valid_password("TGLA1209"), "TGLA1209")
        self.assertEqual(crack_pdf._valid_password("TGLA2902"), "TGLA2902")

    def test_invalid_password(self):
        for value in ("tgla1209", "TGLA3201", "TGLA0113", "TGLA120", "TGLA12090"):
            with self.subTest(value=value):
                self.assertIsNone(crack_pdf._valid_password(value))

    def test_hashcat_lines(self):
        self.assertEqual(crack_pdf._password_from_line("TGLA1209"), "TGLA1209")
        self.assertEqual(
            crack_pdf._password_from_line("$pdf$1*2*40*...:TGLA1209"),
            "TGLA1209",
        )
        self.assertIsNone(crack_pdf._password_from_line("Status: running"))


class RunCommandTests(unittest.TestCase):
    def test_arguments_are_not_shell_parsed(self):
        code, out, error = crack_pdf.run_cmd(
            [sys.executable, "-c", "print('literal ? value')"]
        )
        self.assertEqual(code, 0, error)
        self.assertEqual(out, "literal ? value")


if __name__ == "__main__":
    unittest.main()
