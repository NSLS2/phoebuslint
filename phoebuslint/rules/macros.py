from pathlib import Path
from typing import NamedTuple

from phoebusgen.v4 import Screen

from ..linter import LintRule, RuleViolation, SeverityLevel


class _ScreenMacros(NamedTuple):
    required: set[str]
    defaults: set[str]
    targets: list[Path]


# Keyed on path and modification time so screens edited by a fix are re-parsed.
_screen_cache: dict[tuple[Path, int], _ScreenMacros | None] = {}


def _screen_macros(path: Path) -> _ScreenMacros | None:
    """Parse (once) the macros and outgoing links of the screen at ``path``."""
    path = path.resolve()
    try:
        key = (path, path.stat().st_mtime_ns)
    except OSError:
        return None
    if key not in _screen_cache:
        try:
            screen = Screen(f_name=str(path))
            required, defaults = screen.get_used_macros()
            targets = [
                (path.parent / link.target).resolve()
                for link in screen.get_linked_screens()
            ]
            _screen_cache[key] = _ScreenMacros(set(required), set(defaults), targets)
        except Exception:
            _screen_cache[key] = None
    return _screen_cache[key]


def _cycle_members(source: Path) -> set[Path]:
    """Screens that are both reachable from ``source`` and can navigate back to it."""
    graph: dict[Path, list[Path]] = {}
    stack = [source]
    while stack:
        node = stack.pop()
        if node in graph:
            continue
        info = _screen_macros(node)
        graph[node] = info.targets if info else []
        stack.extend(graph[node])

    predecessors: dict[Path, list[Path]] = {}
    for node, targets in graph.items():
        for target in targets:
            predecessors.setdefault(target, []).append(node)

    members: set[Path] = set()
    stack = [source]
    while stack:
        node = stack.pop()
        if node in members:
            continue
        members.add(node)
        stack.extend(predecessors.get(node, []))
    return members


class UndefinedMacrosInScreenTransition(LintRule):
    """Rule that checks if screen transitions pass all macros required by the target.

    If the target can navigate back to the source, both belong to the same
    navigation cycle. Macros required anywhere in that cycle are assumed to be
    supplied by whatever external launcher enters it, so they are treated as
    available on transitions within the cycle.
    """

    rule_code = "M101"
    description = "Screen transition leads to undefined macros in target screen."
    rule_severity = SeverityLevel.ERROR

    @classmethod
    def check(cls, screen: Screen) -> list[RuleViolation]:
        rule_violations: list[RuleViolation] = []

        if screen.bob_file is None:
            return []

        nav_graph = screen.build_navigation_graph()
        source_path = Path(screen.bob_file)
        source_used_macros, _ = screen.get_used_macros()

        cycle = _cycle_members(source_path.resolve())
        cycle_macros: set[str] = set()
        for member in cycle:
            info = _screen_macros(member)
            if info is not None:
                cycle_macros |= info.required

        for edge in nav_graph.transitions:
            if Path(edge.source) != source_path:
                continue

            target_path = (source_path.parent / edge.target).resolve()
            target = _screen_macros(target_path)
            if target is None:
                continue

            available_macros = set(source_used_macros) | set(edge.macros.keys())
            if target_path in cycle:
                available_macros |= cycle_macros

            undefined_macros = target.required - available_macros - target.defaults

            if undefined_macros:
                sorted_undefined = sorted(undefined_macros)
                rule_violations.append(
                    cls.rule_violation_factory(
                        screen=screen,
                        details=(
                            f"Transition to '{edge.target}' has undefined macros: "
                            f"{', '.join(sorted_undefined)}"
                        ),
                    )
                )

        return rule_violations
