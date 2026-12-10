# Python API & custom rules

## Running the linter from Python

Everything the command line does is available from Python. Importing
`phoebuslint` registers the built-in rules.

```python
from pathlib import Path

from phoebuslint import PhoebusLinter, SeverityLevel

linter = PhoebusLinter(
    fail_severity=SeverityLevel.ERROR,
    disabled_rule_codes=["L102"],
    ignore_paths=["opi/archive"],
)

# Needed by the path fixes (P102, P104, P105) to find replacement files.
linter.build_bob_file_tree(Path("opi"))

results, num_fixable = linter.lint_directory(Path("opi"))

for path, violations in results.items():
    for violation in violations:
        widget = violation.widget.name if violation.widget else "-"
        print(path, violation.rule_code, violation.rule_severity.name, widget)

linter.display_linting_report(results, num_fixable)
passed = linter.did_linting_pass(results)
```

`lint_file()` and `lint_directory()` both return a dictionary mapping each
screen's resolved path to its list of
[`RuleViolation`](api.md#phoebuslint.linter.RuleViolation)s, plus the number of
violations that could be fixed automatically. Pass `visited` and `num_fixable`
back in to combine several calls into one set of results:

```python
results, num_fixable = linter.lint_file(Path("opi/main.bob"))
results, num_fixable = linter.lint_directory(
    Path("opi/devices"), visited=results, num_fixable=num_fixable
)
```

The constructor arguments are the same as the keys of the
[configuration file](configuration.md), plus `fail_severity` as a
[`SeverityLevel`](api.md#phoebuslint.linter.SeverityLevel).

## Writing a rule

A rule is a class that subclasses one of three base classes:

| Base class | Use for |
|------------|---------|
| [`LintRule`](api.md#phoebuslint.linter.LintRule) | Rules without an automatic fix. |
| [`FixableLintRule`](api.md#phoebuslint.linter.FixableLintRule) | Rules with a safe fix, applied with `--fix`. |
| [`UnsafeFixableLintRule`](api.md#phoebuslint.linter.UnsafeFixableLintRule) | Rules whose fix may change behavior, applied with `--unsafe-fixes`. |

Every rule sets three class attributes and implements `check()` as a class
method:

- `rule_code`: a unique code such as `X101`.
- `description`: a one-line summary, used as the default violation message.
- `rule_severity`: a [`SeverityLevel`](api.md#phoebuslint.linter.SeverityLevel).
  Defaults to `WARNING`.

`check()` receives a [phoebusgen](https://github.com/jwlodek/phoebusgen)
`Screen` and returns a list of violations. Create them with
`rule_violation_factory()`, which fills in the rule's name, code and severity.

This rule reports labels whose text ends with a colon and can remove it:

```python
from phoebusgen.v4 import Screen
from phoebusgen.v4.widgets import Label

from phoebuslint.linter import (
    FixableLintRule,
    RuleViolation,
    SeverityLevel,
    get_all_widgets,
)


class LabelEndsWithColon(FixableLintRule):
    """Labels should not end with a colon."""

    rule_code = "X101"
    description = "Label text ends with a colon."
    rule_severity = SeverityLevel.INFO

    @classmethod
    def check(cls, screen: Screen) -> list[RuleViolation]:
        return [
            cls.rule_violation_factory(screen=screen, widget=widget, fixable=True)
            for widget in get_all_widgets(screen)
            if isinstance(widget, Label) and widget.text.rstrip().endswith(":")
        ]

    @classmethod
    def fix(cls, violation: RuleViolation) -> bool:
        widget = violation.widget
        if not isinstance(widget, Label):
            return False
        widget.text = widget.text.rstrip().removesuffix(":")
        return True
```

Things to keep in mind:

- **Registration.** Rules are found automatically when their class is defined.
  Define or import your rules before creating the `PhoebusLinter`, because the
  set of enabled rules is fixed when the linter is created.
- **Nested widgets.** `screen.get_widgets()` only returns top-level widgets.
  Use `get_all_widgets(screen)` to include widgets inside groups and tabs. Their
  `x` and `y` are relative to their parent container, which is available as
  `widget.parent`.
- **Fixes.** Mark a violation `fixable=True` only if `fix()` can handle it.
  `fix()` changes the in-memory screen and returns `True` on success. The linter
  writes the screen back to disk once all of a rule's violations have been
  processed. Violations whose fix returns `False` or raises an exception are
  still reported.
- **Errors.** If `check()` raises an exception, the linter reports it as an
  `ERROR` violation for that rule and carries on with the other rules.
- **Finding other screens.** Inside a rule, `cls.get_bob_file_tree()` returns
  the `.bob` files found by `PhoebusLinter.build_bob_file_tree()`.

Custom rules can't be loaded by the `phoebuslint` command. To use them, run the
linter from a Python script as shown above.
