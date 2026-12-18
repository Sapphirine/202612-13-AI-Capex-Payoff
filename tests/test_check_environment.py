"""Tests for the local environment verification utility."""

import pytest

from scripts.check_environment import (
    parse_java_major,
    validate_java,
    validate_python,
)


@pytest.mark.parametrize("version_info", [
    (3, 11, 0),
    (3, 11, 18),
])
def test_supported_python(version_info):
    validate_python(version_info)


@pytest.mark.parametrize("version_info", [
    (3, 10, 0),
    (3, 12, 0),
    (3, 13, 0),
])
def test_unsupported_python(version_info):
    with pytest.raises(RuntimeError, match="Python 3.11"):
        validate_python(version_info)


@pytest.mark.parametrize("output, expected", [
    ('java version "1.8.0_392"', 8),
    ('openjdk version "11.0.25"', 11),
    ('openjdk version "17.0.21"', 17),
    ('openjdk version "21.0.13"', 21),
])
def test_parse_java_major(output, expected):
    assert parse_java_major(output) == expected


@pytest.mark.parametrize("output", [
    'openjdk version "11.0.25"',
    'openjdk version "17.0.21"',
    'openjdk version "21.0.13"',
])
def test_supported_java(output):
    assert validate_java(output) >= 11


def test_unsupported_java():
    with pytest.raises(RuntimeError, match="Java 11"):
        validate_java('java version "1.8.0_392"')


def test_invalid_java_output():
    with pytest.raises(RuntimeError, match="determine Java version"):
        parse_java_major("invalid output")
