import unittest

from envlint.core import lint_env


class TestEnvLint(unittest.TestCase):
    def test_drift_and_validation(self) -> None:
        env = "APP_PORT=abc\nAPI_KEY=changeme\nEXTRA=1\nAPP_PORT=8080\n"
        example = "APP_PORT=3000\nDATABASE_URL=postgres://user:pass@localhost/db\n"
        issues = lint_env(env, example, strict_placeholders=True)
        codes = {i.code for i in issues}
        self.assertIn("ENV003", codes)  # duplicate
        self.assertIn("ENV005", codes)  # placeholder
        self.assertIn("ENV101", codes)  # missing DATABASE_URL
        self.assertIn("ENV102", codes)  # undocumented EXTRA

    def test_clean_env(self) -> None:
        env = "PORT=8080\nAPI_URL=https://api.example.com\n"
        example = "PORT=8080\nAPI_URL=https://api.example.com\n"
        self.assertEqual(lint_env(env, example), [])


if __name__ == "__main__":
    unittest.main()
