"""Compare the current Linux interpreter and installed packages with the VM pins."""

import platform
import re
import sys
from importlib import metadata
from pathlib import Path


HERE = Path(__file__).resolve().parent


def normalize(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def read_pins(path):
    expected = {}
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        match = re.fullmatch(r"([\w.-]+)==([\w.+-]+)", line.strip(), flags=re.ASCII)
        if not match or normalize(match[1]) in expected:
            raise ValueError(f"Invalid or duplicate pin at {path.name} line {number}")
        expected[normalize(match[1])] = match[2]
    if not expected:
        raise ValueError("Empty production requirements")
    return expected


def discrepancies(expected, installed):
    actual = {}
    for name, version in installed:
        key = normalize(name)
        if key in actual:
            yield f"Multiple distributions for {key}"
        actual[key] = version
    for key in sorted(expected.keys() | actual.keys()):
        if expected.get(key) != actual.get(key):
            yield f"{key} expected {expected.get(key, 'absent')}, found {actual.get(key, 'absent')}"


def main():
    version = (HERE / ".python-version").read_text().strip()
    expected = read_pins(HERE / "requirements.txt")
    errors = []
    if sys.platform != "linux" or platform.machine() != "x86_64":
        errors.append("This manifest targets Linux x86-64.")
    if platform.python_implementation() != "CPython" or platform.python_version() != version:
        errors.append(f"Expected CPython {version}.")
    installed = ((d.metadata["Name"], d.version) for d in metadata.distributions())
    errors.extend(discrepancies(expected, installed))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"CPython {version} and all {len(expected)} Linux packages match.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
