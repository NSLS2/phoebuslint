# Configuration

Settings can be kept in a YAML file and passed with `-c`/`--config`:

```bash
phoebuslint -c phoebuslint.yml opi/
```

```yaml
# phoebuslint.yml
fail_severity: ERROR
disabled_rule_codes:
  - L102
  - W123
ignore_paths:
  - build/
  - archive/
enable_fixes: false
enable_unsafe_fixes: false
show_counts: true
```

All keys are optional. An empty file is the same as not passing a config file.

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `fail_severity` | string | `WARNING` | Lowest severity that fails the run: `INFO`, `WARNING`, `ERROR` or `CRITICAL`. |
| `disabled_rule_codes` | list of strings | `[]` | Rule codes to turn off. |
| `ignore_paths` | list of strings | `[]` | Files and directories to skip, relative to the directory PhoebusLint is run from. |
| `enable_fixes` | boolean | `false` | Apply safe automatic fixes. |
| `enable_unsafe_fixes` | boolean | `false` | Also apply unsafe fixes. Only takes effect when `enable_fixes` is also `true`. |
| `show_counts` | boolean | `false` | Print how many times each rule was violated. |

An unknown key, an invalid `fail_severity` or a config file that doesn't exist
stops PhoebusLint with exit status `2`.

## Combining with command-line options

Command-line options take precedence over the config file:

| Option | Effect on the config file |
|--------|---------------------------|
| `--fail-severity` | Replaces `fail_severity`. |
| `-i`, `--ignore-paths` | Replaces `ignore_paths`. |
| `--filter` | Replaces `disabled_rule_codes`: every rule not listed is disabled. |
| `--filter-out` | Adds to `disabled_rule_codes`. |
| `--fix` | Sets `enable_fixes`. |
| `--unsafe-fixes` | Sets both `enable_fixes` and `enable_unsafe_fixes`. |
| `--show-counts` | Sets `show_counts`. |
