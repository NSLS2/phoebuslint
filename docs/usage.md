# Usage

```text
phoebuslint [options] [paths ...]
```

## Choosing what to lint

Each path can be a `.bob` file or a directory. Directories are searched
recursively for `.bob` files. With no paths, the current directory is linted.

PhoebusLint also follows the links in each screen it lints (embedded displays,
open-display actions, navigation tabs and template instances) and lints the
linked screens too, even if they are outside the paths you gave. Every screen
is linted at most once per run.

Use `-i`/`--ignore-paths` to skip files or whole directories:

```bash
phoebuslint -i build/ archive/old.bob .
```

Ignore paths are resolved relative to the current directory. A path ignores
itself and everything beneath it, so `-i build` skips `build/a.bob` but not
`build2/a.bob`. Ignored screens are also skipped when they are reached through
a link.

## Options

| Option | Description |
|--------|-------------|
| `-c`, `--config FILE` | Read settings from a YAML [configuration file](configuration.md). |
| `-i`, `--ignore-paths PATH ...` | Skip these files and directories. |
| `--filter CODE ...` | Run only the rules with these codes. |
| `--filter-out CODE ...` | Disable the rules with these codes. |
| `--fail-severity LEVEL` | Lowest severity that makes the run fail: `INFO`, `WARNING`, `ERROR` or `CRITICAL`. Default: `WARNING`. |
| `--fix` | Apply safe automatic fixes. |
| `--unsafe-fixes` | Apply safe and unsafe automatic fixes. |
| `--show-counts` | Print how many times each rule was violated. |
| `--show-rules` | Print the enabled rules, then lint if paths are given. |
| `-q`, `--quiet` | Only log warnings and errors (the report is still printed). |
| `-d`, `--debug` | Enable debug logging. |
| `-v`, `--version` | Print the version and exit. |

Options given on the command line override the same settings in a
configuration file.

### Selecting rules

```bash
# Only check paths and macros
phoebuslint --filter P101 P102 P103 P104 M101

# Run everything except the layout heuristics
phoebuslint --filter-out W121 W122 W123 W124

# See which rules are enabled
phoebuslint --show-rules --filter-out W121
```

Rule codes are listed in the [rule reference](rules.md).

## Automatic fixes

Many rules can repair what they find. Fixes edit the `.bob` files in place, so
commit or back up your screens first.

There are two kinds of fix:

- **Safe** fixes don't change how the screen behaves, for example renaming a
  duplicate widget or rounding a fractional font size. Apply them with `--fix`.
- **Unsafe** fixes can change behavior or delete things, for example deleting
  an empty screen file, removing hidden widgets, repointing broken links to a
  same-named file elsewhere in the tree, or moving widgets to align them. Apply
  them with `--unsafe-fixes`, which also applies the safe fixes.

```bash
phoebuslint --fix screens/
phoebuslint --unsafe-fixes screens/
```

Violations that were fixed don't appear in the report. Anything that couldn't
be fixed is still reported. After a run without fixes, the summary tells you how
many issues each option would fix.

The path-repointing fixes (`P102`, `P104`, `P105`) search the `.bob` files
under the current directory for one with the same name as the missing file.
If there are several, the one closest to the screen is used. Run PhoebusLint
from the root of your screen tree so that it can find them.

!!! warning
    `S107` deletes empty `.bob` files. Other screens that link to a deleted file
    will then be reported by `P102`.

## Exit status

| Status | Meaning |
|--------|---------|
| `0` | No violation was at or above the fail severity. |
| `1` | At least one violation was at or above the fail severity. |
| `2` | Invalid command-line options or configuration. |

Every rule has one of four severities: `INFO`, `WARNING`, `ERROR` or
`CRITICAL`. With the default `--fail-severity WARNING`, any warning or worse
fails the run. To only fail on errors:

```bash
phoebuslint --fail-severity ERROR
```

## Running in CI and pre-commit

Because the exit status reflects the result, PhoebusLint works as a CI step:

```yaml
- name: Lint Phoebus screens
  run: |
    pip install phoebuslint
    phoebuslint --fail-severity ERROR opi/
```

It can also be run as a local [pre-commit](https://pre-commit.com/) hook:

```yaml
repos:
  - repo: local
    hooks:
      - id: phoebuslint
        name: phoebuslint
        entry: phoebuslint
        language: python
        additional_dependencies: [phoebuslint]
        files: \.bob$
```
