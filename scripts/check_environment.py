"""Verify the local project environment without cloud credentials."""

import platform
import re
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path

from packaging.requirements import Requirement

ROOT = Path(__file__).resolve().parents[1]


def validate_python(version_info):
    if tuple(version_info[:2]) != (3, 11):
        raise RuntimeError("Python 3.11 is required")


def parse_java_major(output):
    match = re.search(r'version "(\d+)(?:\.(\d+))?', output)
    if not match:
        raise RuntimeError("Could not determine Java version")

    major = int(match.group(1))
    return int(match.group(2)) if major == 1 else major


def validate_java(output):
    major = parse_java_major(output)
    if major < 11:
        raise RuntimeError("Java 11 or later is required")
    return major


def check_python():
    validate_python(sys.version_info)
    print(f"[PASS] Python {platform.python_version()}")


def check_java():
    result = subprocess.run(
        ["java", "-version"],
        capture_output=True,
        text=True,
        check=True,
    )
    major = validate_java(result.stderr + result.stdout)
    print(f"[PASS] Java {major}")


def check_dependencies():
    checked = 0

    for line in (ROOT / "requirements.txt").read_text().splitlines():
        line = line.split("#", 1)[0].strip()

        if not line:
            continue

        requirement = Requirement(line)

        if requirement.marker and not requirement.marker.evaluate():
            continue

        installed = version(requirement.name)

        if installed not in requirement.specifier:
            raise RuntimeError(
                f"{requirement.name}: installed {installed}, "
                f"required {requirement.specifier}"
            )

        checked += 1

    subprocess.run(
        [sys.executable, "-m", "pip", "check"],
        check=True,
    )

    print(f"[PASS] All {checked} declared dependencies")


def check_spark():
    from pyspark.sql import SparkSession

    spark = (
        SparkSession.builder
        .master("local[2]")
        .appName("environment-check")
        .config("spark.ui.enabled", "false")
        .config("spark.driver.host", "127.0.0.1")
        .config("spark.driver.bindAddress", "127.0.0.1")
        .getOrCreate()
    )

    try:
        count = spark.range(100).count()

        if count != 100:
            raise RuntimeError(f"Unexpected Spark result: {count}")

        print(f"[PASS] Spark {spark.version}: processed 100 rows")
    finally:
        spark.stop()


def main():
    print(f"Platform: {platform.platform()}")
    print("Checking project environment...\n")

    checks = [
        check_python,
        check_java,
        check_dependencies,
        check_spark,
    ]

    failures = 0

    for check in checks:
        try:
            check()
        except Exception as exc:
            print(f"[FAIL] {check.__name__}: {exc}")
            failures += 1

    if failures:
        print(f"\nEnvironment verification failed: {failures} checks")
        return 1

    print("\nAll environment checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
