# PhoebusLint

A linter for [CS-Studio Phoebus](https://github.com/ControlSystemStudio/phoebus)
operator interface display files (`.bob`).

PhoebusLint analyzes Phoebus display screens for common issues such as broken file
paths, widgets out of bounds, undefined macros in screen transitions, misaligned
layouts, and more. Many issues can be fixed automatically.

**Documentation:** <https://NSLS2.github.io/phoebuslint>

## Installation

```bash
pip install phoebuslint
```

Or install from source:

```bash
git clone https://github.com/NSLS2/phoebuslint.git
cd phoebuslint
pip install -e .
```

## Usage

Lint all `.bob` files in the current directory recursively:

```bash
phoebuslint
```

Lint specific files or directories:

```bash
phoebuslint path/to/screen.bob path/to/directory/
```

Common options:

| Option | Description |
|--------|-------------|
| `-c`, `--config` | Path to a YAML configuration file |
| `-i`, `--ignore-paths` | Files or directories to skip |
| `--filter` / `--filter-out` | Run only, or disable, the given rule codes |
| `--fail-severity` | Lowest severity that fails the run (`INFO`, `WARNING`, `ERROR`, `CRITICAL`). Default: `WARNING` |
| `--fix` | Apply safe automatic fixes |
| `--unsafe-fixes` | Also apply fixes that may change behavior or delete files/widgets |
| `--show-rules` | List the enabled rules |
| `--show-counts` | Show how many times each rule was violated |

See the [usage guide](https://NSLS2.github.io/phoebuslint/usage/),
[configuration reference](https://NSLS2.github.io/phoebuslint/configuration/) and
[rule reference](https://NSLS2.github.io/phoebuslint/rules/) for details.

## Development

[uv](https://docs.astral.sh/uv/) is recommended for development:

```bash
uv sync
```

Run tests:

```bash
uv run pytest
```

Build the documentation:

```bash
uv run --group docs zensical serve
```

## Requirements

- Python >= 3.11
- [phoebusgen](https://github.com/jwlodek/phoebusgen)

## Author

Jakub Wlodek (jwlodek@bnl.gov)
