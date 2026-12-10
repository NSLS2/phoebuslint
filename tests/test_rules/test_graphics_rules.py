from phoebuslint.linter import get_all_rules
from phoebuslint.rules.graphics import TransparentGraphicWithZeroLineWidth


def _rectangle_display(rules: str = "") -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<display version="2.0.0">\n'
        "  <name>Test</name>\n"
        '  <widget type="rectangle" version="2.0.0">\n'
        "    <name>Rect</name>\n"
        "    <x>0</x><y>0</y><width>50</width><height>50</height>\n"
        "    <line_width>0</line_width>\n"
        "    <transparent>true</transparent>\n" + rules + "  </widget>\n"
        "</display>\n"
    )


def test_transparent_graphic_rule_is_registered():
    assert TransparentGraphicWithZeroLineWidth in get_all_rules()


def test_transparent_graphic_with_zero_line_width_flagged(screen_given_xml_factory):
    screen = screen_given_xml_factory(_rectangle_display())
    violations = TransparentGraphicWithZeroLineWidth.check(screen)
    assert len(violations) == 1
    assert TransparentGraphicWithZeroLineWidth.fix(violations[0]) is True
    assert len(TransparentGraphicWithZeroLineWidth.check(screen)) == 0


def test_transparent_graphic_with_visibility_rule_skipped(screen_given_xml_factory):
    screen = screen_given_xml_factory(
        _rectangle_display(
            "    <rules>\n"
            '      <rule name="vis" prop_id="visible" out_exp="false">\n'
            '        <exp bool_exp="pv0==1"><value>true</value></exp>\n'
            "        <pv_name>loc://x</pv_name>\n"
            "      </rule>\n"
            "    </rules>\n"
        )
    )
    assert len(TransparentGraphicWithZeroLineWidth.check(screen)) == 0
