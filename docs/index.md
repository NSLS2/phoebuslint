# PhoebusLint

PhoebusLint is a linter for [CS-Studio Phoebus](https://github.com/ControlSystemStudio/phoebus)
operator interface display files (`.bob`).

It catches problems that are easy to miss when editing screens by hand or
converting them from other display managers, such as:

- links to displays, files and scripts that don't exist
- screen transitions that don't pass the macros the target screen needs
- widgets that sit outside their screen or group, have no PV, or are invisible
- labels whose text doesn't fit, fonts too large for their widget, and
  misaligned label/control pairs or columns

Many issues can be fixed automatically. See the [rule reference](rules.md) for
the full list of checks.

## Installation

PhoebusLint requires Python 3.11 or newer.

```bash
pip install phoebuslint
```

To install from source:

```bash
git clone https://github.com/NSLS2/phoebuslint.git
cd phoebuslint
pip install -e .
```

## Quick start

Lint every `.bob` file under the current directory:

```bash
phoebuslint
```

Lint specific files or directories:

```bash
phoebuslint path/to/screen.bob path/to/screens/
```

Each violation is printed with its rule code, the screen, and the widget it
applies to, followed by a summary:

```text
[W102] WidgetOutOfBounds: Widget is out of screen bounds (Screen: /opt/opi/main.bob, Widget: Group)
[M101] UndefinedMacrosInScreenTransition: Transition to 'detail.bob' has undefined macros: P, R (Screen: /opt/opi/main.bob)

Total Warnings: 1
Total Errors: 1

Found 2 total issues.
1 issue is fixable. Re-run with --fix to automatically apply fixes.
```

Apply the safe automatic fixes:

```bash
phoebuslint --fix path/to/screens/
```

The command exits with status `1` if any violation is at or above the
[fail severity](usage.md#exit-status), which makes it easy to use in CI or as a
pre-commit hook.

## Next steps

- [Usage](usage.md): command-line options, fixes and exit codes
- [Configuration](configuration.md): sharing settings in a YAML file
- [Rules](rules.md): what each rule checks and how it is fixed
- [Python API & custom rules](custom-rules.md): running the linter from Python
  and writing your own rules
