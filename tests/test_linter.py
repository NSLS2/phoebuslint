from pathlib import Path

import pytest
from phoebusgen.v4 import Screen
from phoebusgen.v4.widgets import Label
from phoebuslint import (
    PhoebusLinter,
    RuleViolation,
    SeverityLevel,
)
from phoebuslint.linter import (
    RuleViolationFactory,
    UnsafeFixableLintRule,
    get_all_rule_codes,
    get_all_rules,
)


def test_rule_violation():
    violation = RuleViolation(
        rule_name="TestRule",
        rule_code="T001",
        rule_severity=SeverityLevel.ERROR,
        screen=Screen(f_name="test_screen.bob"),
        widget=None,
        property=None,
        property_element=None,
        details="Test violation",
    )
    assert violation.rule_name == "TestRule"
    assert violation.rule_code == "T001"
    assert violation.rule_severity == SeverityLevel.ERROR
    assert violation.screen.bob_file == "test_screen.bob"
    assert violation.details == "Test violation"

    assert str(violation) == "[T001] TestRule: Test violation (Screen: test_screen.bob)"


def test_all_rule_codes_unique(all_rule_classes):
    """Test to ensure all LintRule subclasses have unique rule codes."""
    rule_codes = set()
    for rule_cls in all_rule_classes:
        assert rule_cls.rule_code not in rule_codes, (
            f"Duplicate rule code found: {rule_cls.rule_code}"
        )
        rule_codes.add(rule_cls.rule_code)


class TestRule(RuleViolationFactory):
    rule_code = "T001"
    description = "Example rule for testing."
    rule_severity = SeverityLevel.WARNING


def test_rule_violation_factory(tmp_path):
    screen_path = tmp_path / "test_screen.bob"
    screen = Screen(f_name=screen_path)
    violation = TestRule.rule_violation_factory(
        screen=screen,
    )
    assert violation.rule_name == "TestRule"  # Assuming the factory sets this
    assert violation.rule_code == "T001"  # Assuming the factory sets this
    assert (
        violation.rule_severity == SeverityLevel.WARNING
    )  # Assuming the factory sets this
    assert violation.screen == screen
    assert violation.widget is None
    assert violation.property is None
    assert violation.property_element is None
    assert (
        violation.details == "Example rule for testing."
    )  # Assuming the factory sets this
    assert (
        str(violation)
        == f"[T001] TestRule: Example rule for testing. (Screen: {screen_path})"
    )

    # Now add a widget and make a more typical violation
    label = Label("test_label", "Test Label", 0, 0, 10, 10)
    screen.add_widget(label)
    violation = TestRule.rule_violation_factory(
        screen=screen,
        widget=label,
        property="text",
        property_element="text_elem",
        details="Test violation details",
    )
    assert violation.rule_name == "TestRule"  # Assuming the factory sets this
    assert violation.rule_code == "T001"  # Assuming the factory sets this
    assert (
        violation.rule_severity == SeverityLevel.WARNING
    )  # Assuming the factory sets this
    assert violation.screen == screen
    assert violation.widget == label
    assert violation.property == "text"
    assert violation.property_element == "text_elem"
    assert violation.details == "Test violation details"
    assert (
        str(violation)
        == f"[T001] TestRule: Test violation details (Screen: {screen_path}, Widget: test_label, Property: text, Element: text_elem)"  # noqa: E501
    )


def test_rule_violation_factory_rule_classes(all_rule_classes):
    """Test the rule_violation factory method for LintRule subclasses."""
    for rule_cls in all_rule_classes:
        violation = rule_cls.rule_violation_factory(
            screen=Screen(f_name="test_screen.bob")
        )  # screen can be None for this test
        assert violation.rule_code == rule_cls.rule_code, (
            f"Rule code mismatch in {rule_cls.__name__}"
        )
        assert violation.rule_severity == rule_cls.rule_severity, (
            f"Rule severity mismatch in {rule_cls.__name__}"
        )
        assert violation.screen.bob_file == "test_screen.bob", (
            f"Screen file mismatch in {rule_cls.__name__}"
        )


def test_base_linter_configuration(all_rule_classes):
    linter = PhoebusLinter()
    assert linter._enabled_rules == all_rule_classes
    assert linter._fail_severity == SeverityLevel.WARNING


def test_linter_configuration_from_kwargs(all_rule_classes):
    linter = PhoebusLinter(
        fail_severity=SeverityLevel.ERROR,
        disabled_rule_codes=["S103", "S104"],
    )
    assert linter._fail_severity == SeverityLevel.ERROR
    assert len(linter._enabled_rules) == len(all_rule_classes) - 2
    assert all(
        rule_cls.rule_code not in ["S103", "S104"] for rule_cls in linter._enabled_rules
    )


@pytest.mark.parametrize(
    "num_warnings, num_errors, num_criticals, fail_sevr, expected",
    [
        (0, 0, 0, SeverityLevel.INFO, True),
        (1, 0, 0, SeverityLevel.INFO, False),
        (0, 0, 0, SeverityLevel.WARNING, True),
        (1, 0, 0, SeverityLevel.WARNING, False),
        (0, 1, 0, SeverityLevel.WARNING, False),
        (0, 0, 1, SeverityLevel.WARNING, False),
        (1, 1, 1, SeverityLevel.WARNING, False),
        (1, 0, 0, SeverityLevel.ERROR, True),
        (0, 1, 0, SeverityLevel.ERROR, False),
        (0, 0, 1, SeverityLevel.ERROR, False),
        (1, 1, 1, SeverityLevel.ERROR, False),
        (1, 0, 0, SeverityLevel.CRITICAL, True),
        (0, 1, 0, SeverityLevel.CRITICAL, True),
        (0, 0, 1, SeverityLevel.CRITICAL, False),
        (1, 1, 1, SeverityLevel.CRITICAL, False),
    ],
)
def test_did_linting_pass(
    tmp_path, num_warnings, num_errors, num_criticals, fail_sevr, expected
):
    linter = PhoebusLinter(fail_severity=fail_sevr)
    all_violations = []

    def _make_violation(severity, code):
        return RuleViolation(
            rule_name="TestRule",
            rule_code=code,
            rule_severity=severity,
            screen=Screen(f_name="test_screen.bob"),
            details=f"Test {severity.name.lower()} violation",
        )

    for i in range(num_warnings):
        all_violations.append(_make_violation(SeverityLevel.WARNING, f"W{i + 1:03}"))
    for i in range(num_errors):
        all_violations.append(_make_violation(SeverityLevel.ERROR, f"E{i + 1:03}"))
    for i in range(num_criticals):
        all_violations.append(_make_violation(SeverityLevel.CRITICAL, f"C{i + 1:03}"))

    assert linter.did_linting_pass({tmp_path: all_violations}) == expected


def test_display_linting_report(capsys):
    linter = PhoebusLinter()
    violations = [
        RuleViolation(
            rule_name="TestRule1",
            rule_code="T001",
            rule_severity=SeverityLevel.WARNING,
            screen=Screen(f_name="test_screen.bob"),
            details="Test warning violation",
        ),
        RuleViolation(
            rule_name="TestRule2",
            rule_code="T002",
            rule_severity=SeverityLevel.ERROR,
            screen=Screen(f_name="test_screen.bob"),
            details="Test error violation",
        ),
    ]
    linter.display_linting_report({Path("test_screen.bob"): violations}, 0)
    captured = capsys.readouterr()
    assert "PhoebusLint scanned 1 screens, 1 with violations." in captured.out
    assert "# PhoebusLint Rule Violation Report" in captured.out
    assert (
        "[T001] TestRule1: Test warning violation (Screen: test_screen.bob)"
        in captured.out
    )
    assert (
        "[T002] TestRule2: Test error violation (Screen: test_screen.bob)"
        in captured.out
    )
    assert "Total Warnings: 1" in captured.out
    assert "Total Errors: 1" in captured.out
    assert "Found 2 total issues." in captured.out


def test_display_linting_report_distinguishes_safe_and_unsafe_fixes(capsys):
    linter = PhoebusLinter()
    violations = [
        RuleViolation(
            rule_name="EmptyLabel",
            rule_code="W104",  # safe fixable rule
            rule_severity=SeverityLevel.WARNING,
            screen=Screen(f_name="test_screen.bob"),
            details="Label has empty text.",
            fixable=True,
        ),
        RuleViolation(
            rule_name="DisplayFileIsOpiFile",
            rule_code="P104",  # unsafe fixable rule
            rule_severity=SeverityLevel.WARNING,
            screen=Screen(f_name="test_screen.bob"),
            details="Path points to OPI file.",
            fixable=True,
        ),
    ]
    linter.display_linting_report({Path("test_screen.bob"): violations}, 2)
    captured = capsys.readouterr()
    assert (
        "1 issue is fixable. Re-run with --fix to automatically apply fixes."
        in captured.out
    )
    assert (
        "1 issue is fixable with unsafe fixes. "
        "Re-run with --unsafe-fixes to apply them." in captured.out
    )


def test_display_linting_report_only_safe_fixes(capsys):
    linter = PhoebusLinter()
    violations = [
        RuleViolation(
            rule_name="EmptyLabel",
            rule_code="W104",
            rule_severity=SeverityLevel.WARNING,
            screen=Screen(f_name="test_screen.bob"),
            details="Label has empty text.",
            fixable=True,
        ),
    ]
    linter.display_linting_report({Path("test_screen.bob"): violations}, 1)
    captured = capsys.readouterr()
    assert (
        "1 issue is fixable. Re-run with --fix to automatically apply fixes."
        in captured.out
    )
    assert "unsafe fixes" not in captured.out


def _bob(*widgets: str, name: str = "Screen") -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<display version="2.0.0">\n'
        f"  <name>{name}</name>\n" + "".join(widgets) + "</display>\n"
    )


def _embedded(file: str) -> str:
    return (
        '  <widget type="embedded" version="2.0.0">\n'
        "    <name>Embedded</name>\n"
        f"    <file>{file}</file>\n"
        "  </widget>\n"
    )


def test_linked_ignored_screen_keeps_earlier_results(tmp_path):
    (tmp_path / "ignored").mkdir()
    (tmp_path / "ignored" / "child.bob").write_text(_bob())
    parent = tmp_path / "parent.bob"
    parent.write_text(_bob(_embedded("ignored/child.bob")))

    linter = PhoebusLinter(ignore_paths=[str(tmp_path / "ignored")])
    results, _ = linter.lint_file(parent)

    assert parent.resolve() in results
    assert (tmp_path / "ignored" / "child.bob").resolve() not in results


def test_ignore_paths_match_whole_path_components(tmp_path):
    linter = PhoebusLinter(ignore_paths=[str(tmp_path / "foo")])
    assert linter.is_ignored(tmp_path / "foo" / "a.bob")
    assert not linter.is_ignored(tmp_path / "foobar" / "a.bob")


def test_ignore_paths_relative_to_cwd(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    linter = PhoebusLinter(ignore_paths=["build"])
    assert linter.is_ignored((tmp_path / "build" / "a.bob").resolve())


def test_lint_directory_accumulates_results(tmp_path):
    for folder in ("a", "b"):
        (tmp_path / folder).mkdir()
        (tmp_path / folder / "screen.bob").write_text(_bob())

    linter = PhoebusLinter()
    results, _ = linter.lint_directory(tmp_path / "a")
    results, _ = linter.lint_directory(tmp_path / "b", visited=results)

    assert len(results) == 2


def test_fix_exception_does_not_abort_linting(tmp_path, monkeypatch):
    from phoebuslint.rules import DefaultTitleSet

    def _raise(cls, violation):
        raise RuntimeError("boom")

    monkeypatch.setattr(DefaultTitleSet, "fix", classmethod(_raise))
    screen_file = tmp_path / "screen.bob"
    screen_file.write_text(_bob(name="Display"))

    linter = PhoebusLinter(
        enable_fixes=True,
        disabled_rule_codes=[
            code for code in get_all_rule_codes() if code != DefaultTitleSet.rule_code
        ],
    )
    results, _ = linter.lint_file(screen_file)

    assert [v.rule_code for v in results[screen_file.resolve()]] == ["S106"]


class _DeepRule(UnsafeFixableLintRule):
    rule_code = "T999"
    description = "Rule nested below a concrete rule for discovery testing."

    @classmethod
    def check(cls, screen):
        return []

    @classmethod
    def fix(cls, violation):
        return False


class _DeeperRule(_DeepRule):
    rule_code = "T998"


def test_get_all_rules_discovers_nested_subclasses():
    rules = get_all_rules()
    assert _DeepRule in rules
    assert _DeeperRule in rules
