import re

from phoebusgen.v4 import Screen
from phoebusgen.v4.widgets import Label

from ..linter import LintRule, RuleViolation, UnsafeFixableLintRule, get_all_widgets

# Approximate character width as a fraction of font size for proportional
# sans-serif fonts. Based on typical glyph advance widths in Liberation Sans.
_CHAR_WIDTH: dict[str, float] = {
    **dict.fromkeys("ilI|!.,;:'`", 0.17),
    **dict.fromkeys("fjrt()-[]{}/ \t1", 0.26),
    **dict.fromkeys("abcdeghknopqsuvxyz023456789", 0.38),
    **dict.fromkeys("ABCDEFGHJKLNOPQRSTUVXYZ", 0.47),
    **dict.fromkeys("mw", 0.51),
    **dict.fromkeys("MW", 0.60),
}
_DEFAULT_CHAR_WIDTH = 0.38


class EmptyLabel(UnsafeFixableLintRule):
    """Rule that checks for Label widgets that have empty text.

    The fix deletes the label, which is unsafe because empty labels are
    sometimes used as colored boxes or are filled in by scripts.
    """

    rule_code = "L101"
    description = "Label has empty text."

    @classmethod
    def get_empty_labels(cls, screen: Screen) -> list[Label]:
        return [
            widget
            for widget in get_all_widgets(screen)
            if isinstance(widget, Label)
            and widget.text.strip() == ""
            and not any(rule.prop_id == "text" for rule in widget.rules)
        ]

    @classmethod
    def check(cls, screen: Screen) -> list[RuleViolation]:
        rule_violations = []
        for label in cls.get_empty_labels(screen):
            rule_violations.append(
                cls.rule_violation_factory(screen=screen, widget=label, fixable=True)
            )
        return rule_violations

    @classmethod
    def fix(cls, violation: RuleViolation) -> bool:
        widget = violation.widget
        if widget is None or widget.parent is None:
            return False
        widget.parent.remove_widget(widget)
        return True


class LabelWithExcessiveTextLength(LintRule):
    """Rule that checks for Label widgets that have excessively long text.

    Since the text length is dependent on the font size, this rule estimates
    the pixel width of the text based on the font size and compares it to the
    width of the widget. If the estimated text width exceeds the widget width,
    a violation is reported. If any macros are found in the text, they are treated
    as a single character for the purpose of estimating the text width.
    """

    rule_code = "L102"
    description = "Label has excessively long text."

    @classmethod
    def _estimate_text_width(cls, text: str, font_size: float) -> float:
        """Estimate pixel width of text based on per-character weights and font size."""

        # Macros can't be expanded here, so each counts as a single wide character.
        text = re.sub(r"\$\([^)]+\)", "M", text)

        total_width_factor = sum(_CHAR_WIDTH.get(c, _DEFAULT_CHAR_WIDTH) for c in text)

        return total_width_factor * font_size * 1.33

    @classmethod
    def check(cls, screen: Screen) -> list[RuleViolation]:
        rule_violations = []
        for widget in get_all_widgets(screen):
            if not isinstance(widget, Label):
                continue
            estimated_text_width = cls._estimate_text_width(
                widget.text, widget.font.size
            )
            if (
                estimated_text_width > widget.width
                and not widget.auto_size  # Ignore auto sized widgets
                and not widget.wrap_words  # Ignore widgets that wrap words
            ):
                rule_violations.append(
                    cls.rule_violation_factory(
                        screen=screen,
                        widget=widget,
                        details=cls.description
                        + f" Text: {widget.text} (Widget Width: {widget.width},"
                        + f" Estimated Text Width: {estimated_text_width:.0f})",
                    )
                )
        return rule_violations
