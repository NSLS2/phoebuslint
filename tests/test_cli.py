import subprocess
import sys

from phoebuslint._version import __version__


def test_cli_version():
    result = subprocess.run(
        [sys.executable, "-m", "phoebuslint", "--version"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert result.stdout.strip() == f"PhoebusLint {__version__}"


_SCREEN_WITH_WARNING = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<display version="2.0.0">\n'
    "  <name>Display</name>\n"
    '  <widget type="label" version="2.0.0">\n'
    "    <name>Label</name>\n"
    "    <text>Hello</text>\n"
    "  </widget>\n"
    "</display>\n"
)


def _run_cli(cwd, *args):
    return subprocess.run(
        [sys.executable, "-m", "phoebuslint", *args],
        capture_output=True,
        text=True,
        cwd=cwd,
    )


def test_cli_config_fail_severity_is_respected(tmp_path):
    (tmp_path / "screen.bob").write_text(_SCREEN_WITH_WARNING)
    (tmp_path / "config.yml").write_text("fail_severity: CRITICAL\n")

    assert _run_cli(tmp_path, "screen.bob").returncode == 1
    assert _run_cli(tmp_path, "-c", "config.yml", "screen.bob").returncode == 0
    result = _run_cli(
        tmp_path, "-c", "config.yml", "--fail-severity", "WARNING", "screen.bob"
    )
    assert result.returncode == 1


def test_cli_empty_config_file(tmp_path):
    (tmp_path / "screen.bob").write_text(_SCREEN_WITH_WARNING)
    (tmp_path / "config.yml").write_text("")

    result = _run_cli(tmp_path, "-c", "config.yml", "screen.bob")
    assert "Traceback" not in result.stderr
    assert result.returncode == 1


def test_cli_config_errors(tmp_path):
    (tmp_path / "config.yml").write_text("not_an_option: true\n")

    result = _run_cli(tmp_path, "-c", "config.yml")
    assert result.returncode == 2
    assert "not_an_option" in result.stderr

    result = _run_cli(tmp_path, "-c", "missing.yml")
    assert result.returncode == 2
    assert "Config file not found" in result.stderr


def test_cli_multiple_directories_are_all_reported(tmp_path):
    for folder in ("a", "b"):
        (tmp_path / folder).mkdir()
        (tmp_path / folder / "screen.bob").write_text(_SCREEN_WITH_WARNING)

    result = _run_cli(tmp_path, "a", "b")
    assert "scanned 2 screens" in result.stdout
