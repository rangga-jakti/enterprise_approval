"""Guard: committed env example files must never carry real credentials.

Reads .env.test and .env.example from the repository root and fails if a
secret-looking key holds a value that does not look like a placeholder.
"""
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
ENV_FILES = [".env.test", ".env.example"]
SECRET_KEY = re.compile(r"(SECRET|PASSWORD|PASSWD|TOKEN|API[_-]?KEY|PRIVATE)", re.I)
PLACEHOLDER = re.compile(
    r"(dummy|example|change[-_]|placeholder|test|sample|your[-_ ]|xxx+|"
    r"localhost|127\.0\.0\.1|^$)",
    re.I,
)


def parse_env(path):
    pairs = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        pairs[key.strip()] = value.strip().strip("\"'")
    return pairs


class EnvExamplesAreDummyTest(unittest.TestCase):
    def test_secret_values_are_placeholders(self):
        checked = 0
        for name in ENV_FILES:
            path = ROOT / name
            if not path.exists():
                continue
            for key, value in parse_env(path).items():
                if SECRET_KEY.search(key) and "EXPIRES" not in key.upper():
                    checked += 1
                    self.assertRegex(
                        value,
                        PLACEHOLDER,
                        f"{name}: {key} does not look like a dummy value",
                    )
        self.assertGreater(checked, 0, "no secret-looking keys found to check")

    def test_no_high_entropy_values(self):
        for name in ENV_FILES:
            path = ROOT / name
            if not path.exists():
                continue
            for key, value in parse_env(path).items():
                if re.fullmatch(r"[A-Za-z0-9+/=_-]{40,}", value or ""):
                    self.assertRegex(
                        value,
                        PLACEHOLDER,
                        f"{name}: {key} looks like a real credential",
                    )


if __name__ == "__main__":
    unittest.main()
